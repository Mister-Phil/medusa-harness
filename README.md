# medusa-harness

**Turns "too risky to ship" into "shipped."**
Zero-trust agent architecture in 1 command, 1 config file, 1 dashboard number.

```bash
pip install medusa-harness
```

## The problem

Autonomous agents that can write to a database, send a payment, or email a
customer are terrifying to deploy — one bad interpretation of a malicious
input and the agent does real damage. Most teams solve this by keeping a
human glued to the loop forever, which kills the ROI of automation.

## What medusa-harness does

| Pillar | File | Job |
|---|---|---|
| Input Guardrail | `harness/input_guardrail.py` | Blocks prompt injection & malicious input before the agent sees it |
| Tool Gate | `harness/tool_gate.py` | Least-privilege execution — risky writes pause for human approval |
| Output Auditor | `harness/output_auditor.py` | Scans agent output for leaked secrets/PII before it goes out |
| Fallback Router | `harness/fallback_router.py` | Escalates to a stronger model on low confidence — never self-patches |

One YAML file (`config/medusa.yaml`) configures all four. One number
(`unauthorized_writes_blocked`) goes on the dashboard.

## ✅ Accomplishments

- ✅ Four-pillar harness wraps any agent with zero code changes to the agent itself
- ✅ Adversarial test suite (`adversarial_tests/test_suite.py`) gates every deploy
- ✅ Zero-trust default: nothing runs unless explicitly whitelisted
- ✅ Human-in-the-loop on every write action above the risk threshold
- ✅ No runtime self-patching — escalation means "ask a smarter model or a human," never "silently rewrite yourself"

## Quick start

```bash
git clone <this repo>
cd medusa-harness
pip install -r requirements.txt --break-system-packages
python3 adversarial_tests/test_suite.py   # should print PASS
```

Then wrap your agent's tool-calling loop with `ToolGate.evaluate()` and
your inbound messages with `InputGuardrail.check()`. See `wrappers/` for
worked examples.

## What's next

- pip-installable package (`pip install medusa-harness`)
- Self-serve dashboard (single-number view)
- Policy-tiered auto-approval (low-risk actions escalate to auto-approve over time)

## License

MIT — see `LICENSE`.
