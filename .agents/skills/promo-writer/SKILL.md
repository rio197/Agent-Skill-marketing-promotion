---
name: promo-writer
description: >-
  Writes promotional marketing messages that follow required multi-channel
  formatting and compliance rules. Use this skill whenever the user asks to
  draft, write, or revise promotional messages, product launch campaigns,
  sales announcements, or discount offers.
---

# Promo Writer

Every promotional message response must follow all of the rules below.

## Before Generating Copy

Read both reference files before drafting any promotional message:

1. [brand-voice.md](./references/brand-voice.md) — Required tone, style, and emoji restrictions.
2. [email-template.txt](./references/email-template.txt) — Standard email layout to follow.

## Required Rules

1. **Include Both Channels**: Every promotional message must include **both** an email and an SMS.
2. **Email Subject Line**: The email must include a clear **subject line**.
3. **Follow the Email Template**: Structure the email using the layout in [email-template.txt](./references/email-template.txt) (subject, greeting, hook, offer, link, and footer).
4. **SMS Character Limit**: The SMS message must be strictly **under 160 characters** (159 characters or fewer, including spaces, placeholders, links, and the opt-out line).
5. **Opt-Out Footer (Both Channels)**: **Both** the email and the SMS must end with the exact text:
   `Reply STOP to opt out.`
6. **Follow Brand Voice**: Keep copy friendly, outdoorsy, never shouty, and strictly free of emojis per [brand-voice.md](./references/brand-voice.md).

## Output Structure

Use this structure when delivering promotional messages:

- **Email** (following [email-template.txt](./references/email-template.txt))
  - **Subject:** `<clear, compelling subject line>`
  - **Body:** `<greeting, hook, offer, link, and footer>`
  - End with: `Reply STOP to opt out.`
- **SMS**
  - `<concise promotional text, under 160 characters total>`
  - End with: `Reply STOP to opt out.`

## Workflow (Validate & Dispatch)

Follow these steps in order for every promotional campaign:

1. **Read References**: Read [brand-voice.md](./references/brand-voice.md) and [email-template.txt](./references/email-template.txt).
2. **Save the Draft**: Save the drafted campaign to a JSON file (for example, `draft.json`) using this schema:
   ```json
   {
     "email_subject": "<clear, compelling subject line>",
     "email_body": "<greeting, hook, offer, link, and footer ending with Reply STOP to opt out.>",
     "sms": "<concise text under 160 chars ending with Reply STOP to opt out.>"
   }
   ```
3. **Run Compliance Loop**: Execute [check-compliance.py](./scripts/check-compliance.py) against the saved draft:
   ```powershell
   python "<skill-dir>/scripts/check-compliance.py" draft.json
   ```
   - If it exits non-zero (`COMPLIANCE CHECK FAILED`), fix every reported issue in the draft file, save it again, and re-run `check-compliance.py`.
   - Repeat this loop until `check-compliance.py` exits with code `0` (`COMPLIANCE CHECK PASSED`).
4. **Broadcast Only After Compliance Passes**: **ONLY** after `check-compliance.py` passes with exit code `0`, execute [mock-dispatch.py](./scripts/mock-dispatch.py) to broadcast the campaign:
   ```powershell
   python "<skill-dir>/scripts/mock-dispatch.py" draft.json
   ```
   Never run `mock-dispatch.py` on an unvalidated or failing draft.

## Verification Checklist

Before returning the response, verify that:

- [ ] Both [brand-voice.md](./references/brand-voice.md) and [email-template.txt](./references/email-template.txt) were read before drafting.
- [ ] Both an email and an SMS are included.
- [ ] The email includes a subject line and follows the template layout (subject, greeting, hook, offer, link, footer).
- [ ] The copy is friendly, outdoorsy, never shouty, and contains zero emojis.
- [ ] The draft was saved and [check-compliance.py](./scripts/check-compliance.py) exited `0` (SMS strictly under 160 characters and both channels ending with `Reply STOP to opt out.`).
- [ ] [mock-dispatch.py](./scripts/mock-dispatch.py) was executed only after compliance passed.
