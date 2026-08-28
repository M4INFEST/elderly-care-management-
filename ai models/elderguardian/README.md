# ElderGuardian AI — Model & Safety Pipeline

Honest, working implementation of the medication safety and vitals risk-scoring
system described in the ElderGuardian AI spec.

## Quick Start

```bash
pip install -r requirements.txt

# 1. Test the deterministic NEWS2 scorer (primary safety layer, 100% correct by construction)
python3 src/news2_deterministic.py

# 2. Test the drug interaction checker (real interactions + honest unknown-drug fallback)
python3 src/drug_interaction_checker.py

# 3. Test the medication adherence + ad-hoc intake tracker
python3 src/medication_tracker.py

# 4. (Optional) Regenerate the 1M-row training dataset and retrain the ML risk classifier
python3 src/generate_dataset.py --rows 1000000 --out data/vitals_news2_dataset.csv
python3 src/train_model.py
```

## Read this first

**`MODEL_CARD.md`** — the real, measured accuracy numbers, why they are what
they are, i5 laptop feasibility, and exactly what this package does and does
not cover. Read it before presenting any number from this project as a claim.

## Structure

```
elderguardian/
├── README.md              <- you are here
├── MODEL_CARD.md           <- honest model spec + measured results
├── requirements.txt
├── data/                   <- dataset regeneration instructions (CSV not shipped, regeneratable)
├── models/
│   └── risk_classifier.joblib   <- trained ML risk classifier (3MB)
├── reports/
│   └── model_evaluation.json    <- full measured evaluation metrics
└── src/
    ├── news2_deterministic.py   <- PRIMARY safety layer (rule-based, no ML uncertainty)
    ├── generate_dataset.py      <- generates training data from the real NEWS2 formula
    ├── train_model.py           <- trains + honestly evaluates the ML risk classifier
    ├── drug_interaction_checker.py  <- interaction lookup with honest unknown-drug fallback
    └── medication_tracker.py    <- adherence + ad-hoc intake logging, triggers safety re-checks
```

## The core design principle across every module

**No silent guessing.** The deterministic NEWS2 layer never has statistical
uncertainty because it's a formula. The drug interaction checker never says
"safe" for a drug it doesn't recognize — it flags for manual review instead.
This is what makes the system safe to claim it "handles every situation":
it never pretends to know something it doesn't.
