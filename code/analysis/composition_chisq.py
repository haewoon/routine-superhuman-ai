#!/usr/bin/env python3
"""
Phase 4 compositional contrast: institutional vs creator field.

Two complementary tests:
1. Chi-square on aggregated 2x3 contingency (institutional/creator x
   explicit-only / interface-only / jointly-anchored) and on the 2x2
   collapsed table (explicit-only vs interface-only).
2. Video-level Welch t-tests on per-video proportions of explicit-only,
   interface-only, jointly-anchored within the AI-salient subset.

p-values are computed in closed form (dof=1, dof=2 for chi-square;
normal approximation for Welch given df > 30 in our samples).
This avoids a scipy dependency in the sandboxed environment.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

SUBSET_MAIN = DATA / "ai_salient_subset_main.csv"
SUBSET_FIELD = DATA / "ai_salient_subset_creator_field.csv"
D_LONG = DATA / "dataset_lists" / "D_Long.csv"

OUT = Path(__file__).resolve().parent / "composition_chisq_results.json"
OUT_TEXT = Path(__file__).resolve().parent / "composition_chisq_results.txt"


def chisq_p(chi2: float, dof: int) -> float:
    """Closed-form p-value for chi-square with dof in {1, 2}."""
    if dof == 1:
        return math.erfc(math.sqrt(chi2 / 2.0))
    if dof == 2:
        return math.exp(-chi2 / 2.0)
    # Wilson-Hilferty cube-root transformation for general dof
    h = 2.0 / (9.0 * dof)
    z = ((chi2 / dof) ** (1.0 / 3.0) - (1 - h)) / math.sqrt(h)
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def normal_two_sided_p(t: float) -> float:
    """Two-sided p-value using standard-normal approximation (df > 30 in our samples)."""
    return math.erfc(abs(t) / math.sqrt(2.0))


def chi2_contingency(observed: np.ndarray) -> tuple[float, int, float, np.ndarray]:
    """Pearson chi-square test of independence on a 2-D contingency table."""
    observed = np.asarray(observed, dtype=float)
    row_totals = observed.sum(axis=1, keepdims=True)
    col_totals = observed.sum(axis=0, keepdims=True)
    grand = observed.sum()
    expected = row_totals @ col_totals / grand
    chi2 = float(((observed - expected) ** 2 / expected).sum())
    dof = int((observed.shape[0] - 1) * (observed.shape[1] - 1))
    return chi2, dof, chisq_p(chi2, dof), expected


def welch_t(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    ma, mb = a.mean(), b.mean()
    va, vb = a.var(ddof=1), b.var(ddof=1)
    na, nb = len(a), len(b)
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return 0.0, math.inf, 1.0
    t = (ma - mb) / se
    df_num = (va / na + vb / nb) ** 2
    df_den = (va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1)
    df = df_num / df_den if df_den > 0 else float("inf")
    p = normal_two_sided_p(t)
    return float(t), float(df), float(p)


def derive_overlap_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    explicit = df["has_explicit_ai_naming"].astype(bool)
    interface = df["has_interface_metric_marker"].astype(bool)
    df["explicit_only"] = (explicit & ~interface).astype(int)
    df["interface_only"] = (~explicit & interface).astype(int)
    df["joint"] = (explicit & interface).astype(int)
    df["neither"] = (~explicit & ~interface).astype(int)
    return df


def main() -> None:
    subset_main = pd.read_csv(SUBSET_MAIN)
    subset_field = pd.read_csv(SUBSET_FIELD)
    d_long = pd.read_csv(D_LONG)

    inst_vids = d_long[
        (d_long["phase"] == "Phase 4")
        & (d_long["channel"].isin(["BadukTV", "KBaduk"]))
    ]["video_id"]

    inst = subset_main[subset_main["VideoID"].isin(inst_vids)].copy()
    creator = subset_field.copy()

    inst = derive_overlap_flags(inst)
    creator = derive_overlap_flags(creator)

    # 1) chi-square 2x3 (explicit-only / interface-only / joint)
    inst_counts = np.array(
        [inst["explicit_only"].sum(), inst["interface_only"].sum(), inst["joint"].sum()],
        dtype=float,
    )
    creator_counts = np.array(
        [creator["explicit_only"].sum(), creator["interface_only"].sum(), creator["joint"].sum()],
        dtype=float,
    )
    inst_props = inst_counts / inst_counts.sum()
    creator_props = creator_counts / creator_counts.sum()

    chi2_3, dof_3, p_3, _ = chi2_contingency(np.vstack([inst_counts, creator_counts]))
    chi2_2, dof_2, p_2, _ = chi2_contingency(
        np.vstack([inst_counts[:2], creator_counts[:2]])
    )

    # 2) video-level Welch on per-video proportions (within AI-salient subset)
    inst_video = inst.groupby("VideoID")[["explicit_only", "interface_only", "joint"]].mean()
    creator_video = creator.groupby("VideoID")[["explicit_only", "interface_only", "joint"]].mean()

    welch_results = {}
    for col in ["explicit_only", "interface_only", "joint"]:
        t, df, p = welch_t(creator_video[col].values, inst_video[col].values)
        welch_results[col] = {
            "creator_video_mean": float(creator_video[col].mean()),
            "institutional_video_mean": float(inst_video[col].mean()),
            "n_creator_videos": int(len(creator_video)),
            "n_institutional_videos": int(len(inst_video)),
            "t_stat": t,
            "df": df,
            "p_value_normal_approx": p,
        }

    results = {
        "chi_square_3way_explicit_interface_joint": {
            "institutional_counts": dict(
                zip(["explicit_only", "interface_only", "joint"], inst_counts.tolist())
            ),
            "creator_counts": dict(
                zip(["explicit_only", "interface_only", "joint"], creator_counts.tolist())
            ),
            "institutional_proportions": dict(
                zip(["explicit_only", "interface_only", "joint"], inst_props.tolist())
            ),
            "creator_proportions": dict(
                zip(["explicit_only", "interface_only", "joint"], creator_props.tolist())
            ),
            "chi2": chi2_3,
            "dof": dof_3,
            "p_value": p_3,
        },
        "chi_square_2x2_explicit_vs_interface": {
            "institutional_counts": dict(
                zip(["explicit_only", "interface_only"], inst_counts[:2].tolist())
            ),
            "creator_counts": dict(
                zip(["explicit_only", "interface_only"], creator_counts[:2].tolist())
            ),
            "chi2": chi2_2,
            "dof": dof_2,
            "p_value": p_2,
        },
        "welch_video_level": welch_results,
    }
    OUT.write_text(json.dumps(results, indent=2, ensure_ascii=False))

    lines = [
        "Phase 4 institutional vs creator field: composition contrast",
        "=" * 64,
        "",
        "1) Chi-square (2x3) on aggregated AI-salient sentence counts",
        "-" * 64,
        f"  Institutional ({int(inst_counts.sum())} sentences):",
        f"    explicit-only   : {int(inst_counts[0]):>6} ({inst_props[0]*100:5.1f}%)",
        f"    interface-only  : {int(inst_counts[1]):>6} ({inst_props[1]*100:5.1f}%)",
        f"    jointly anchored: {int(inst_counts[2]):>6} ({inst_props[2]*100:5.1f}%)",
        f"  Creator field ({int(creator_counts.sum())} sentences):",
        f"    explicit-only   : {int(creator_counts[0]):>6} ({creator_props[0]*100:5.1f}%)",
        f"    interface-only  : {int(creator_counts[1]):>6} ({creator_props[1]*100:5.1f}%)",
        f"    jointly anchored: {int(creator_counts[2]):>6} ({creator_props[2]*100:5.1f}%)",
        f"  chi^2({dof_3}) = {chi2_3:.2f}, p = {p_3:.3g}",
        "",
        "2) Chi-square (2x2) on explicit-only vs interface-only only",
        "-" * 64,
        f"  chi^2(1) = {chi2_2:.2f}, p = {p_2:.3g}",
        "",
        "3) Video-level Welch t-tests on per-video proportions (creator - institutional)",
        "-" * 64,
    ]
    for col, r in welch_results.items():
        lines.append(
            f"  {col:>15}: creator mean = {r['creator_video_mean']:.3f} (n={r['n_creator_videos']}), "
            f"institutional mean = {r['institutional_video_mean']:.3f} (n={r['n_institutional_videos']}), "
            f"t = {r['t_stat']:.2f}, df ~ {r['df']:.0f}, p = {r['p_value_normal_approx']:.3g} (normal approx)"
        )
    OUT_TEXT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
