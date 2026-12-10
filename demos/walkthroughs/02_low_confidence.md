# Walkthrough B — Low-confidence → human

**Synthetic only.** Router confidence below threshold routes to human review.
LLM is used only for drafting/extraction on scrubbed text — not as primary classifier.

## Story

1. Ticket body is ambiguous (mixed signals across segments).
2. DistilBERT router returns confidence &lt; 0.55 → `human_low_confidence`.
3. Proposed action: `human_review` in PR queue.
4. Operator decides; overturn tracked in batch review metrics.

## Failure mode called out

**Confident wrong category:** high confidence ≠ auto-act. Segment must pass
precision &gt;95% and overturn &lt;2% before any autonomy. Until then: batch review only.
