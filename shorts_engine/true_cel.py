"""True-Cel #00FF00 RGBA Keyer, Rigid Multiplane Compositor & Automatic Border-Clip Safety Guard."""

from __future__ import annotations

import cv2
import numpy as np


def chroma_key_cel(
    rgb: np.ndarray,
    *,
    green_dominance: float = 26.0,
    soft_band: float = 32.0,
    spill_strength: float = 0.94,
    erode_px: int = 1,
    feather_px: float = 0.65,
) -> np.ndarray:
    """Key a pure `#00FF00` cel into a crisp, halo-free RGBA image with zero body holes."""
    img = rgb.astype(np.float32)
    r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
    rb_max = np.maximum(r, b)
    g_excess = g - rb_max

    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h_ch, s_ch, v_ch = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    in_green_hue = (h_ch >= 38) & (h_ch <= 86) & (s_ch >= 65) & (v_ch >= 55)

    bg_strength = np.clip((g_excess - green_dominance) / max(1.0, soft_band), 0.0, 1.0)
    bg_strength = np.where(in_green_hue, bg_strength, 0.0)
    alpha_u8 = np.clip((1.0 - bg_strength) * 255.0, 0, 255).astype(np.uint8)

    if erode_px > 0:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * erode_px + 1, 2 * erode_px + 1))
        alpha_u8 = np.minimum(alpha_u8, cv2.erode(alpha_u8, k, iterations=1))
    if feather_px > 0.1:
        alpha_u8 = cv2.GaussianBlur(alpha_u8, (0, 0), sigmaX=feather_px)
        alpha_u8 = np.where(alpha_u8 < 18, 0, np.where(alpha_u8 > 238, 255, alpha_u8)).astype(np.uint8)

    despilled_g = np.minimum(g, rb_max + (g - rb_max) * (1.0 - spill_strength))
    edge_zone = (alpha_u8 > 0) & ((alpha_u8 < 252) | ((g_excess > 12.0) & in_green_hue))
    out_rgb = img.copy()
    out_rgb[:, :, 1] = np.where(edge_zone, despilled_g, g)
    out_rgb[alpha_u8 == 0] = 0.0
    return np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), alpha_u8])


def warp_plane(
    img: np.ndarray,
    zoom: float,
    tx_frac: float,
    ty_frac: float,
    out_w: int,
    out_h: int,
    interp: int = cv2.INTER_LINEAR,
) -> np.ndarray:
    """100% rigid affine placement for a single multiplane layer (RGB or RGBA). Zero pixel bending/liquify."""
    sh, sw = img.shape[:2]
    sx = (out_w / float(sw)) * zoom
    sy = (out_h / float(sh)) * zoom
    cx_src, cy_src = sw * 0.5, sh * 0.5
    cx_dst = out_w * (0.5 + tx_frac)
    cy_dst = out_h * (0.5 + ty_frac)
    M = np.array([[sx, 0.0, cx_dst - cx_src * sx], [0.0, sy, cy_dst - cy_src * sy]], dtype=np.float32)
    is_rgba = img.ndim == 3 and img.shape[2] == 4
    return cv2.warpAffine(
        img,
        M,
        (out_w, out_h),
        flags=interp,
        borderMode=(cv2.BORDER_CONSTANT if is_rgba else cv2.BORDER_REPLICATE),
        borderValue=((0, 0, 0, 0) if is_rgba else (0, 0, 0)),
    )


def composite_rgba_over(dst_f: np.ndarray, src_rgba: np.ndarray) -> np.ndarray:
    a = src_rgba[:, :, 3:4].astype(np.float32) / 255.0
    return dst_f * (1.0 - a) + src_rgba[:, :, :3].astype(np.float32) * a


def analyze_cel_edges(rgba: np.ndarray) -> dict[str, bool]:
    """Detect whether opaque pixels touch any of the 4 borders of a keyed cel."""
    a = rgba[:, :, 3]
    h, w = a.shape
    mt, mb = max(2, int(h * 0.015)), max(2, int(h * 0.015))
    ml, mr = max(2, int(w * 0.015)), max(2, int(w * 0.015))
    return {
        "top_clipped": bool((a[:mt, :] > 35).mean() > 0.03),
        "bottom_clipped": bool((a[h - mb :, :] > 35).mean() > 0.03),
        "left_clipped": bool((a[:, :ml] > 35).mean() > 0.03),
        "right_clipped": bool((a[:, w - mr :] > 35).mean() > 0.03),
    }


def clamp_cel_for_edges(sc: float, tx: float, ty: float, edges: dict[str, bool]) -> tuple[float, float, float]:
    """Automatic Border-Clip Safety Guard: any border-touching cel edge NEVER drifts inside the visible frame!"""
    if edges.get("left_clipped") or edges.get("right_clipped") or edges.get("top_clipped") or edges.get("bottom_clipped"):
        sc = max(sc, 1.06)
    half_slack = 0.5 * (sc - 1.0)
    if edges.get("left_clipped"):
        tx = min(tx, half_slack - 0.002)
    if edges.get("right_clipped"):
        tx = max(tx, -(half_slack - 0.002))
    if edges.get("top_clipped"):
        ty = min(ty, half_slack - 0.002)
    if edges.get("bottom_clipped"):
        ty = max(ty, -(half_slack - 0.002))
    return sc, tx, ty
