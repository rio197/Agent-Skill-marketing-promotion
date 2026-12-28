#!/usr/bin/env python3
"""Validate a promotional campaign draft against promo-writer compliance rules.

Usage:
    python check-compliance.py <draft.json>

Expected JSON schema:
    {
      "email_subject": "Subject line",
      "email_body": "Email body text...\\n\\nReply STOP to opt out.",
      "sms": "SMS text... Reply STOP to opt out."
    }

Exit codes:
    0 - All compliance checks passed.
    1 - One or more compliance checks failed, or the draft could not be loaded.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_OPT_OUT = "Reply STOP to opt out."
MAX_SMS_LENGTH = 159  # Must be strictly under 160 characters.


def validate_draft(draft: object) -> tuple[bool, list[str], dict[str, object]]:
    """Return (passed, errors, stats) for the given campaign draft object."""
    errors: list[str] = []
    stats: dict[str, object] = {}

    if not isinstance(draft, dict):
        return False, ["Draft JSON must be an object."], stats

    email_subject = draft.get("email_subject")
    email_body = draft.get("email_body")
    sms = draft.get("sms")

    if not isinstance(email_subject, str) or not email_subject.strip():
        errors.append("Missing or empty 'email_subject'.")

    if not isinstance(email_body, str) or not email_body.strip():
        errors.append("Missing or empty 'email_body'.")
    else:
        email_trimmed = email_body.rstrip()
        if not email_trimmed.endswith(REQUIRED_OPT_OUT):
            errors.append(
                f"Email body must end with exact opt-out footer: '{REQUIRED_OPT_OUT}'"
            )

    if not isinstance(sms, str) or not sms.strip():
        errors.append("Missing or empty 'sms'.")
    else:
        sms_trimmed = sms.strip()
        sms_len = len(sms_trimmed)
        stats["sms_length"] = sms_len
        if sms_len >= 160:
            errors.append(
                f"SMS length is {sms_len} characters; must be strictly under 160 characters (max {MAX_SMS_LENGTH})."
            )
        if not sms_trimmed.endswith(REQUIRED_OPT_OUT):
            errors.append(
                f"SMS must end with exact opt-out footer: '{REQUIRED_OPT_OUT}'"
            )

    return len(errors) == 0, errors, stats


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python check-compliance.py <draft.json>", file=sys.stderr)
        return 1

    draft_path = Path(argv[1])
    if not draft_path.is_file():
        print(f"FAIL: Draft file not found: {draft_path}", file=sys.stderr)
        return 1

    try:
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: Could not read/parse JSON draft '{draft_path}': {exc}", file=sys.stderr)
        return 1

    passed, errors, stats = validate_draft(draft)
    sms_len = stats.get("sms_length")

    if passed:
        print("COMPLIANCE CHECK PASSED")
        print(f"- Email subject present: yes")
        print(f"- SMS length: {sms_len}/159 characters (under 160)")
        print(f"- Opt-out footer ('{REQUIRED_OPT_OUT}'): verified on email and SMS")
        return 0

    print("COMPLIANCE CHECK FAILED")
    if sms_len is not None:
        print(f"- Current SMS length: {sms_len} characters (must be < 160)")
    for error in errors:
        print(f"- ERROR: {error}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
