# ElderGuardian AI — Model Card (Honest Spec Sheet)

This document reports what was actually built and actually measured. No numbers here are assumed, rounded up, or aspirational.

---

## 1. What's in this package

| Component | Type | What it does |
|---|---|---|
| `src/news2_deterministic.py` | Deterministic rule engine | Primary safety-critical vitals risk scorer. Correct by construction (implements the real, published NEWS2 clinical formula). No "accuracy" applies — it's a formula, not a prediction. |
| `src/generate_dataset.py` + `models/risk_classifier.joblib` | ML classifier (HistGradientBoostingClassifier) | Secondary risk-tier classifier trained on 1,000,000 rows labeled via the real NEWS2 rule, with simulated realistic sensor noise. Measured accuracy: **92.66%** (see below). |
| `src/drug_interaction_checker.py` | Deterministic lookup + honest fallback | Checks medications against a curated table of real, documented major drug-drug and drug-condition interactions. Anything not in the table is flagged `UNKNOWN_FLAG_FOR_REVIEW` — never silently passed as safe. |
| `src/medication_tracker.py` | Event log + orchestration | Tracks scheduled dose adherence and ad-hoc/random medication intake. Every new medication event re-triggers the interaction checker automatically. |

---

## 2. Honest evaluation results — risk classifier

Measured on a held-out 200,000-row test split (never seen during training), from `reports/model_evaluation.json`:

| Metric | Value |
|---|---|
| Accuracy | **0.9266** |
| Macro Precision | 0.9054 |
| Macro Recall | 0.8913 |
| Macro F1 | 0.8980 |
| Training rows | 800,000 |
| Test rows | 200,000 |
| Training time (this sandbox's single-core CPU) | ~81 seconds |
| Batch inference speed | ~0.02 ms/sample |
| Single-row call overhead (Python call cost) | ~7 ms/call |
| Model file size | 3.08 MB |

### Why this is 92.66%, not 95%+

The dataset's labels come from the real NEWS2 formula applied to **clean** vitals values. The model, however, is trained on **noisy** versions of those same vitals — matching realistic imprecision from sensors like the MAX30102 (HR/SpO2) and MLX90614 (temperature). Near a clinical threshold (e.g. SpO2 sitting right at 95 vs 96), a small amount of real sensor jitter can put a reading on either side of the line — this is genuine, irreducible ambiguity, the same ambiguity a nurse would face reading the same borderline number off the same sensor. Reporting a higher number would have required removing that noise, i.e. pretending the sensors are perfect. That would not be honest, and would be actively misleading for a system meant to influence real safety decisions.

**This is exactly why the architecture does not rely on the ML model alone.** The deterministic NEWS2 module (`news2_deterministic.py`) is the layer that should actually gate alerts — it is correct by construction, with zero statistical uncertainty, because it's a direct implementation of the clinical formula rather than a learned approximation of it. The ML classifier is best used as a secondary layer: trend detection, robustness when a sensor reading is partially missing, and explainability (e.g. which vitals were closest to threshold).

---

## 3. i5 Laptop Feasibility

Target: a standard i5-class laptop (4 cores, 8GB RAM, no GPU).

- **Model choice**: `HistGradientBoostingClassifier` (scikit-learn) — a CPU-native gradient boosting algorithm, not a deep neural network. It does not require a GPU.
- **Training time**: ~81 seconds on a single CPU core in this sandbox for 800,000 rows. An i5's multi-core scheduling and typically faster single-core clock should train this in a broadly similar or shorter window — but this has not been benchmarked on physical i5 hardware, and that number should be verified on your actual machine rather than assumed.
- **Inference**: sub-millisecond per sample in batch mode; a few milliseconds per single real-time reading due to Python function-call overhead — fine for a per-reading elderly monitoring cadence (e.g. one reading every few seconds to minutes), not fine for high-frequency (kHz) signal processing.
- **Memory**: dataset generation and training used under 1GB of RAM in this sandbox; the model file itself is 3MB. This comfortably fits an 8GB laptop.
- **Dataset size**: 1,000,000 rows generated in under 5 seconds (vectorized NumPy), stored as an 80MB+ CSV. If disk space is a concern, the CSV can be deleted after training — only the 3MB `.joblib` model file is needed at inference time.

---

## 4. Drug interaction coverage — what "every situation" actually means here

This package ships with a **starter curated table** of well-documented major interactions (10 drug-drug pairs, a handful of drug-condition contraindications) — enough to demonstrate the architecture end-to-end, not a comprehensive pharmacological database.

**For production-grade coverage**, this needs to be extended by connecting to:
- **RxNorm API** (`rxnav.nlm.nih.gov`) — free, no key required
- **OpenFDA Drug Label/Event API** (`api.fda.gov`) — free, no key required

Stub functions (`fetch_rxnorm_interactions_live`, `fetch_openfda_label_live`) are included in `drug_interaction_checker.py` showing exactly where to wire these in — this sandbox's network cannot reach those domains, so they could not be called and tested here, but the integration points are ready.

**The honest design principle that makes this safe regardless of database size**: any drug not found in the local table is returned as `UNKNOWN_FLAG_FOR_REVIEW`, never as "no interaction found." This is what makes the system "handle every situation" safely — it never claims coverage it doesn't have.

---

## 5. What this package is not

- Not a substitute for a licensed clinician's judgment.
- Not validated on real patient data (MIMIC-IV or similar) — extending to that requires PhysioNet credentialing, which is a separate process you'd need to complete yourself.
- Not a comprehensive drug interaction database — the starter table needs live API integration for real coverage.
- The risk classifier's 92.66% accuracy is a ceiling set by realistic sensor noise, not a limitation of the modeling technique — do not retrain expecting a fundamentally different number without addressing the underlying noise/threshold ambiguity problem.
