#!/usr/bin/env python3
"""
Bootstrap stability checks for reliability and audit-derived metrics.

Without performing additional manual coding, this script reports
stratified bootstrap CIs for:

 1. Strict-positive precision (150-row audit; ManualStrictVisible).
 2. False-negative bound (255-row audit; ManualOvertVisible/AIRelevant).

We use B=10,000 bootstrap resamples with stratification on:
 - Phase for the precision audit (Phase 3 vs Phase 4 strata)
 - WindowSetting for the false-negative audit

Outputs JSON and human-readable text alongside this script.
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

PRECISION_AUDIT = DATA / "validation" / "strict_precision_audit_v3.csv"
FN_AUDIT = DATA / "validation" / "false_negative_audit_v1.csv"
ANSWER_KEY = DATA / "intercoder_sample" / "answer_key.csv"

OUT_JSON = Path(__file__).resolve().parent / "bootstrap_stability_results.json"
OUT_TXT = Path(__file__).resolve().parent / "bootstrap_stability_results.txt"

B = 10_000
SEED = 20260516


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    halfwidth = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (center - halfwidth, center + halfwidth)


def cohens_kappa(a: list[bool], b: list[bool]) -> float:
    n = len(a)
    if n == 0:
        return float("nan")
    tp = sum(1 for x, y in zip(a, b) if x and y)
    tn = sum(1 for x, y in zip(a, b) if not x and not y)
    fp = sum(1 for x, y in zip(a, b) if not x and y)
    fn = sum(1 for x, y in zip(a, b) if x and not y)
    po = (tp + tn) / n
    pa_yes = (tp + fn) / n
    pb_yes = (tp + fp) / n
    pe = pa_yes * pb_yes + (1 - pa_yes) * (1 - pb_yes)
    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1 - pe)


def stratified_bootstrap_mean(df: pd.DataFrame, value_col: str, strata_col: str | None,
                              rng: random.Random) -> list[float]:
    means = []
    if strata_col is None:
        groups = [df]
    else:
        groups = [g for _, g in df.groupby(strata_col)]
    sizes = [len(g) for g in groups]
    values_per_stratum = [g[value_col].values for g in groups]
    for _ in range(B):
        sample_mean_num = 0.0
        sample_mean_den = 0
        for vals, n in zip(values_per_stratum, sizes):
            idx = np.array([rng.randint(0, n - 1) for _ in range(n)])
            sample_mean_num += vals[idx].sum()
            sample_mean_den += n
        means.append(sample_mean_num / sample_mean_den)
    return means


def stratified_bootstrap_kappa(a: np.ndarray, b: np.ndarray, strata: np.ndarray,
                                rng: random.Random) -> list[float]:
    unique_strata = np.unique(strata)
    indices_by_s = {s: np.where(strata == s)[0] for s in unique_strata}
    kappas = []
    n = len(a)
    for _ in range(B):
        sampled = []
        for s in unique_strata:
            idx = indices_by_s[s]
            k = len(idx)
            sampled.extend(rng.choices(list(idx), k=k))
        sampled = np.array(sampled, dtype=int)
        kappas.append(cohens_kappa(list(a[sampled].astype(bool)),
                                    list(b[sampled].astype(bool))))
    return kappas


def pct_ci(samples: list[float], alpha: float = 0.05) -> tuple[float, float]:
    arr = np.array(samples)
    return float(np.quantile(arr, alpha / 2)), float(np.quantile(arr, 1 - alpha / 2))


def main() -> None:
    rng = random.Random(SEED)
    results: dict = {"bootstrap_B": B, "seed": SEED}

    # --- 1. Precision audit ---
    prec = pd.read_csv(PRECISION_AUDIT)
    prec["tp"] = (prec["ManualStrictVisible"] == 1).astype(int)
    k = int(prec["tp"].sum())
    n_total = len(prec)
    obs_prec = k / n_total
    wilson = wilson_ci(k, n_total)
    boot = stratified_bootstrap_mean(prec, "tp", "Phase", rng)
    bca_low, bca_high = pct_ci(boot)
    results["precision_audit"] = {
        "n": n_total,
        "n_true_positive": k,
        "observed_precision": obs_prec,
        "wilson_95ci": wilson,
        "stratified_bootstrap_95ci": [bca_low, bca_high],
        "stratification": "Phase",
    }

    # By phase, observed precision and Wilson CI
    by_phase = []
    for phase, g in prec.groupby("Phase"):
        kk = int(g["tp"].sum())
        nn = len(g)
        by_phase.append({
            "phase": phase,
            "n": nn,
            "n_tp": kk,
            "precision": kk / nn,
            "wilson_95ci": wilson_ci(kk, nn),
        })
    results["precision_audit_by_phase"] = by_phase

    # --- 2. False-negative audit ---
    fn = pd.read_csv(FN_AUDIT)
    # A miss is an overtly AI-visible sentence the strict backbone did NOT already
    # capture. Rows with is_ai_salient_strict are true positives, not misses.
    overt = fn["ManualOvertVisible"].fillna(0).astype(int) == 1
    captured = fn["is_ai_salient_strict"].map(lambda v: str(v).strip().lower() == "true")
    fn["missed"] = (overt & ~captured).astype(int)
    k = int(fn["missed"].sum())
    n_total = len(fn)
    obs_rate = k / n_total
    wilson = wilson_ci(k, n_total)
    strata_col = "WindowSetting" if "WindowSetting" in fn.columns else None
    boot = stratified_bootstrap_mean(fn, "missed", strata_col, rng)
    bca_low, bca_high = pct_ci(boot)
    results["false_negative_audit"] = {
        "n": n_total,
        "n_missed_overt": k,
        "miss_rate": obs_rate,
        "wilson_95ci": wilson,
        "stratified_bootstrap_95ci": [bca_low, bca_high],
        "stratification": strata_col,
    }

    OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False))

    lines = [
        f"Bootstrap stability checks (B = {B:,}, seed = {SEED})",
        "=" * 64,
        "",
        "1) Strict-positive precision audit (150 sentences)",
        "-" * 64,
        f"  n = {results['precision_audit']['n']}, "
        f"true positives = {results['precision_audit']['n_true_positive']}",
        f"  observed precision = {results['precision_audit']['observed_precision']:.3f}",
        f"  Wilson 95% CI = [{results['precision_audit']['wilson_95ci'][0]:.3f}, "
        f"{results['precision_audit']['wilson_95ci'][1]:.3f}]",
        f"  Stratified bootstrap (Phase) 95% CI = "
        f"[{results['precision_audit']['stratified_bootstrap_95ci'][0]:.3f}, "
        f"{results['precision_audit']['stratified_bootstrap_95ci'][1]:.3f}]",
    ]
    lines.append("  By phase:")
    for p in by_phase:
        lines.append(
            f"    {p['phase']}: n={p['n']}, precision={p['precision']:.3f}, "
            f"Wilson 95% CI=[{p['wilson_95ci'][0]:.3f}, {p['wilson_95ci'][1]:.3f}]"
        )

    lines += [
        "",
        "2) False-negative audit (255 sentences, late-period windows)",
        "-" * 64,
        f"  n = {results['false_negative_audit']['n']}, "
        f"overt misses = {results['false_negative_audit']['n_missed_overt']}",
        f"  observed miss rate = {results['false_negative_audit']['miss_rate']:.3f}",
        f"  Wilson 95% CI = [{results['false_negative_audit']['wilson_95ci'][0]:.3f}, "
        f"{results['false_negative_audit']['wilson_95ci'][1]:.3f}]",
        f"  Stratified bootstrap (WindowSetting) 95% CI = "
        f"[{results['false_negative_audit']['stratified_bootstrap_95ci'][0]:.3f}, "
        f"{results['false_negative_audit']['stratified_bootstrap_95ci'][1]:.3f}]",
        "",
    ]

    OUT_TXT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
