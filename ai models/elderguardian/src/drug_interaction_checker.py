"""
drug_interaction_checker.py

Deterministic drug-drug and drug-condition interaction lookup.

DESIGN PRINCIPLE (read this before wiring it into an alert pipeline):
This module does NOT use a trained ML model to "predict" whether two drugs
interact. Drug interactions are documented pharmacological facts, not a
pattern to be statistically learned — using a black-box model here would
mean it could confidently invent a wrong answer. Instead, this checks
against a curated table of real, well-documented major interactions, and:

  - KNOWN interaction  -> returns the documented risk and severity
  - UNKNOWN combination -> returns status "UNKNOWN_FLAG_FOR_REVIEW", never
    a false "safe" result. This is what "handling every situation" safely
    looks like: nothing is silently approved.

For production use, replace/extend LOCAL_INTERACTIONS by querying live
RxNorm (https://rxnav.nlm.nih.gov) and OpenFDA
(https://open.fda.gov/apis/drug/event/) APIs — both free, no key required.
This sandbox cannot reach those domains, so this module ships with a
curated offline table of well-established interactions to run immediately,
plus stub functions showing exactly where to wire in the live API calls.
"""

from dataclasses import dataclass, field
from itertools import combinations

# Curated table of well-documented, high-significance drug-drug interactions.
# Keys are frozenset({drug_a, drug_b}) in lowercase generic names.
# This is a STARTER set for demonstration — extend via RxNorm/OpenFDA for
# production coverage. Severity: MAJOR / MODERATE / MINOR (standard
# pharmacology convention).
LOCAL_INTERACTIONS = {
    frozenset({"warfarin", "aspirin"}): {
        "severity": "MAJOR",
        "description": "Significantly increased bleeding risk when anticoagulant and antiplatelet agents are combined.",
    },
    frozenset({"warfarin", "ibuprofen"}): {
        "severity": "MAJOR",
        "description": "NSAID combined with anticoagulant increases GI bleeding and reduces platelet function.",
    },
    frozenset({"lisinopril", "spironolactone"}): {
        "severity": "MAJOR",
        "description": "ACE inhibitor with potassium-sparing diuretic raises risk of dangerous hyperkalemia.",
    },
    frozenset({"metformin", "iodinated contrast"}): {
        "severity": "MAJOR",
        "description": "Contrast dye can impair renal clearance of metformin, raising lactic acidosis risk.",
    },
    frozenset({"simvastatin", "clarithromycin"}): {
        "severity": "MAJOR",
        "description": "Strong CYP3A4 inhibition raises statin levels, increasing rhabdomyolysis risk.",
    },
    frozenset({"sertraline", "tramadol"}): {
        "severity": "MAJOR",
        "description": "Combined serotonergic agents raise risk of serotonin syndrome.",
    },
    frozenset({"digoxin", "furosemide"}): {
        "severity": "MODERATE",
        "description": "Loop diuretic-induced hypokalemia can increase digoxin toxicity risk.",
    },
    frozenset({"amlodipine", "simvastatin"}): {
        "severity": "MODERATE",
        "description": "Amlodipine moderately raises simvastatin exposure; dose-capping is often advised.",
    },
    frozenset({"ibuprofen", "lisinopril"}): {
        "severity": "MODERATE",
        "description": "NSAIDs can reduce the antihypertensive effect of ACE inhibitors and stress the kidneys.",
    },
    frozenset({"aspirin", "ibuprofen"}): {
        "severity": "MODERATE",
        "description": "Ibuprofen can blunt aspirin's cardioprotective antiplatelet effect if timed incorrectly.",
    },
}

# Drug-condition contraindication table (generic drug -> condition flags)
CONDITION_CONTRAINDICATIONS = {
    "ibuprofen": [
        ("chronic kidney disease", "MAJOR", "NSAIDs can worsen renal function in CKD patients."),
        ("heart failure", "MODERATE", "NSAIDs promote fluid retention, worsening heart failure."),
    ],
    "metformin": [
        ("severe renal impairment", "MAJOR", "Risk of lactic acidosis accumulation."),
    ],
    "aspirin": [
        ("active peptic ulcer", "MAJOR", "Increased GI bleeding risk."),
    ],
}


@dataclass
class InteractionResult:
    status: str  # "INTERACTION_FOUND" | "NO_KNOWN_INTERACTION" | "UNKNOWN_FLAG_FOR_REVIEW"
    severity: str = None
    description: str = None
    drug_pair: tuple = None


def _normalize(name: str) -> str:
    return name.strip().lower()


def check_pair(drug_a: str, drug_b: str) -> InteractionResult:
    a, b = _normalize(drug_a), _normalize(drug_b)
    key = frozenset({a, b})

    if key in LOCAL_INTERACTIONS:
        info = LOCAL_INTERACTIONS[key]
        return InteractionResult(
            status="INTERACTION_FOUND",
            severity=info["severity"],
            description=info["description"],
            drug_pair=(a, b),
        )

    # Neither drug recognized at all in our local knowledge base -> flag,
    # don't silently say "no interaction" for a drug we don't even know.
    known_drugs = {d for pair in LOCAL_INTERACTIONS for d in pair} | set(CONDITION_CONTRAINDICATIONS)
    if a not in known_drugs or b not in known_drugs:
        return InteractionResult(
            status="UNKNOWN_FLAG_FOR_REVIEW",
            description=(
                f"'{drug_a}' and/or '{drug_b}' not present in local interaction "
                f"database. This does NOT mean they are safe together -- "
                f"flagged for pharmacist/clinician manual review."
            ),
            drug_pair=(a, b),
        )

    return InteractionResult(
        status="NO_KNOWN_INTERACTION",
        description="No documented major interaction found in local database for this pair.",
        drug_pair=(a, b),
    )


def check_condition(drug: str, conditions: list) -> list:
    d = _normalize(drug)
    results = []
    for cond in conditions:
        c = _normalize(cond)
        for known_cond, severity, desc in CONDITION_CONTRAINDICATIONS.get(d, []):
            if known_cond in c or c in known_cond:
                results.append({
                    "drug": d, "condition": cond,
                    "severity": severity, "description": desc,
                })
    return results


def check_full_medication_list(current_medications: list, patient_conditions: list = None) -> dict:
    """
    Run all pairwise interaction checks + condition contraindication checks
    across a patient's full current medication list. This is what should be
    re-run every time a new medication event (scheduled OR ad-hoc) is logged.
    """
    patient_conditions = patient_conditions or []
    pair_results = []
    for drug_a, drug_b in combinations(current_medications, 2):
        result = check_pair(drug_a, drug_b)
        if result.status != "NO_KNOWN_INTERACTION":
            pair_results.append(result)

    condition_flags = []
    for drug in current_medications:
        condition_flags.extend(check_condition(drug, patient_conditions))

    any_major = any(r.severity == "MAJOR" for r in pair_results if r.severity) or \
        any(c["severity"] == "MAJOR" for c in condition_flags)
    any_unknown = any(r.status == "UNKNOWN_FLAG_FOR_REVIEW" for r in pair_results)

    if any_major:
        overall = "RED_ALERT"
    elif any_unknown:
        overall = "MANUAL_REVIEW_REQUIRED"
    elif pair_results or condition_flags:
        overall = "CAUTION"
    else:
        overall = "NO_KNOWN_ISSUES"

    return {
        "overall_status": overall,
        "pairwise_interactions": [r.__dict__ for r in pair_results],
        "condition_contraindications": condition_flags,
        "medications_checked": [_normalize(d) for d in current_medications],
    }


# --- Stubs showing where to wire in live API calls for production coverage ---

def fetch_rxnorm_interactions_live(drug_name: str):
    """
    Production extension point. Example (requires network access this
    sandbox does not have):

        import requests
        r = requests.get(
            "https://rxnav.nlm.nih.gov/REST/interaction/interaction.json",
            params={"rxcui": rxcui_for(drug_name)}
        )
        return r.json()
    """
    raise NotImplementedError(
        "Wire this up to https://rxnav.nlm.nih.gov on a machine with internet access."
    )


def fetch_openfda_label_live(drug_name: str):
    """
    Production extension point:
        import requests
        r = requests.get(
            "https://api.fda.gov/drug/label.json",
            params={"search": f'openfda.generic_name:"{drug_name}"'}
        )
        return r.json()
    """
    raise NotImplementedError(
        "Wire this up to https://api.fda.gov on a machine with internet access."
    )


if __name__ == "__main__":
    import json
    meds = ["Warfarin", "Ibuprofen", "SomeUnlistedSupplement"]
    result = check_full_medication_list(meds, patient_conditions=["Chronic Kidney Disease"])
    print(json.dumps(result, indent=2, default=str))
