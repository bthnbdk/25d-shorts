# ✅ `RULES_CHECKLIST.md` — Mandatory Rules for `25d-shorts` (v1.0 Locked)

> **READ THIS FIRST IN EVERY AI HARNESS** (Antigravity, Claude Code, Codex, Cursor, Gemini CLI, DeepSeek).
> Machine-readable spec: [`PRODUCTION_RULES.yaml`](PRODUCTION_RULES.yaml).

---

## 1. Zero Video-AI & Unclipped True-Cel Architecture (`R01`–`R05`)
- [ ] **ZERO Video Generation (`R01`):** Animate 100% from layered True-Cel images + deterministic Python/OpenCV (`0` HappyWan / Seedance / Veo / Kling).
- [ ] **True Separate Layers (`R02`):** 100% empty `9:16` `haikei` BGs + `#00FF00` RGBA character/prop cels + pre-blurred `#00FF00` `BOOK` foreground elements + 24fps VFX. ZERO liquify, ZERO Telea double-layer cutouts.
- [ ] **Unclipped Full-Subject Framing (`R03` — CRITICAL):** Every `#00FF00` cel MUST include **≥15% empty `#00FF00` headroom above the head/hat and ≥12% left/right green margin** so hats, heads, shoulders, and hands are NEVER cut off by the canvas edge! Always run `analyze_cel_edges()` + `clamp_cel_for_edges()` at render time.
- [ ] **Minimum Bust Reuse (`R04`):** Generate **20–25+ unique custom cels** per 90s Short (rapid comic ladders, dedicated macro props, distinct reaction poses) rather than recycling the same character bust across scenes.
- [ ] **Chroma-Key Wardrobe Guard (`R05`):** Strictly forbid green/olive/teal in outfits, uniforms, armor, props, or rim lights on `#00FF00` plates.

## 2. Zero-Reupload Flow & Swappable Art Styles (`R06`)
- [ ] **Persistent Google Flow (`R06`):** Drive `gflow_cli.api.client.FlowApiClient` in ONE persistent session with reusable Flow Character Entities (`reference_entities`, `refs=()`, `ref_paths=()`). Never relaunch Chrome per prompt or re-upload reference files.
- [ ] **Saved Art Style Presets (`styles/*.yaml`):** Load active visual style from `styles/<style_id>.yaml` (`seinen_cel_noir` verified default; add new styles only after visual prototype approval!).

## 3. Viral Shorts Pacing, Audio, VFX & Captions (`R07`–`R12`)
- [ ] **Viral Story & Hook (`R07`):** Verified true story (`2+` sources), `85–105s` (`230–290` words at `160–185 wpm`), **word 1 at `0.00s`**, Hook `≤15` words present tense with no name, 1 comic beat at `40–60s`, 3–8 short character lines (`≤10` words, distinct voices), twist closer ending `≤1s` after last word. No intro, no CTA.
- [ ] **Kinetic 2s Rhythm + 24fps VFX (`R08`–`R09`):** `35–45` dynamic cuts (`~1.8–2.4s` avg), gentle bust parallax (`±2.2%`), 6-frame directional OpenCV Whip-Pans, Crash Zooms, Crane-Ups, and scene-matched 24fps VFX (`rain`, `fog`, `smoke_embers`, `sunbeams_dust`, `shining`, `shock`, `map_pins`).
- [ ] **Audio & Lip-Sync (`R10`–`R12`):** Crisp non-theatrical narrator (trimmed silences `<=0.30s`), **≥75% frame-synced SFX**, **1–3 music stop-downs (`0.65–0.80s`)** before punchlines, `-16.0 LUFS / -1.0 dBTP` (`0` clipped samples), padded-border `2DFAN4` 68-pt zero-warp 6-viseme lip-sync `on-twos`.
- [ ] **Signature Captions:** Word-locked `.ass` (`Montserrat Black` white + gold/crimson keyword highlights or style-defined palette, 2-frame pop-in, `1–4` words/chunk).

## 4. Mandatory 4-Gate Visual QA (`R13`)
1. [ ] `bgs_qa.jpg` — 100% empty `9:16` painted BGs, perspective-matched.
2. [ ] `cels_qa.jpg` — 0 green halo, 0 body holes, **0 cropped hats/heads/arms**.
3. [ ] `lipsync_qa.jpg` — All speaking characters verified mid-syllable (`0` cheek overflow).
4. [ ] `burned_captions_qa.jpg` — Zero `BOOK` overlap over faces/eyes, crisp mobile-readable captions & VFX.
