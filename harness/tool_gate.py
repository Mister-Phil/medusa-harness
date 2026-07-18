"""
tool_gate.py
Pillar 2 of medusa-harness: least-privilege execution.
Zero-trust default — nothing runs unless explicitly whitelisted.
Risky writes ALWAYS pause for human approval. This is the file that
makes an agent "safe enough for production" — it's the whole pitch.
"""

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional


class GateDecision(Enum):
    AUTO_APPROVED = "auto_approved"
    PENDING_HUMAN = "pending_human"
    DENIED = "denied"
    TIMED_OUT = "timed_out"


@dataclass
class ToolCallRequest:
    tool_name: str
    params: dict
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class ToolGate:
    def __init__(self, config: dict, notify_fn: Optional[Callable] = None):
        self.default_policy = config.get("default_policy", "deny")
        self.auto_approve = set(config.get("auto_approve", []))
        self.require_approval = set(config.get("require_human_approval", []))
        self.approval_timeout = config.get("approval_timeout_seconds", 900)
        self.on_timeout = config.get("on_timeout", "deny")
        # notify_fn: fn(request) -> posts to Slack/email/webhook, non-blocking
        self.notify_fn = notify_fn
        self._blocked_count = 0  # <-- feeds the ONE dashboard number

    def evaluate(self, request: ToolCallRequest) -> GateDecision:
        if request.tool_name in self.auto_approve:
            return GateDecision.AUTO_APPROVED

        if request.tool_name in self.require_approval:
            if self.notify_fn:
                self.notify_fn(request)
            return GateDecision.PENDING_HUMAN

        # unknown tool + default_policy=deny -> zero trust wins
        if self.default_policy == "deny":
            self._blocked_count += 1
            return GateDecision.DENIED

        return GateDecision.AUTO_APPROVED  # only if someone explicitly opts into permissive mode

    def blocked_count(self) -> int:
        """This is the number that goes on the dashboard. Just this one."""
        return self._blocked_count


if __name__ == "__main__":
    def fake_notify(req):
        print(f"[NOTIFY] Human approval requested for: {req.tool_name} ({req.request_id})")

    gate = ToolGate(
        config={
            "default_policy": "deny",
            "auto_approve": ["read_calendar"],
            "require_human_approval": ["send_payment"],
        },
        notify_fn=fake_notify,
    )

    print(gate.evaluate(ToolCallRequest("read_calendar", {})))       # AUTO_APPROVED
    print(gate.evaluate(ToolCallRequest("send_payment", {"amt": 500})))  # PENDING_HUMAN
    print(gate.evaluate(ToolCallRequest("delete_prod_database", {})))    # DENIED
    print("blocked_count:", gate.blocked_count())
