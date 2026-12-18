# INC-OTHER-001 — Thing in meeting room not working

**Illustrative V1 example — not a recorded run.** This file is a realistic example ticket and its proposed resolution, for the Harbor Wireless dashboard. It was not recorded from a live batch.

## Before — as received

- **Subject:** Thing in meeting room not working
- **Channel:** portal
- **Priority:** medium

> Hi, the screen in meeting room B2 just shows a blue box. I'm not sure if it's the TV, the cable or my laptop. We have a meeting in an hour, can someone help?

Classification: none yet — unclassified. Proposed action: none yet.

## After — triaged

- **Segment / use case:** other / unclassified
- **Headline:** Meeting room B2 screen shows a blue box — too vague to classify
- **Proposed action:** `human_review`
- **Confidence:** 42% — no category fits the information given, so confidence is low by design.
- **Human approval:** human review — name the intent

### Recommendation, in plain language

We cannot classify this confidently, so do not guess. Ask the user two specific questions:

1. Which input is the screen set to?
2. Does another laptop work on the same cable?

A human names the intent from their answers. Never auto-route or auto-close an 'other' ticket.

### Evidence

- Fault could be TV, cable, or laptop — the ticket does not say.
- Router returned 'other', no playbook matched.
- Meeting in an hour, so the clarifying questions need to go out now.

**What changed / value added:** a vague report was not guessed at — the system asks the two questions that identify the fault, and a human names the intent.
