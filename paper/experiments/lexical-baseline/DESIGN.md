# Supervised lexical comparison

This comparison was specified after seeing both hosted experiments and their score analysis, before fitting the baseline. It measures how well local training on other labeled policies can reproduce these particular binary tasks.

Use every frozen case. Train a separate model for each dataset, holding out one entire policy per fold. Fit the vocabulary, inverse document frequencies, class weights and classifier exclusively on the remaining policies. Use lowercased Unicode word tokens of at least two characters. Features are passage unigram and adjacent bigram counts, plus one binary feature for each unigram shared between the question and passage. On OPP-115 use the frozen security question for all passages. Use sublinear term frequency, smoothed inverse document frequency, L2 document normalization and L2 logistic regression with C=1, balanced class weights and a 0.5 selection threshold. Fix the liblinear solver, 1,000 iteration limit and seed 21031. Run once without tuning. Count all held-out predictions. Store only case identifiers, held-out policy, reference, positive score and prediction.

The hosted arms receive one case at a time without study training labels. The lexical method uses in-domain training labels. Report its out-of-fold performance as contextual evidence and keep it separate from the prospective service comparison.
