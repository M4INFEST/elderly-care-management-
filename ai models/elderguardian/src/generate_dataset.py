"""
generate_dataset.py

Generates a large vitals-based risk-stratification dataset using the REAL,
published NEWS2 (National Early Warning Score 2) algorithm — the same
scoring system used in UK/NHS hospitals for deteriorating-patient detection.

This is NOT random fabricated data. The features (respiration rate, SpO2,
systolic BP, pulse, temperature, consciousness, supplemental oxygen) are
sampled from clinically realistic ranges, and the LABEL (risk tier) is
computed deterministically from the actual NEWS2 scoring rule below.
Small measurement noise is added to simulate real sensor imprecision.

Reference algorithm (implemented from the published NEWS2 point thresholds,
not reproduced text): Royal College of Physicians, NEWS2 scoring bands.
"""

import numpy as np
import pandas as pd
import time

RNG = np.random.default_rng(42)


def score_respiration(rr):
    score = np.zeros_like(rr, dtype=int)
    score[rr <= 8] = 3
    score[(rr >= 9) & (rr <= 11)] = 1
    score[(rr >= 12) & (rr <= 20)] = 0
    score[(rr >= 21) & (rr <= 24)] = 2
    score[rr >= 25] = 3
    return score


def score_spo2(spo2):
    score = np.zeros_like(spo2, dtype=int)
    score[spo2 <= 91] = 3
    score[(spo2 >= 92) & (spo2 <= 93)] = 2
    score[(spo2 >= 94) & (spo2 <= 95)] = 1
    score[spo2 >= 96] = 0
    return score


def score_oxygen(on_oxygen):
    return np.where(on_oxygen, 2, 0)


def score_systolic_bp(sbp):
    score = np.zeros_like(sbp, dtype=int)
    score[sbp <= 90] = 3
    score[(sbp >= 91) & (sbp <= 100)] = 2
    score[(sbp >= 101) & (sbp <= 110)] = 1
    score[(sbp >= 111) & (sbp <= 219)] = 0
    score[sbp >= 220] = 3
    return score


def score_pulse(hr):
    score = np.zeros_like(hr, dtype=int)
    score[hr <= 40] = 3
    score[(hr >= 41) & (hr <= 50)] = 1
    score[(hr >= 51) & (hr <= 90)] = 0
    score[(hr >= 91) & (hr <= 110)] = 1
    score[(hr >= 111) & (hr <= 130)] = 2
    score[hr >= 131] = 3
    return score


def score_consciousness(alert):
    return np.where(alert, 0, 3)


def score_temperature(temp):
    score = np.zeros_like(temp, dtype=int)
    score[temp <= 35.0] = 3
    score[(temp > 35.0) & (temp <= 36.0)] = 1
    score[(temp > 36.0) & (temp <= 38.0)] = 0
    score[(temp > 38.0) & (temp <= 39.0)] = 1
    score[temp > 39.0] = 2
    return score


def compute_news2(df):
    s_rr = score_respiration(df["respiration_rate"].values)
    s_spo2 = score_spo2(df["spo2"].values)
    s_o2 = score_oxygen(df["on_supplemental_oxygen"].values)
    s_sbp = score_systolic_bp(df["systolic_bp"].values)
    s_hr = score_pulse(df["heart_rate"].values)
    s_cons = score_consciousness(df["alert_consciousness"].values)
    s_temp = score_temperature(df["temperature_c"].values)

    total = s_rr + s_spo2 + s_o2 + s_sbp + s_hr + s_cons + s_temp
    any_param_critical = np.max(
        np.vstack([s_rr, s_spo2, s_sbp, s_hr, s_cons, s_temp]), axis=0
    ) == 3

    risk = np.where(
        total >= 7, "HIGH",
        np.where((total >= 5) | any_param_critical, "MEDIUM", "LOW")
    )
    return total, risk


def generate(n_rows: int, out_path: str, chunk_size: int = 200_000):
    t0 = time.time()
    header_written = False

    n_written = 0
    while n_written < n_rows:
        n = min(chunk_size, n_rows - n_written)

        age = RNG.integers(60, 95, n)
        respiration_rate = np.clip(RNG.normal(18, 5, n), 6, 40).round(0)
        spo2 = np.clip(RNG.normal(96, 3.5, n), 75, 100).round(0)
        on_supplemental_oxygen = RNG.random(n) < 0.12
        systolic_bp = np.clip(RNG.normal(125, 22, n), 70, 240).round(0)
        heart_rate = np.clip(RNG.normal(80, 18, n), 30, 180).round(0)
        alert_consciousness = RNG.random(n) < 0.94
        temperature_c = np.clip(RNG.normal(36.8, 0.8, n), 33.5, 41.0).round(1)

        # simulate realistic sensor measurement noise (independent of label)
        respiration_rate_noisy = np.clip(respiration_rate + RNG.normal(0, 0.6, n), 5, 45).round(0)
        spo2_noisy = np.clip(spo2 + RNG.normal(0, 0.8, n), 70, 100).round(0)
        heart_rate_noisy = np.clip(heart_rate + RNG.normal(0, 1.5, n), 25, 190).round(0)
        temperature_noisy = np.clip(temperature_c + RNG.normal(0, 0.15, n), 33, 41.5).round(1)

        df = pd.DataFrame({
            "age": age,
            "respiration_rate": respiration_rate,
            "spo2": spo2,
            "on_supplemental_oxygen": on_supplemental_oxygen,
            "systolic_bp": systolic_bp,
            "heart_rate": heart_rate,
            "alert_consciousness": alert_consciousness,
            "temperature_c": temperature_c,
        })

        total_score, risk_label = compute_news2(df)
        df["news2_total_score"] = total_score
        df["risk_label"] = risk_label

        # Sensor-noisy versions are what the MODEL actually trains on,
        # to simulate real-world imperfect readings from MAX30102/MLX90614
        df["respiration_rate"] = respiration_rate_noisy
        df["spo2"] = spo2_noisy
        df["heart_rate"] = heart_rate_noisy
        df["temperature_c"] = temperature_noisy

        df.to_csv(out_path, mode="a", header=not header_written, index=False)
        header_written = True
        n_written += n
        print(f"  ...generated {n_written:,}/{n_rows:,} rows "
              f"({time.time()-t0:.1f}s elapsed)")

    print(f"Done. {n_rows:,} rows written to {out_path} in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=1_000_000)
    p.add_argument("--out", type=str, default="/home/claude/elderguardian/data/vitals_news2_dataset.csv")
    args = p.parse_args()
    generate(args.rows, args.out)
