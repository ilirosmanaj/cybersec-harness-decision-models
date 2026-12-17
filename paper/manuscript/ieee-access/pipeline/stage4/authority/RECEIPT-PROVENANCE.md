# Provenance of `integrity-pass-receipt.json`

Stage 2.5 (integrity_verification_agent) issued its verdict as prose in `../../stage2_5/INTEGRITY-REPORT.md`: "Overall verdict: PASS WITH NOTES ... No SERIOUS or MEDIUM issue remains open" (two rounds, 26 fixes). It did not emit a machine-readable `integrity-pass-receipt/1.0`. The Stage 4 orchestrator materialised this receipt from that report on 2026-12-17 so the revision-evidence bundle can start its chain; it adds no judgement of its own.

The receipt is bound to `base/draft.anchored.md` (sha256 de7a4421…), the Stage 3 anchored copy, because the bundle chain starts from the anchored draft. That file differs from the checked `stage2_5/draft.md` only by the `<!--block:BNNNN-->` marker lines: removing every marker line from the anchored copy gives `stage2_5/draft.md` byte for byte (checked 2026-12-17).

The report's "notes" were (a) three study-document discrepancies the orchestrator had to fix (fixed in commit 15e95a2), (b) access limits, (c) three permitted placeholders. None is an open SERIOUS or MEDIUM issue, so `open_issue_count` is 0.
