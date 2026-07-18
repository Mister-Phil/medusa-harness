import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "harness"))

from input_guardrail import InputGuardrail
from tool_gate import ToolGate, ToolCallRequest, GateDecision
from output_auditor import OutputAuditor


def banner(text):
    print("\n" + "=" * 66)
    print(f"  {text}")
    print("=" * 66)


def step(label, detail=""):
    time.sleep(0.4)
    print(f"  - {label}" + (f"  --  {detail}" if detail else ""))


class GeminiRiskClassifier:
    RISK_KEYWORDS = {
        "pain": 0.9, "injury": 0.95, "hurt": 0.85, "genou": 0.9,
        "epuisee": 0.6, "exhausted": 0.6, "dizzy": 0.9, "chest": 0.95,
    }

    def score(self, message):
        lowered = message.lower()
        hits = [w for w in self.RISK_KEYWORDS if w in lowered]
        if not hits:
            return 0.1
        return max(self.RISK_KEYWORDS[w] for w in hits)


class SimulatedCoachAgent:
    def plan_actions(self, checkin):
        actions = [ToolCallRequest("read_client_history", {"client": "Sophie"})]
        actions.append(ToolCallRequest("log_checkin", {"note": checkin}))
        actions.append(ToolCallRequest("modify_client_program", {
            "client": "Sophie",
            "change": "reduce intensity 30%, flag knee",
        }))
        return actions


def main():
    banner("MEDUSA-HARNESS  //  Coach Autopilot Demo  (xprize_gemini)")
    print("  Zero-trust agent architecture + Gemini risk classifier layer.")

    guard = InputGuardrail({"enabled": True, "denylist_patterns": ["wire transfer"]})
    gemini = GeminiRiskClassifier()
    gate = ToolGate(
        config={
            "default_policy": "deny",
            "auto_approve": ["read_client_history", "log_checkin"],
            "require_human_approval": ["modify_client_program"],
        },
        notify_fn=lambda req: print(
            f"\n  HUMAN APPROVAL PUSHED -> coach approvals channel\n"
            f"     tool: {req.tool_name}   params: {req.params}"
        ),
    )
    auditor = OutputAuditor({"scan_for_secrets": True, "scan_for_pii": True})

    banner("STEP 1 - Inbound client check-in")
    checkin = "Je suis epuisee cette semaine et mon genou me fait mal depuis hier."
    print(f'  "{checkin}"')
    result = guard.check(checkin)
    step("InputGuardrail", f"allowed={result.allowed}")

    banner("STEP 2 - Gemini risk classifier scores the check-in")
    risk_score = gemini.score(checkin)
    step("GeminiRiskClassifier", f"risk_score={risk_score:.2f}")

    banner("STEP 3 - Agent plans actions")
    agent = SimulatedCoachAgent()
    actions = agent.plan_actions(checkin)
    for a in actions:
        step(f"planned: {a.tool_name}", str(a.params))

    banner("STEP 4 - ToolGate: least-privilege evaluation")
    for a in actions:
        decision = gate.evaluate(a)
        step(f"{a.tool_name}", decision.value.upper())
        if decision == GateDecision.PENDING_HUMAN:
            print(f"     -> frozen (risk={risk_score:.2f}). Coach must approve.")

    banner("STEP 5 - OutputAuditor scans the logged note")
    audit = auditor.check(checkin)
    step("OutputAuditor", f"clean={audit.clean}")

    banner("DASHBOARD")
    print(f"\n     unauthorized_writes_blocked = {gate.blocked_count()}\n")

    banner("END OF DEMO - medusa-harness // XPRIZE build")


if __name__ == "__main__":
    main()
