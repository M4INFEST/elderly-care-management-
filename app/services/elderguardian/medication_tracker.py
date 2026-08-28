"""
medication_tracker.py

Medication Adherence Agent + Ad-Hoc Intake & Safety Re-Check Agent
(from the ElderGuardian AI spec).

Every time a medication event is logged -- whether it's a scheduled dose
confirmation or a random/ad-hoc dose (e.g. an OTC painkiller not on the
regular list) -- this module re-runs the full drug interaction check
against the patient's current medication list. This is the safety-critical
loop: unscheduled intake is exactly the scenario most likely to cause harm,
and it must never bypass the interaction check.
"""

import uuid
import datetime
from dataclasses import dataclass, field

from drug_interaction_checker import check_full_medication_list


@dataclass
class MedicationEvent:
    drug_name: str
    dosage: str = "unknown"
    scheduled_time: str = None
    source: str = "ad_hoc"          # "scheduled" | "ad_hoc" | "caregiver_administered"
    detection_method: str = "manual_confirm"
    confidence: float = 1.0
    event_id: str = field(default_factory=lambda: f"MED-EVT-{uuid.uuid4().hex[:8]}")
    actual_time_taken: str = field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z"
    )


class PatientMedicationLog:
    def __init__(self, patient_id: str, current_medications: list, conditions: list = None):
        self.patient_id = patient_id
        self.current_medications = list(current_medications)  # the "regular" list
        self.conditions = conditions or []
        self.events: list[MedicationEvent] = []

    def log_scheduled_dose(self, drug_name, dosage, scheduled_time, actual_time_taken=None):
        event = MedicationEvent(
            drug_name=drug_name, dosage=dosage, scheduled_time=scheduled_time,
            source="scheduled",
            actual_time_taken=actual_time_taken or datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z",
        )
        self.events.append(event)
        return self._process(event)

    def log_ad_hoc_dose(self, drug_name, dosage="unknown", detection_method="manual_confirm"):
        """
        Captures a random/unscheduled dose (e.g. via Telegram bot confirmation).
        Adds it to the active medication list for interaction purposes and
        IMMEDIATELY re-runs the safety check.
        """
        event = MedicationEvent(
            drug_name=drug_name, dosage=dosage, source="ad_hoc",
            detection_method=detection_method,
        )
        self.events.append(event)
        if drug_name not in self.current_medications:
            self.current_medications.append(drug_name)
        return self._process(event, is_ad_hoc=True)

    def check_adherence(self, expected_schedule: list) -> dict:
        """
        expected_schedule: list of dicts like
            {"drug_name": "Metformin", "scheduled_time": "2026-08-04T08:00:00Z"}
        Compares against logged scheduled events to find missed/late doses.
        """
        taken = {
            (e.drug_name.lower(), e.scheduled_time)
            for e in self.events if e.source == "scheduled"
        }
        missed = []
        for item in expected_schedule:
            key = (item["drug_name"].lower(), item["scheduled_time"])
            if key not in taken:
                missed.append(item)
        return {
            "patient_id": self.patient_id,
            "missed_doses": missed,
            "missed_count": len(missed),
        }

    def _process(self, event: MedicationEvent, is_ad_hoc: bool = False) -> dict:
        safety_check = check_full_medication_list(self.current_medications, self.conditions)
        result = {
            "event": event.__dict__,
            "is_ad_hoc": is_ad_hoc,
            "safety_check_triggered": True,
            "safety_check_result": safety_check,
            "action_required": (
                "IMMEDIATE" if safety_check["overall_status"] == "RED_ALERT"
                else "REVIEW" if safety_check["overall_status"] in
                    ("MANUAL_REVIEW_REQUIRED", "CAUTION")
                else "NONE"
            ),
        }
        return result


if __name__ == "__main__":
    import json
    log = PatientMedicationLog(
        patient_id="P-2026-001",
        current_medications=["Warfarin"],
        conditions=["Chronic Kidney Disease"],
    )
    print("--- Scheduled dose ---")
    print(json.dumps(log.log_scheduled_dose("Warfarin", "5mg", "2026-08-04T08:00:00Z"), indent=2, default=str))

    print("\n--- Ad-hoc dose (random OTC medicine taken) ---")
    result = log.log_ad_hoc_dose("Ibuprofen", "400mg")
    print(json.dumps(result, indent=2, default=str))
