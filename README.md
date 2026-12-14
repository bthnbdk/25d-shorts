# 🎬 25d-shorts

**Pure-Image, Zero-Video-AI Viral 9:16 (`1080×1920`) 2.5D True-Cel Shorts Engine.**

Produce 85–105 second viral vertical animated true-story Shorts with **ZERO video-generation models** (no HappyWan / Seedance / Veo / Kling), **ZERO character drift**, **ZERO liquify**, and **ZERO double-layer edges** — powered by layered `#00FF00` True-Cel RGBA sprites, 100% empty `9:16` painted backgrounds, blurred Japanese `BOOK` foreground elements, 6-frame directional OpenCV Whip-Pans, 24fps procedural VFX (`rain`, `fog`, `smoke+embers`, `sunbeams+dust`, `shining`), 68-pt zero-warp lip-sync, and broadcast `-16.0 LUFS` sound design.

---

## Key Capabilities

- **Pure Image-Only Animation (`~$0.20/Short`):** Uses fast/free single-session persistent Google Flow Character Entities (`nano2.1` / `nano3`, zero file re-uploads) or any image API.
- **Unclipped Full-Headroom True-Cel Framing (`R03`) + Automatic Border-Clip Guard:** Every `#00FF00` cel is generated fully inside the canvas (`≥15%` top / `≥12%` side green margins) and protected at render time by `shorts_engine.true_cel.clamp_cel_for_edges()` so hats, heads, and shoulders NEVER slice off during pans.
- **Swappable Art Style Presets (`styles/*.yaml`):** Swap the entire visual language of a Short in 1 YAML file!
  - **`seinen_cel_noir`** *(Verified Saved)* — Gritty 2D hand-inked seinen anime with cobalt-blue shadows & warm coral-amber light.
- **Full 24fps Procedural VFX Suite (`shorts_engine/vfx.py`):** Animated slanted `rain`, rolling multi-layer `fog`, rising battle `smoke_embers`, volumetric `sunbeams_dust`, twinkling 4-point metallic `shining`, radial anime `shock` lines, animated `map_pins`, and 6-frame directional motion-blur `whip-pan` transitions.
- **Viral Rhythm & Audio Architecture:** `0.00s` voice start (`165–185 wpm`), `35–45` kinetic cuts (`~1.8–2.4s` avg), `≥75%` frame-synced transition/foley SFX, `1–3` dramatic music stop-downs (`0.65–0.80s`) before punchlines, `-16.0 LUFS / -1.0 dBTP`, and signature `Montserrat Black` white + gold/crimson keyword-highlighted `.ass` captions.
- **AI-Harness Agnostic:** Ships [`RULES_CHECKLIST.md`](RULES_CHECKLIST.md), [`PRODUCTION_RULES.yaml`](PRODUCTION_RULES.yaml), [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`GEMINI.md`](GEMINI.md), Cursor rules, and Copilot instructions.

---

## Quick Start

```bash
git clone https://github.com/bthnbdk/25d-shorts.git
cd 25d-shorts
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -v
```

## Saved Art Styles (`styles/`)

| Style ID | Status | Visual DNA |
| :--- | :--- | :--- |
| `seinen_cel_noir` | ✅ Verified Saved | Gritty 2D hand-inked seinen anime, cobalt-blue shadows, warm coral-amber light, flat matte cel shading |

## License

MIT
