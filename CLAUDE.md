# CLAUDE.md — Claude Code Instructions (`25d-shorts`)

Read and follow **`RULES_CHECKLIST.md`**, **`PRODUCTION_RULES.yaml`**, and **`AGENTS.md`** first.
- Pure image-only 9:16 True-Cel Shorts (ZERO video-generation AI).
- Load saved art styles from `styles/*.yaml` (`seinen_cel_noir` verified default).
- Always enforce full unclipped `#00FF00` cel framing (`>=15%` top / `>=12%` side green margin) + `clamp_cel_for_edges()`.
- Run `pytest -v` after any engine edit and inspect all 4 visual QA sheets before delivery.
