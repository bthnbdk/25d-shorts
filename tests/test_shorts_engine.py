"""Unit tests for 25d-shorts pure-image True-Cel engine, border-clip guard, 24fps VFX, style registry, and captions."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from shorts_engine.captions import build_signature_ass
from shorts_engine.styles import list_styles, load_style
from shorts_engine.true_cel import analyze_cel_edges, chroma_key_cel, clamp_cel_for_edges, composite_rgba_over, warp_plane
from shorts_engine.vfx import ShortVfxEngine, draw_map_pins_overlay, draw_shock_lines, motion_blur_1d


def test_saved_seinen_style_loads_cleanly() -> None:
    assert "seinen_cel_noir" in list_styles()
    st = load_style("seinen_cel_noir")
    assert st["id"] == "seinen_cel_noir"
    assert "#00FF00" in st["prompts"]["cel_char_prefix"]
    assert "15%" in st["prompts"]["cel_char_prefix"]


def test_chroma_key_and_border_clip_guard() -> None:
    img = np.zeros((200, 120, 3), dtype=np.uint8)
    img[:, :] = (0, 255, 0)
    # Draw character touching top border (top_clipped=True)
    img[0:150, 30:90] = (150, 80, 70)
    rgba = chroma_key_cel(img)
    assert int(rgba[190, 10, 3]) == 0
    assert int(rgba[80, 60, 3]) == 255

    edges = analyze_cel_edges(rgba)
    assert edges["top_clipped"] is True
    assert edges["bottom_clipped"] is False
    assert edges["left_clipped"] is False

    # Attempting to pull a top-clipped cel downward (ty=+0.10) MUST be clamped safely!
    sc, tx, ty = clamp_cel_for_edges(1.02, 0.0, 0.10, edges)
    assert sc >= 1.06
    assert ty <= 0.5 * (sc - 1.0)


def test_warp_composite_and_all_vfx_modes() -> None:
    bg = np.full((320, 180, 3), 50, dtype=np.uint8)
    cel = np.zeros((320, 180, 4), dtype=np.uint8)
    cel[80:220, 40:140] = (180, 120, 100, 255)
    comp = composite_rgba_over(warp_plane(bg, 1.04, 0.0, 0.0, 180, 320).astype(np.float32), warp_plane(cel, 1.0, 0.0, 0.0, 180, 320))
    frame = np.clip(comp, 0, 255).astype(np.uint8)

    vfx = ShortVfxEngine(180, 320)
    for mode in ("rain", "fog", "smoke_embers", "sunbeams_dust", "dust_haze", "shining"):
        out = vfx.apply(frame, mode, t=1.25, tn=0.45)
        assert out.shape == (320, 180, 3) and out.dtype == np.uint8

    assert motion_blur_1d(frame, 15, "left").shape == frame.shape
    assert draw_shock_lines(frame, 0.5).shape == frame.shape
    assert draw_map_pins_overlay(frame, 0.6).shape == frame.shape


def test_signature_keyword_captions_ass(tmp_path: Path) -> None:
    words = [
        {"w": "And", "s": 0.0, "e": 0.2},
        {"w": "Hitler", "s": 0.2, "e": 0.5},
        {"w": "paid", "s": 0.5, "e": 0.8},
        {"w": "27", "s": 0.8, "e": 1.1},
        {"w": "spies.", "s": 1.1, "e": 1.5},
    ]
    out_ass = tmp_path / "sig.ass"
    n = build_signature_ass(words, out_ass, gold_words={"27"}, red_words={"hitler"})
    assert n >= 2
    txt = out_ass.read_text(encoding="utf-8")
    assert r"{\c&H5252FF&}Hitler" in txt
    assert r"{\c&H4FD5FF&}27" in txt


def test_production_rules_yaml_locked_13_rules() -> None:
    data = yaml.safe_load(Path("PRODUCTION_RULES.yaml").read_text(encoding="utf-8"))
    assert len(data["rules"]) == 13
    assert "R01_ZERO_VIDEO_AI_PURE_IMAGE_ANIMATION" in data["rules"]
    assert "R03_FULL_UNCLIPPED_CEL_FRAMING" in data["rules"]
    assert "R13_MANDATORY_4_GATE_VISUAL_QA" in data["rules"]
