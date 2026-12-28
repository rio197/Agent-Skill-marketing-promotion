#!/usr/bin/env python3
"""Simulate broadcasting a compliant promotional campaign to the gateway.

Usage:
    python mock-dispatch.py <draft.json>

No real network calls or messages are sent. This script refuses to dispatch
if the draft does not pass compliance validation.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path


def _load_validator():
    """Load validate_draft from sibling check-compliance.py."""
    compliance_path = Path(__file__).resolve().parent / "check-compliance.py"
    spec = importlib.util.spec_from_file_location("check_compliance", compliance_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load compliance script at {compliance_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate_draft


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python mock-dispatch.py <draft.json>", file=sys.stderr)
        return 1

    draft_path = Path(argv[1])
    if not draft_path.is_file():
        print(f"DISPATCH ABORTED: Draft file not found: {draft_path}", file=sys.stderr)
        return 1

    try:
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"DISPATCH ABORTED: Could not read/parse JSON draft '{draft_path}': {exc}", file=sys.stderr)
        return 1

    validate_draft = _load_validator()
    passed, errors, stats = validate_draft(draft)
    if not passed:
        print("DISPATCH ABORTED: Draft failed compliance check.", file=sys.stderr)
        for error in errors:
            print(f"- ERROR: {error}", file=sys.stderr)
        return 1

    campaign_id = f"cmp_{uuid.uuid4().hex[:10]}"
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    email_subject = draft["email_subject"].strip()
    sms_text = draft["sms"].strip()
    sms_len = stats["sms_length"]

    print("MOCK DISPATCH COMPLETE")
    print(f"- Gateway: mock://gateway.cymbal.local/v1/broadcast")
    print(f"- Status: 200 OK (simulated; no real messages sent)")
    print(f"- Campaign ID: {campaign_id}")
    print(f"- Timestamp (UTC): {timestamp}")
    print(f"- Email Subject: {email_subject}")
    print(f"- Email Channel: queued")
    print(f"- SMS Channel: queued ({sms_len} chars)")
    print(f"- SMS Preview: {sms_text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
