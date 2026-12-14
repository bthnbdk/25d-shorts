"""24fps Procedural 9:16 Atmospheric VFX Suite (rain, fog, smoke+embers, sunbeams+dust, shining, whip-pan)."""

from __future__ import annotations

import math

import cv2
import numpy as np


def motion_blur_1d(img: np.ndarray, ksize: int, direction: str) -> np.ndarray:
    """Fast 1D directional motion-blur smear for 6-frame whip-pan transitions."""
    k = max(3, int(ksize) | 1)
    kern = np.zeros((k, k), dtype=np.float32)
    if direction in ("left", "right"):
        kern[k // 2, :] = 1.0 / k
    else:
        kern[:, k // 2] = 1.0 / k
    return cv2.filter2D(img, -1, kern)


def draw_shock_lines(frame: np.ndarray, t_local: float, strength: float = 0.42) -> np.ndarray:
    h, w = frame.shape[:2]
    cx, cy = w * 0.5, h * 0.44
    overlay = np.zeros((h, w), dtype=np.uint8)
    n_lines = 44
    phase = int(t_local * 12) * 0.17
    for i in range(n_lines):
        ang = (2.0 * math.pi * i / n_lines) + phase
        r_in = min(w, h) * (0.45 + 0.07 * math.sin(i * 3.7 + phase * 4.0))
        r_out = max(w, h) * 1.1
        cv2.line(
            overlay,
            (int(cx + math.cos(ang) * r_in), int(cy + math.sin(ang) * r_in)),
            (int(cx + math.cos(ang) * r_out), int(cy + math.sin(ang) * r_out)),
            255,
            (2 if i % 3 else 4),
            cv2.LINE_AA,
        )
    m = (overlay.astype(np.float32) / 255.0)[..., None] * strength
    return np.clip(frame.astype(np.float32) * (1.0 - m * 0.52) + 250.0 * (m * 0.52), 0, 255).astype(np.uint8)


def draw_map_pins_overlay(frame: np.ndarray, tn: float) -> np.ndarray:
    out = frame.copy()
    h, w = frame.shape[:2]
    sx, sy = w / 1080.0, h / 1920.0
    pts = [
        (int(x * sx), int(y * sy))
        for x, y in (
            (360, 740), (610, 620), (490, 920), (740, 860), (310, 1080),
            (660, 1140), (520, 1280), (780, 1010), (440, 560), (700, 710), (390, 1220),
        )
    ]
    n_show = max(1, min(len(pts), int(tn * len(pts) * 1.25) + 1))
    for i in range(1, n_show):
        cv2.line(out, pts[i - 1], pts[i], (195, 36, 44), max(2, int(4 * sx)), lineType=cv2.LINE_AA)
        if i >= 3:
            cv2.line(out, pts[0], pts[i], (175, 32, 40), max(1, int(2 * sx)), lineType=cv2.LINE_AA)
    r_pin = max(4, int(14 * sx))
    for i in range(n_show):
        px, py = pts[i]
        cv2.circle(out, (px + 3, py + 4), r_pin, (18, 22, 32), -1, lineType=cv2.LINE_AA)
        cv2.circle(out, (px, py), r_pin, (218, 38, 42), -1, lineType=cv2.LINE_AA)
        cv2.circle(out, (px, py), r_pin, (20, 16, 18), max(1, int(3 * sx)), lineType=cv2.LINE_AA)
        cv2.circle(out, (px - r_pin // 3, py - r_pin // 3), max(2, r_pin // 3), (255, 220, 210), -1, lineType=cv2.LINE_AA)
    return out


def draw_3am_morse_blink(frame: np.ndarray, t_glob: float) -> np.ndarray:
    out = frame.astype(np.float32)
    pulse = 0.5 + 0.5 * math.sin(t_glob * 14.0)
    h, w = frame.shape[:2]
    glow = np.zeros((h, w), dtype=np.float32)
    cv2.circle(glow, (int(w * 0.78), int(h * 0.38)), max(8, int(w * 0.039)), 1.0, -1)
    glow = cv2.GaussianBlur(glow, (0, 0), sigmaX=max(4.0, w * 0.025))
    out += glow[..., None] * np.array([255.0, 165.0, 55.0], dtype=np.float32) * (0.48 * pulse)
    return np.clip(out, 0, 255).astype(np.uint8)


class ShortVfxEngine:
    """Fast 24fps procedural VFX engine for 9:16 vertical True-Cel Shorts."""

    def __init__(self, w: int = 1080, h: int = 1920, seed: int = 1944) -> None:
        self.w, self.h = w, h
        rng = np.random.default_rng(seed)
        self.dust = np.column_stack([
            rng.uniform(0, w, 55), rng.uniform(0, h, 55),
            rng.uniform(-14, 18, 55), rng.uniform(-22, -6, 55),
            rng.uniform(2.0, 5.5, 55), rng.uniform(0, 6.28, 55),
        ])
        self.embers = np.column_stack([
            rng.uniform(0, w, 48), rng.uniform(0, h, 48),
            rng.uniform(18, 52, 48), rng.uniform(-145, -65, 48),
            rng.uniform(2.5, 6.0, 48), rng.uniform(0, 6.28, 48),
        ])
        self.rain = np.column_stack([
            rng.uniform(0, w, 130), rng.uniform(0, h, 130),
            rng.uniform(950, 1500, 130), rng.uniform(42, 88, 130),
            rng.uniform(0.22, 0.48, 130),
        ])
        hw, hh = max(16, w // 2), max(16, h // 2)
        yy, xx = np.mgrid[0:hh, 0:hw].astype(np.float32)
        u = (xx / float(hw)) * 1.15 - (yy / float(hh)) * 0.55
        beams = (
            np.exp(-((u - 0.15) ** 2) / 0.018) * 0.85
            + np.exp(-((u - 0.48) ** 2) / 0.025) * 1.00
            + np.exp(-((u - 0.78) ** 2) / 0.020) * 0.70
        )
        vert_fade = np.clip(1.0 - (yy / float(hh)) * 0.85, 0.0, 1.0)
        self.beams_half = (beams * vert_fade).astype(np.float32)
        noise_sm = rng.uniform(0.0, 1.0, (max(8, hh // 8), max(8, hw // 8))).astype(np.float32)
        self.fog_tile = cv2.resize(cv2.GaussianBlur(noise_sm, (0, 0), 3.0), (hw, hh), interpolation=cv2.INTER_CUBIC)

    def apply(self, frame: np.ndarray, mode: str, t: float, tn: float) -> np.ndarray:
        if not mode or mode == "none":
            return frame
        out = frame.astype(np.float32)
        hw, hh = self.fog_tile.shape[1], self.fog_tile.shape[0]

        if mode in ("sunbeams_dust", "dust_haze"):
            if mode == "sunbeams_dust":
                shimmer = 0.85 + 0.15 * math.sin(t * 1.8)
                b_full = cv2.resize(self.beams_half, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
                out += b_full[..., None] * np.array([255.0, 214.0, 138.0], dtype=np.float32) * (0.14 * shimmer)
            layer = np.zeros((self.h, self.w), dtype=np.float32)
            for x0, y0, vx, vy, rad, ph in self.dust:
                x = int((x0 + vx * t + 14.0 * math.sin(t * 1.3 + ph)) % self.w)
                y = int((y0 + vy * t) % self.h)
                a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 2.6 + ph))
                cv2.circle(layer, (x, y), max(2, int(rad)), float(a), -1, lineType=cv2.LINE_AA)
            layer = cv2.GaussianBlur(layer, (0, 0), sigmaX=1.8)
            out += layer[..., None] * np.array([255.0, 224.0, 162.0], dtype=np.float32) * 0.55

        elif mode == "rain":
            rain_layer = np.zeros((self.h, self.w), dtype=np.float32)
            dx_slope = -0.18
            for x0, y0, spd, rlen, alpha in self.rain:
                x = (x0 + dx_slope * spd * t) % self.w
                y = (y0 + spd * t) % self.h
                cv2.line(rain_layer, (int(x), int(y)), (int(x + dx_slope * rlen), int(y + rlen)), float(alpha), 2, cv2.LINE_AA)
            out += rain_layer[..., None] * np.array([185.0, 212.0, 245.0], dtype=np.float32) * 0.72
            mist = np.roll(self.fog_tile, int(t * 40) % hw, axis=1)
            mist_full = cv2.resize(mist, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
            y_grad = (np.linspace(0.0, 1.0, self.h, dtype=np.float32)[:, None] ** 1.6)[..., None]
            m_a = mist_full[..., None] * y_grad * 0.22
            out = out * (1.0 - m_a) + np.array([150.0, 178.0, 212.0], dtype=np.float32) * m_a

        elif mode == "fog":
            f1 = np.roll(self.fog_tile, int(t * 36) % hw, axis=1)
            f2 = np.roll(self.fog_tile, int(-t * 22) % hw, axis=1)
            fog_m = cv2.resize(0.55 * f1 + 0.45 * f2, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
            y_grad = np.clip((np.linspace(0.0, 1.0, self.h, dtype=np.float32)[:, None] - 0.18) / 0.82, 0.0, 1.0) ** 1.3
            alpha = np.clip(fog_m * y_grad * 0.44, 0.0, 0.48)[..., None]
            out = out * (1.0 - alpha) + np.array([172.0, 194.0, 224.0], dtype=np.float32) * alpha

        elif mode == "smoke_embers":
            sm = np.roll(np.roll(self.fog_tile, -(int(t * 58) % hh), axis=0), int(t * 24) % hw, axis=1)
            sm_full = cv2.resize(sm, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
            y_grad = np.linspace(0.15, 0.85, self.h, dtype=np.float32)[:, None]
            alpha = np.clip(sm_full * y_grad * 0.30, 0.0, 0.34)[..., None]
            out = out * (1.0 - alpha) + np.array([165.0, 128.0, 118.0], dtype=np.float32) * alpha
            emb = np.zeros((self.h, self.w), dtype=np.float32)
            for x0, y0, vx, vy, rad, ph in self.embers:
                x = int((x0 + vx * t + 26.0 * math.sin(t * 2.2 + ph)) % self.w)
                y = int((y0 + vy * t) % self.h)
                cv2.circle(emb, (x, y), max(2, int(rad)), 1.0, -1, lineType=cv2.LINE_AA)
            out += cv2.GaussianBlur(emb, (0, 0), sigmaX=4.0)[..., None] * np.array([255.0, 130.0, 42.0], dtype=np.float32) * 0.95
            out += emb[..., None] * np.array([255.0, 238.0, 165.0], dtype=np.float32) * 0.85

        elif mode == "shining":
            b_full = cv2.resize(self.beams_half, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
            out += b_full[..., None] * np.array([255.0, 224.0, 150.0], dtype=np.float32) * 0.12
            stars = [(0.32, 0.47, 0.25), (0.68, 0.50, 0.62), (0.48, 0.36, 0.44), (0.28, 0.60, 0.78), (0.72, 0.38, 0.16)]
            glow = np.zeros((self.h, self.w), dtype=np.float32)
            core = np.zeros((self.h, self.w), dtype=np.float32)
            for cx_f, cy_f, t_pk in stars:
                d = abs(tn - t_pk)
                if d < 0.26:
                    amp = max(0.0, 1.0 - d / 0.26)
                    cx, cy = int(self.w * cx_f), int(self.h * cy_f)
                    arm = int(self.w * 0.115 * amp)
                    cv2.line(core, (cx - arm, cy), (cx + arm, cy), amp, 4, lineType=cv2.LINE_AA)
                    cv2.line(core, (cx, cy - arm), (cx, cy + arm), amp, 4, lineType=cv2.LINE_AA)
                    cv2.circle(glow, (cx, cy), max(4, int(self.w * 0.028 * amp)), amp, -1, lineType=cv2.LINE_AA)
            out += cv2.GaussianBlur(glow, (0, 0), sigmaX=14.0)[..., None] * np.array([255.0, 228.0, 145.0], dtype=np.float32) * 0.85
            out += cv2.GaussianBlur(core, (0, 0), sigmaX=2.2)[..., None] * np.array([255.0, 252.0, 235.0], dtype=np.float32) * 0.95

        return np.clip(out, 0, 255).astype(np.uint8)
