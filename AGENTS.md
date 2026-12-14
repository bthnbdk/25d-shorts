# AGENTS.md — Universal AI Agent Operating Manual (`25d-shorts`)

> **READ [`RULES_CHECKLIST.md`](RULES_CHECKLIST.md) AND [`PRODUCTION_RULES.yaml`](PRODUCTION_RULES.yaml) FIRST.**
> This engine builds **85–105 second vertical `9:16` (`1080×1920`) Viral 2.5D True-Cel Shorts** using **ZERO video-generation AI** — 100% layered True-Cel images + deterministic Python/OpenCV animation, 24fps VFX, 68-pt lip-sync, and frame-synced sound design.

---

## Core Architecture
1. **Pure Image-Only Animation (`R01`–`R05`):**
   - Separate 100% empty `9:16` painted BGs (`haikei`) + `#00FF00` RGBA character/prop cels + pre-blurred `#00FF00` `BOOK` foreground depth elements + 24fps VFX.
   - **Full Unclipped Cel Framing (`R03`):** Every `#00FF00` cel prompt MUST include `>=15%` top headroom and `>=12%` left/right green margin so hats, heads, and arms are NEVER cropped by canvas edges. Always enforce `analyze_cel_edges()` + `clamp_cel_for_edges()` in the renderer.
   - **Minimum Bust Reuse (`R04`):** Generate `20–25+` unique custom cels per 90s Short (rapid comic ladders, macro props, dedicated reaction cels).
   - **Zero Green Wardrobe (`R05`):** Forbid green/olive/teal on `#00FF00` subjects.
2. **Swappable Art Styles (`styles/*.yaml`):**
   - Verified saved styles live in `styles/`. Load via `shorts_engine.load_style("<id>")`.
   - Default saved style: **`seinen_cel_noir`**. When prototyping a new art style, test on a full Short first and save a new `styles/<id>.yaml` only after visual approval!
3. **Zero-Reupload Persistent Google Flow (`R06`):**
   - Use ONE persistent `gflow_cli.api.client.FlowApiClient` session with reusable Flow Character Entities (`reference_entities`, `refs=()`, `ref_paths=()`, `Aspect.PORTRAIT`, `Model.NARWHAL` or `Model.BELUGA_THINKING_MED`).
4. **Viral Pacing, Audio, Lip-Sync & 24fps VFX (`R07`–`R12`):**
   - Verified true story (`2+` sources), `230–290` words (`160–185 wpm`), **word 1 at `0.00s`**, Hook `≤15` words present tense no name, 1 comic beat at `40–60s`, 3–8 short character lines (`≤10` words) with 68-pt `2DFAN4` zero-warp lip-sync `on-twos`, twist closer ending `≤1s` after last word.
   - `35–45` dynamic cuts (`~1.8–2.4s` avg), 6-frame directional OpenCV Whip-Pans, Crash Zooms, Crane-Ups, gentle bust parallax (`±2.2%`), and 24fps procedural VFX (`rain`, `fog`, `smoke_embers`, `sunbeams_dust`, `shining`, `shock`, `map_pins`).
   - `>=75%` frame-synced transition/foley SFX + `1–3` music stop-downs (`0.65–0.80s`) before punchlines + `-16.0 LUFS / -1.0 dBTP` (`0` clipped samples).
   - Signature word-locked `.ass` captions (`Montserrat Black` white + gold/crimson keyword highlights, 2-frame pop-in).
5. **Mandatory 4-Gate Visual QA (`R13`):**
   - Inspect `bgs_qa.jpg`, `cels_qa.jpg`, `lipsync_qa.jpg`, and `burned_captions_qa.jpg` before final delivery. Never print raw API keys from `.env`.
