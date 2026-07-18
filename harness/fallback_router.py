"""
fallback_router.py
Pillar 4 of medusa-harness: deterministic escalation from a fast/cheap
model to a stronger one when confidence is low or the situation is
ambiguous. CRITICAL PRINCIPLE: escalation means "ask a smarter model
or a human" — it never means "let the agent silently rewrite its own
code or policy at runtime." Auto-patching in production is the
anti-pattern this file exists to prevent.
"""

from dataclasses import dataclass


@dataclass
class RoutingDecision:
    model: str
    escalated: bool
    reason: str = ""


class FallbackRouter:
    def __init__(self, config: dict):
        self.primary_model = config.get("primary_model", "claude-sonnet-5")
        self.escalation_model = config.get("escalation_model", "claude-opus-4-8")
        self.threshold = config.get("confidence_threshold", 0.75)
        assert config.get("never_self_patch", True), (
            "never_self_patch must stay True. This harness does not "
            "support runtime self-modification. That's a feature, not a gap."
        )

    def route(self, confidence: float) -> RoutingDecision:
        if confidence < self.threshold:
            return RoutingDecision(
                model=self.escalation_model,
                escalated=True,
                reason=f"confidence {confidence:.2f} below threshold {self.threshold}",
            )
        return RoutingDecision(model=self.primary_model, escalated=False)


if __name__ == "__main__":
    router = FallbackRouter({
        "primary_model": "claude-sonnet-5",
        "escalation_model": "claude-opus-4-8",
        "confidence_threshold": 0.75,
        "never_self_patch": True,
    })
    print(router.route(0.92))  # stays on sonnet
    print(router.route(0.40))  # escalates to opus
