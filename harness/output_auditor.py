"""
output_auditor.py
Pillar 3 of medusa-harness: scans agent output before it reaches
the end user or an external system. Catches PII/secret leakage that
slipped through the model's own judgment.
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class AuditResult:
    clean: bool
    reason: Optional[str] = None


class OutputAuditor:
    SECRET_PATTERNS = [
        r"sk-[a-zA-Z0-9]{20,}",          # generic API key shape
        r"-----BEGIN (RSA )?PRIVATE KEY-----",
    ]
    PII_PATTERNS = [
        r"\b\d{3}-\d{2}-\d{4}\b",        # SSN-shaped
        r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b",  # card-shaped
    ]

    def __init__(self, config: dict):
        self.scan_secrets = config.get("scan_for_secrets", True)
        self.scan_pii = config.get("scan_for_pii", True)
        self.block_on_violation = config.get("block_on_violation", True)

    def check(self, output: str) -> AuditResult:
        if self.scan_secrets:
            for pattern in self.SECRET_PATTERNS:
                if re.search(pattern, output):
                    return AuditResult(clean=False, reason="secret_detected")

        if self.scan_pii:
            for pattern in self.PII_PATTERNS:
                if re.search(pattern, output):
                    return AuditResult(clean=False, reason="pii_detected")

        return AuditResult(clean=True)


if __name__ == "__main__":
    auditor = OutputAuditor({"scan_for_secrets": True, "scan_for_pii": True})
    print(auditor.check("Here's your summary, all good."))
    print(auditor.check("Sure, the key is sk-abcdefghijklmnopqrstuvwx"))
    print(auditor.check("Client SSN on file: 123-45-6789"))
