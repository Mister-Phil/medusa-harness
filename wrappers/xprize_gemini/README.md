# wrapper: xprize_gemini (Build with Gemini XPRIZE — confirmed eligible)

Deadline: Aug 17, 2026. Requires real arm's-length revenue within a ~90-day
window and at least one Gemini API call for LLM functionality.

## Positioning

Digital workflows agent for coaches (existing proof of concept + domain
access). Gemini handles the guardrail-classifier layer (satisfies the API
requirement) while Claude stays the core reasoning engine — same harness,
same four pillars, different vertical.

## What plugs in from medusa-harness core

- `harness/tool_gate.py` — gates any write action the coaching agent takes
  (e.g. modifying a client's program, sending a payment reminder)
- `harness/input_guardrail.py` — filters inbound client messages
- `config/medusa.yaml` — same file, different `require_human_approval` list
  tuned to coaching-specific risky actions

## TODO before building

- [ ] Confirm exact revenue-proof requirements in the XPRIZE rules (Rules tab)
- [ ] Identify the real coaching workflow with existing domain access
- [ ] Decide: Gemini API call = routing/classification layer, not core reasoning
