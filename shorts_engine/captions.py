"""Word-locked Signature ASS Caption Generator (White + Automatic Gold/Crimson Keyword Highlights)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

JOIN_BEFORE = {"and", "but", "so", "then", "because", "or", "who", "which", "that", "when", "while", "until"}


def _rgb_hex_to_ass_bgr(hex_col: str) -> str:
    h = hex_col.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"{b}{g}{r}".upper()


def build_signature_ass(
    words: list[dict[str, Any]],
    out_ass: Path,
    *,
    font_name: str = "Montserrat",
    font_size: int = 114,
    outline_px: int = 13,
    shadow_px: int = 5,
    margin_v: int = 330,
    primary_hex: str = "#FFFFFF",
    gold_hex: str = "#FFD54F",
    red_hex: str = "#FF5252",
    outline_hex: str = "#0E0F12",
    gold_words: set[str] | None = None,
    red_words: set[str] | None = None,
    w: int = 1080,
    h: int = 1920,
) -> int:
    """Write mobile-readable 1-4 word chunks with 2-frame pop-in and automatic keyword color emphasis."""
    gw = {x.lower() for x in (gold_words or set())}
    rw = {x.lower() for x in (red_words or set())}
    pri_bgr = _rgb_hex_to_ass_bgr(primary_hex)
    gold_bgr = _rgb_hex_to_ass_bgr(gold_hex)
    red_bgr = _rgb_hex_to_ass_bgr(red_hex)
    out_bgr = _rgb_hex_to_ass_bgr(outline_hex)

    def style_tok(raw: str) -> str:
        clean = re.sub(r"[^a-z0-9'-]", "", raw.lower())
        if clean in rw:
            return r"{\c&H" + red_bgr + r"&}" + raw + r"{\c&H" + pri_bgr + r"&}"
        if clean in gw or any(ch.isdigit() for ch in clean):
            return r"{\c&H" + gold_bgr + r"&}" + raw + r"{\c&H" + pri_bgr + r"&}"
        return raw

    chunks: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    for wd in words:
        if cur and (wd["w"].lower().strip(",.?!") in JOIN_BEFORE and len(cur) >= 2):
            chunks.append(cur)
            cur = []
        cur.append(wd)
        if wd["w"][-1:] in ",.?!" or len(cur) >= 3 or (cur[-1]["e"] - cur[0]["s"]) > 1.15:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    merged: list[list[dict[str, Any]]] = []
    for c in chunks:
        if merged and len(c) == 1 and len(merged[-1]) < 4 and c[0]["w"][-1:] in ".?!" and len(c[0]["w"]) <= 6:
            merged[-1] += c
        else:
            merged.append(c)

    def ts(t: float) -> str:
        hh, rem = divmod(max(t, 0.0), 3600.0)
        mm, ss = divmod(rem, 60.0)
        return f"{int(hh)}:{int(mm):02d}:{ss:05.2f}"

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Signature,{font_name},{font_size},&H00{pri_bgr},&H00{pri_bgr},&H00{out_bgr},&H78000000,-1,0,0,0,100,100,1,0,1,{outline_px},{shadow_px},2,80,80,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    dlg = []
    for i, c in enumerate(merged):
        st = float(c[0]["s"])
        en = float(merged[i + 1][0]["s"]) if i + 1 < len(merged) else float(c[-1]["e"]) + 0.35
        en = min(en, float(c[-1]["e"]) + 0.55)
        txt = " ".join(style_tok(x["w"]) for x in c)
        pop = r"{\fad(65,0)\fscx90\fscy90\t(0,75,\fscx100\fscy100)}"
        dlg.append(f"Dialogue: 0,{ts(st)},{ts(en)},Signature,,0,0,0,,{pop}{txt}")

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text(head + "\n".join(dlg) + "\n", encoding="utf-8")
    return len(merged)
