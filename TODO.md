# TODO — NewsMind AI Pro Phase 2 Enterprise Dashboard Improvements

## Step 1: Add functional navigation + hero actions
- [ ] Convert hero visuals (Start Research / Explore Dashboard) into real Gradio buttons while keeping identical CSS/appearance.
- [ ] Wire top navigation links to switch Gradio Tabs so every navigation button opens its module.

## Step 2: Add global error handling wrappers
- [ ] Implement safe execution wrappers in `app/ui/dashboard_p2.py` for:
  - [ ] full research pipeline
  - [ ] chat assistant
  - [ ] forecast rendering
  - [ ] alerts rendering
  - [ ] knowledge graph rendering
  - [ ] analytics rendering
  - [ ] exports
  - [ ] profile save/load
- [ ] Ensure exceptions are logged internally and user never sees raw errors.

## Step 3: Remove raw agent exception leakage
- [ ] Update `app/core/phase2/agents_p2.py` so `run_phase2_agent` never returns `Agent processing error: ...`.
- [ ] Add retry loop around `crew.kickoff()` and return clean “module temporarily unavailable” fallback text.

## Step 4: Forecast Center + Alerts Center fixes
- [ ] Ensure Forecast charts always render; show “prediction unavailable” style message on failure.
- [ ] Ensure Alerts Center converts backend failures into consistent alert cards.

## Step 5: Chat Assistant fixes
- [ ] Replace chat “Error” output with a welcome/loading/retry flow.
- [ ] Auto-retry once when LLM fails.

## Step 6: Dashboard cards must always load non-empty
- [ ] Ensure every card/box gets fallback content if state fields are missing.

## Step 7: Performance improvements
- [ ] Add caching for pipeline results keyed by query+phase2 toggle.
- [ ] Lazy render expensive visuals with safe fallback.

## Step 8: Smoke testing
- [ ] Run `python main.py` and click through every button.
- [ ] Confirm no “Error / 401 / Invalid API Key / Agent processing error” appears in UI.

