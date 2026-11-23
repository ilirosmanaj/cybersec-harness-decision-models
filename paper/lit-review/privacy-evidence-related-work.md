# Related work for the PoPETs submission, by thread

Working notes for Section 2. Each entry gives the citation key, what the work contributes, and the
specific job it does in our paper. Nothing is listed here that has not passed
`python3 code/verify_citations.py`; the retrieved publisher records are in
[CITATIONS.md](../manuscript/CITATIONS.md).

The threads are ordered as Section 2 takes them. Threads 1 and 2 establish the problem and what has
been tried; threads 3 and 4 supply the measurement vocabulary the paper needs and that the
policy-analysis literature has largely not used; thread 5 is the one our stability study joins.

**Where we claim to be new.** Threads 1 and 2 evaluate systems that authors built and control.
Thread 5 measures hosted models, but on general benchmarks. We measure *hosted commercial decision
services* on a *privacy-review task*, at *natural prevalence*, with the cutoff *locked before
collection*, and we report *reviewer workload* rather than accuracy. The gap we are filling is the
join of those, and the reorder round is what lets us say which part of a difference is the service
and which part is the presentation.

---

## 1. Privacy-policy corpora and automated analysis

The corpora and the systems built on them. This thread justifies the task and supplies our two
reference sets.

| Key | Contribution | How we use it |
|---|---|---|
| `wilson2016opp115` | OPP-115: 115 website policies, segment-level data-practice annotations by three readers each. | One of our two cohorts, and the source of the 3,480-passage census. Our binary Data Security reference is derived from its multilabel annotations. |
| `ravichander2019privacyqa` | PrivacyQA: user questions about mobile-app policies with expert relevance judgments per sentence. | Our other cohort, and the corpus the transferred cutoffs are fitted on. |
| `harkous2018polisis` | Automated analysis and presentation of policies with neural classifiers over OPP-115 categories. | The canonical "automate the reading" system. We measure a narrower decision than it makes. |
| `cui2023poligraph` | Knowledge-graph extraction of policy statements, with attention to correctness of extracted relations. | Recent, careful policy analysis; evidence that the field has moved past flat classification. |
| `zimmeck2019maps` | MAPS: compliance analysis at the scale of a million apps. | Scale precedent, and a compliance-facing use of classification output. |
| `zimmeck2017automated` | Automated checking of app behaviour against policy statements. | Establishes the compliance-review framing our workload metric serves. |
| `sathyendra2017choices` | Identifying opt-out choices in policy text. | A fine-grained extraction task on the same corpora; shows the sentence/segment unit is standard. |
| `amos2021overtime` | A million policies over two decades, curated with attention to crawl and parsing artifacts. | Supports our caution about near-duplicates and shared language across documents. |
| `bui2021extraction` | Extraction and presentation of data practices, PoPETs. | In-venue precedent for the task and the presentation framing. |
| `schaub2014crowdsourcing` | Crowdsourced extraction of data practices. | Early evidence on annotation difficulty and disagreement among readers. |
| `srinath2021privaseer` | A search engine over a large policy corpus. | Retrieval framing: what a reviewer gets back from a query. |
| `story2018whichapps` | How many apps have policies at all. | Background on coverage of the corpus population. |
| `nejad2020baseline` | A strong classical baseline for policy classification. | Direct precedent for our supervised lexical fold, and for the claim that a fixed category is easier than it looks. |

## 2. Language models for compliance and disclosure extraction

What happens when the classifier is a language model. This is the thread our paper is in.

| Key | Contribution | How we use it |
|---|---|---|
| `chi2023plue` | PLUE: a multi-task benchmark for policy language understanding. | The benchmark framing we depart from: it reports accuracy, not reviewer cost. |
| `cory2026gdpr` | Word-level GDPR transparency annotation with LLMs, PoPETs 2026. | The closest in-venue prior work. Same tools, finer unit, different outcome measure. |
| `rodriguez2024llmpolicy` | LLMs for policy analysis at scale. | Evidence that the deployment question we ask is live. |
| `ahmad2021intent` | Intent classification and slot filling over policy text. | Shows the structured-prediction route as an alternative to a yes/no decision. |

## 3. Calibration, abstention and selective prediction

The vocabulary our operating-point analysis needs. Largely absent from thread 1 and 2 papers, which
is part of our argument.

| Key | Contribution | How we use it |
|---|---|---|
| `brier1950verification` | The Brier score. | Our proper scoring rule, cited at its origin. |
| `naeini2015binning` | Binned calibration estimation; the standard ECE construction. | The ECE we report, with our deviation stated: we bin the positive-class probability, not the top-label confidence, because the positive-class probability is what is thresholded. |
| `niculescumizil2005probabilities` | How supervised learners distort probabilities, and what fixes them. | Prior art that a score which ranks well can still be miscalibrated — exactly our AUC-versus-Brier split. |
| `guo2017calibration` | Modern networks are confidently miscalibrated. | The result everyone cites; we show the hosted services differ from each other on it. |
| `desai2020calibration` | Calibration of pre-trained transformers in and out of domain. | The nearest analogue to our setting, on models we cannot inspect. |
| `geifman2017selective` | Selective classification: trading coverage for accuracy. | **Load-bearing.** Gives the name for what Claude's invalid labels do. We report abstention as a decision strategy, and this is the framework that licenses that. |
| `kadavath2022know` | Language models' self-assessment of what they know. | Context for reading abstention as something other than failure. |

## 4. Evaluation under prevalence shift and asymmetric error cost

Why a balanced accuracy table does not answer a deployment question. This thread is the backbone of
Sections 5 and 6.

| Key | Contribution | How we use it |
|---|---|---|
| `fawcett2006roc` | ROC analysis. | Our AUC definition and tie handling. |
| `davis2006prroc` | ROC and precision-recall curves are not interchangeable under imbalance. | Supports reporting per-policy counts rather than a single curve summary. |
| `saito2015precisionrecall` | The same point, demonstrated on imbalanced data. | Direct support for abandoning accuracy at 5.66% prevalence. |
| `provost2001robust` | Classification when class distribution and error costs are unknown. | **Load-bearing.** The ROC convex hull and the cost framing our break-even ratio *r* is a special case of. |
| `saerens2002adjusting` | Adjusting classifier outputs to new priors. | The correction we do *not* apply, and must say we do not: our cutoffs are transferred unchanged, which is the point. |
| `morenotorres2012shift` | A taxonomy of dataset shift. | Names what differs between our balanced cohort and the census: prior probability shift, with the conditional held fixed. |
| `field2007bootstrapping` | Bootstrap inference for clustered data. | The policy-cluster bootstrap behind every interval we report. |

## 5. Measuring hosted services: drift, presentation sensitivity, reporting

The thread the repeat-stability study joins, and the one that makes the reorder result legible.

| Key | Contribution | How we use it |
|---|---|---|
| `chen2024changing` | The same hosted model's behaviour changes between dated snapshots. | The motivation for repeating a collection at all. Our two-day gap is a much shorter window, and we find near-zero movement in it. |
| `ouyang2025nondeterminism` | Non-determinism of a hosted model across repeated identical requests. | Prior art for the repeat axis specifically. Our constrained-choice arms are far steadier than this would predict. |
| `pezeshkpour2024order` | Sensitivity to the order of options in multiple-choice questions. | **Load-bearing.** Our reorder round is this effect, measured on a privacy task and propagated into a deployment metric. |
| `zheng2024robust` | Selection bias toward option positions; debiasing. | Explains the mechanism behind our reorder flips and gives a name to the direction. |
| `sclar2024formatspread` | Prompt-format sensitivity spreads performance across a wide band. | Generalises the point beyond option order: presentation is a hyperparameter nobody reports. |
| `wang2024fair` | Position bias when LLMs judge. | Same bias in the evaluation role; relevant because our task is a judgment. |
| `bommasani2023helm` | Holistic, many-metric evaluation of language models. | Precedent for reporting several axes rather than one headline number. |
| `burnell2023rethink` | Aggregate scores hide instance-level behaviour; report distributions. | **Load-bearing for the framing.** Our per-policy distributions and the p95 column are exactly this argument, applied to a reviewer's workload. |

---

## Gaps we should acknowledge rather than paper over

- **No user study.** Nothing here measures reviewer time, and neither do we. Thread 4 lets us state
  cost in units of a missed disclosure, which is as far as the data goes.
- **Expert agreement.** `schaub2014crowdsourcing` and the OPP-115 paper both report that readers
  disagree. We inherit that and report divided votes separately, but we do not re-annotate.
- **Training exposure.** Nothing in thread 1 or 5 lets us rule out that OPP-115 and PrivacyQA were
  seen during training of the services we measure. We say so; it is a limitation we cannot close.
- **No DOI for several ML venues.** ICLR, NeurIPS and PMLR papers are cited through their arXiv DOIs
  via DataCite. The citation ledger records which registry answered for each entry.
