"""
CareCompanion Clinical AI Prediction Engine
Calculates overall health scores, risk scores, and clinical recommendations using ElderGuardian.
"""
import os
import joblib
import pandas as pd
from app.services.elderguardian.news2_deterministic import VitalsReading, score_news2
from app.services.elderguardian.drug_interaction_checker import check_full_medication_list

_model_path = os.path.join(os.path.dirname(__file__), "elderguardian", "risk_classifier.joblib")
_model_data = joblib.load(_model_path)
_risk_model = _model_data["model"]
_features = _model_data["features"]

def assess_patient_risk(vitals_row: dict, current_meds: list, patient_conditions: list, age: int = 70) -> dict:
    """
    Evaluates clinical risk level using deterministic NEWS2 and secondary ML tier.
    """
    # 1. PRIMARY gate — deterministic, always correct by construction
    v = VitalsReading(
        respiration_rate=vitals_row.get('respiratory_rate', 18),
        spo2=vitals_row.get('oxygen_level', 98),
        on_supplemental_oxygen=vitals_row.get('on_oxygen', False),
        systolic_bp=vitals_row.get('bp_systolic', 120),
        heart_rate=vitals_row.get('heart_rate', 72),
        alert_consciousness=vitals_row.get('is_alert', True),
        temperature_c=vitals_row.get('temperature', 36.6),
    )
    news2_result = score_news2(v)

    # 2. SECONDARY — ML tier, for trend/explainability only
    feature_dict = {
        "age": age,
        "respiration_rate": v.respiration_rate,
        "spo2": v.spo2,
        "on_supplemental_oxygen": int(v.on_supplemental_oxygen),
        "systolic_bp": v.systolic_bp,
        "heart_rate": v.heart_rate,
        "alert_consciousness": int(v.alert_consciousness),
        "temperature_c": v.temperature_c,
    }
    
    # Add engineered features
    feature_dict["rr_low_flag"] = int(v.respiration_rate <= 11)
    feature_dict["rr_high_flag"] = int(v.respiration_rate >= 21)
    feature_dict["spo2_low_flag"] = int(v.spo2 <= 95)
    feature_dict["sbp_low_flag"] = int(v.systolic_bp <= 100)
    feature_dict["sbp_high_flag"] = int(v.systolic_bp >= 220)
    feature_dict["hr_low_flag"] = int(v.heart_rate <= 50)
    feature_dict["hr_high_flag"] = int(v.heart_rate >= 111)
    feature_dict["temp_low_flag"] = int(v.temperature_c <= 36.0)
    feature_dict["temp_high_flag"] = int(v.temperature_c > 38.0)

    # Create dataframe in correct order
    df = pd.DataFrame([feature_dict], columns=_features)
    ml_tier = _risk_model.predict(df)[0]

    # 3. Drug interactions
    interactions = check_full_medication_list(current_meds, patient_conditions)

    return {
        "news2": news2_result,
        "ml_secondary_tier": ml_tier,
        "interactions": interactions,
    }
