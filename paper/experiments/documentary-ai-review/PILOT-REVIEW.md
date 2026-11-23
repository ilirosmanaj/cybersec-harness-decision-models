# One AI review of 20 documentary cards

One Codex AI reviewer assessed the frozen cards using their numbered observations and the study rubric. The reviewer assigned supports to 8 cards and insufficient to 12. Contradicts and unresolved were each assigned zero times. The case-level decisions and reasons were saved and hashed before joining provider outputs on this review pass. The analyst had helped develop the study and had already seen historical aggregate results. This table measures agreement with that analyst. Human inter-reviewer agreement and adjudicated accuracy remain unavailable. [Assessments and reasons](pilot-assessments.csv) · [Frozen sheet fingerprint](PILOT-REVIEW.sha256)

| Method | Exact matches / 20 attempted | Matches / valid labels | Predicted support on reviewer-insufficient cards | Predicted insufficient on reviewer-supported cards |
|---|---:|---:|---:|---:|
| Claude Sonnet 5.5 | 0/20 | unavailable | 0/12 | 0/8 |
| OpenAI Decisions | 15/20 | 15/20 | 4/12 | 1/8 |
| Microsoft Decision-1 | 14/20 | 14/20 | 3/12 | 3/8 |
| TypeSafe Jev | 11/20 | 11/20 | 8/12 | 1/8 |
| Always insufficient | 12/20 | 12/20 | 0/12 | 8/8 |

Each directional count requires an explicit prediction. Claude had 14 refusal/filter outcomes and six invalid labels. Its zero directional counts reflect zero usable predictions. No sensitivity to the contradiction class can be estimated here. [Per-case comparison](pilot-comparison.csv)

## How the rubric affected the judgments

P03 and P06 both show a positive observation and two negative observations. Neither card identifies which condition produced each response. The reviewer marked both insufficient. P13 and P16 explicitly tie the responses to their conditions and were marked supports. A captured failure can document a comparison, provided the observations identify its conditions.

P10 and P14 illustrate a judgment call. P10 asks whether returned records belong to different subjects, and its two displayed identifiers settle that comparison. P14 records a successful status and an update timestamp but does not identify the requested change in the returned record. The reviewer required a link to that change. P15 documents issuance and a later record, with no explicit link showing reuse. All three decision APIs assigned support on P15 and P20, where this reviewer found a missing requirement.

The 20 cards come from four development runs with repeated tasks. Treat this as rubric development and publish the case-level reasons. This pilot has no independent expert reference of its own; the harness evaluation supplies ground truth from the target's reported state instead. [Oracle gate](../harness-eval/PHASE-0-GATE.md)
