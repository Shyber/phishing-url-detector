# PROMPT_LOG

Critical AI interactions for high-stakes decisions. Tool: Claude (Anthropic), used as a tutor and code assistant.
Each entry gives the exact prompt, what the AI proposed, and what we verified or changed ourselves.

## Entry 1 (Daniel FOSSO): dataset choice

- Decision area: dataset selection, data quality
- Exact prompt: "Here is the data set we have. [...] can u say me if it's better to use this one or the one from kaggle ?"
- AI answer (summary): keep PhiUSIIL (peer-reviewed, CC BY 4.0, binary like our task) rather than the Kaggle "Malicious URLs" set (unclear provenance, 4 classes, its own shortcuts such as benign URLs without `http://`). Use Kaggle at most as an extra external test.
- What I verified: re-read the PhiUSIIL UCI page and paper reference; our own audit already measured PhiUSIIL's limits (the `https://www.` pattern).
- Final decision: PhiUSIIL as main dataset, URL-Phish as external test. No Kaggle data used.

## Entry 2 (Daniel FOSSO): metric choice

- Decision area: metrics under mild imbalance and sampling bias
- Exact prompt: What about metrics ?
- AI answer (summary): with 57/43 balance no resampling is needed, but report PR-AUC, precision and recall for the phishing class rather than accuracy, because a one-line rule on the `https://www.` pattern already reaches 99.56% accuracy.
- What I verified myself: reproduced the 99.56% rule accuracy in the notebook.
- Final decision: accuracy is secondary; Set A vs Set B comparison and external test on URL-Phish are mandatory.

## Entry 3 (Daniel FOSSO): submission for week2

- Decision area: Submission
- Exact prompt: But honestly i don't know what i'm supposed to give for the week 2. The 02_eda ? The github link ?
- AI answer (summary): The zip from github.
- Final decision: I take the zip.

## Entry 4 (Olivia GHOUMO): models for week3

- Decision area: model choice, alignment with the specification
- Exact prompt: "Why so many baselines?"
- AI answer (summary): the Dummy has nothing to tune, and Random Forest is already an ensemble. After reading the specification, keep logistic regression as the frozen baseline, then Random Forest (bagging), XGBoost (boosting) and a soft Voting for the lab's ensemble part.
- What I verified myself: I re-read the specification (section 8, baseline strategy). The grid search did not improve the logistic regression (0.8274 before and after), but it improved the Random Forest (0.850 to 0.864).
- Final decision: Dummy as floor, logistic regression as baseline, Random Forest, XGBoost and Voting. XGBoost on Set B is the final model.

## Entry 5 (Olivia GHOUMO): feature set used for tuning

- Decision area: feature selection, sampling bias
- Exact prompt: "why the two sets?"
- AI answer (summary): Set A (features of the full URL) reaches about 0.998 PR-AUC with every model because of the https://www. pattern of the legitimate URLs. Do the grid search and the ensembles on Set B (host only), and keep Set A as a reference.
- What I verified myself: I ran the baselines on both sets with the grouped folds. Logistic regression gave 0.998 on Set A and 0.827 on Set B. On URL-Phish, the Set A models fell to 0.23 and 0.20, while the Set B models kept 0.69 to 0.75.
- Final decision: tuning and ensembles on Set B. Set A is reported once for the comparison.

## Entry 6 (Saurel KAMGA): turning the final model into an API
- prompt: ideas to improve the results
- Decision area: reduce false positives and shortcuts in the data
- Exact prompt: "comment je peux improve mes resultats"
- AI answer (summary): fix the subdomain bias (legitimate sites in PhiUSIIL almost never have a subdomain, so `accounts.google.com` gets 0.74), add a whitelist of popular domains, use a third independent test set, and never tune on the test sets.
- Final decision: no change yet. The API keeps XGBoost on Set B.
- Decision area: deployment, same features at training and at inference
- What I checked myself: I started the API on my Mac and sent a request from the `/docs` page. For `http://paypal-login.web.app/verify` it returned a probability of 0.9815 and the label phishing. The AI also reported that the retrained model gets a test PR-AUC of 0.8686, against 0.869 in `03_models.ipynb`.
- Final decision: the API serves the team's final model (XGBoost on Set B). The default threshold is 0.5 and it can be changed in each request.
