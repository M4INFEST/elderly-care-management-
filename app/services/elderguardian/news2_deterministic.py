"""
news2_deterministic.py

PRIMARY safety layer: deterministic NEWS2 risk scoring.

Unlike the ML classifier (which is a secondary/explainability layer trained
on noisy sensor data), this module is a direct implementation of the
published NEWS2 point-scoring rule. Given a vitals reading, it is correct
by construction — there is no "accuracy" to report because it isn't
predicting anything, it's applying the same clinical formula a nurse would
apply by hand.

Recommended architecture: run BOTH. This deterministic scorer is what
should actually gate alerts. The ML model (risk_classifier.joblib) is
useful for trend analysis, robustness to partial/noisy sensor data, and
explaining which factors are driving a score — but it should never be the
sole authority for a safety-critical alert.
"""

from dataclasses import dataclass


@dataclass
class VitalsReading:
    respiration_rate: float
    spo2: float
    on_supplemental_oxygen: bool
    systolic_bp: float
    heart_rate: float
    alert_consciousness: bool
    temperature_c: float


def _score_respiration(rr):
    if rr <= 8: return 3
    if rr <= 11: return 1
    if rr <= 20: return 0
    if rr <= 24: return 2
    return 3


def _score_spo2(spo2):
    if spo2 <= 91: return 3
    if spo2 <= 93: return 2
    if spo2 <= 95: return 1
    return 0


def _score_oxygen(on_o2):
    return 2 if on_o2 else 0


def _score_sbp(sbp):
    if sbp <= 90: return 3
    if sbp <= 100: return 2
    if sbp <= 110: return 1
    if sbp <= 219: return 0
    return 3


def _score_hr(hr):
    if hr <= 40: return 3
    if hr <= 50: return 1
    if hr <= 90: return 0
    if hr <= 110: return 1
    if hr <= 130: return 2
    return 3


def _score_consciousness(alert):
    return 0 if alert else 3


def _score_temp(t):
    if t <= 35.0: return 3
    if t <= 36.0: return 1
    if t <= 38.0: return 0
    if t <= 39.0: return 1
    return 2


def score_news2(v: VitalsReading) -> dict:
    sub_scores = {
        "respiration_rate": _score_respiration(v.respiration_rate),
        "spo2": _score_spo2(v.spo2),
        "supplemental_oxygen": _score_oxygen(v.on_supplemental_oxygen),
        "systolic_bp": _score_sbp(v.systolic_bp),
        "heart_rate": _score_hr(v.heart_rate),
        "consciousness": _score_consciousness(v.alert_consciousness),
        "temperature": _score_temp(v.temperature_c),
    }
    total = sum(sub_scores.values())
    any_critical = any(s == 3 for k, s in sub_scores.items()
                        if k != "supplemental_oxygen")

    if total >= 7:
        risk = "HIGH"
    elif total >= 5 or any_critical:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "total_score": total,
        "risk_tier": risk,
        "sub_scores": sub_scores,
        "single_parameter_critical": any_critical,
        "hitl_review_required": risk in ("HIGH", "MEDIUM"),
    }


if __name__ == "__main__":
    example = VitalsReading(
        respiration_rate=23, spo2=93, on_supplemental_oxygen=True,
        systolic_bp=98, heart_rate=118, alert_consciousness=True,
        temperature_c=38.6,
    )
    import json
    print(json.dumps(score_news2(example), indent=2))
