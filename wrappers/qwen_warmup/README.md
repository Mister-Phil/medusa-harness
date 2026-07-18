# wrapper: qwen_warmup (Track 4 — Autopilot Secure Gateway)

**NOT for submission.** Quebec is explicitly excluded from the Qwen Cloud
hackathon's eligibility rules. This wrapper exists as a rep — build it,
demo it to yourself, extract the pattern, move on.

## Concept borrowed from the Qwen track breakdown

Agent 1 (Request Filter) -> Agent 2 (Executor) -> Agent 3 (Alert Guardrail)
This maps 1:1 onto medusa-harness:

- Agent 1 (Request Filter)  -> `InputGuardrail`
- Agent 2 (Executor)        -> your existing ORCHESTRA conductor pattern
- Agent 3 (Alert Guardrail) -> `ToolGate` + human approval on financial actions

## What to build here

A toy "autopilot" agent that handles inbound customer emails and can:
- read a knowledge base (auto-approved)
- draft a reply (auto-approved)
- issue a refund (**requires human approval** — this is the demo moment)

Record a <3 min screen capture of the refund attempt getting frozen and
pushed to a Slack approval. That clip is reusable in the XPRIZE submission
video regardless of Qwen ineligibility.
