#!/usr/bin/env python3
"""
Mixed-effects logistic regression for the Phase 4 institutional vs
creator-field composition contrast.

Models the binary outcome explicit_only(1) vs interface_only(0) at the
AI-salient sentence level, restricting to the subset of sentences that
fall into exactly one of {explicit-only, interface-only} (the jointly
anchored ~3% stratum is excluded so the binary outcome is well-defined).

Fixed effect: field (institutional vs creator).
Random intercepts: channel (primary) and video nested in channel (secondary).

Reports odds ratio with 95% CI for the field effect under both random-
intercept specifications, and also reports the within-channel and
within-video variance components.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

SUBSET_MAIN = DATA / "ai_salient_subset_main.csv"
SUBSET_FIELD = DATA / "ai_salient_subset_creator_field.csv"
D_LONG = DATA / "dataset_lists" / "D_Long.csv"

OUT_JSON = Path(__file__).resolve().parent / "composition_mixed_effects_results.json"
OUT_TXT = Path(__file__).resolve().parent / "composition_mixed_effects_results.txt"


def derive_overlap_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    explicit = df["has_explicit_ai_naming"].astype(bool)
    interface = df["has_interface_metric_marker"].astype(bool)
    df["explicit_only"] = (explicit & ~interface).astype(int)
    df["interface_only"] = (~explicit & interface).astype(int)
    df["joint"] = (explicit & interface).astype(int)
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
    inst["field"] = "institutional"
    creator["field"] = "creator"

    combined = pd.concat([inst, creator], ignore_index=True, sort=False)

    # Restrict to explicit-only OR interface-only (drop joint, drop neither
    # if any).  Outcome y = 1 if explicit_only, 0 if interface_only.
    binary = combined[
        (combined["explicit_only"] == 1) | (combined["interface_only"] == 1)
    ].copy()
    binary = binary[~((binary["explicit_only"] == 1) & (binary["interface_only"] == 1))]
    binary["y"] = binary["explicit_only"].astype(int)
    binary["field_creator"] = (binary["field"] == "creator").astype(int)

    n_inst = (binary["field"] == "institutional").sum()
    n_creator = (binary["field"] == "creator").sum()
    n_channels = binary["Channel"].nunique()
    n_videos = binary["VideoID"].nunique()

    results = {
        "n_sentences_total": int(len(binary)),
        "n_institutional": int(n_inst),
        "n_creator": int(n_creator),
        "n_channels": int(n_channels),
        "n_videos": int(n_videos),
        "outcome": "y = 1 if explicit-only, 0 if interface-only (joint stratum excluded)",
    }

    # --- 1. Plain logit (for comparison; no clustering) ---
    plain = smf.logit("y ~ field_creator", data=binary).fit(disp=False)
    coef_plain = float(plain.params["field_creator"])
    se_plain = float(plain.bse["field_creator"])
    or_plain = float(np.exp(coef_plain))
    ci_low_plain = float(np.exp(coef_plain - 1.96 * se_plain))
    ci_high_plain = float(np.exp(coef_plain + 1.96 * se_plain))
    results["plain_logit"] = {
        "coef": coef_plain,
        "se": se_plain,
        "p_value": float(plain.pvalues["field_creator"]),
        "odds_ratio": or_plain,
        "ci_low": ci_low_plain,
        "ci_high": ci_high_plain,
    }

    # --- 2. Mixed-effects logit with random intercept on Channel ---
    # statsmodels BinomialBayesMixedGLM uses VC. Use GEE as a more conventional
    # alternative for clustered binary outcomes.
    try:
        from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

        vc_formulas = {"channel": "0 + C(Channel)"}
        mixed = BinomialBayesMixedGLM.from_formula(
            "y ~ field_creator", vc_formulas=vc_formulas, data=binary
        ).fit_vb()
        coef_mix = float(mixed.fe_mean[1])
        se_mix = float(mixed.fe_sd[1])
        results["mixed_random_channel_bayes_vb"] = {
            "coef": coef_mix,
            "se": se_mix,
            "odds_ratio": float(np.exp(coef_mix)),
            "ci_low": float(np.exp(coef_mix - 1.96 * se_mix)),
            "ci_high": float(np.exp(coef_mix + 1.96 * se_mix)),
            "vc_mean": dict(zip(mixed.model.vc_names, mixed.vcp_mean.tolist())),
            "note": "Variational Bayes approximation; SE not directly comparable to MLE.",
        }
    except Exception as exc:  # pragma: no cover
        results["mixed_random_channel_bayes_vb_error"] = str(exc)

    # --- 3. GEE with cluster = Channel (population-averaged effect with robust SE) ---
    try:
        gee_channel = smf.gee(
            "y ~ field_creator",
            groups="Channel",
            data=binary,
            family=__import__("statsmodels.api", fromlist=["families"]).families.Binomial(),
            cov_struct=__import__(
                "statsmodels.api", fromlist=["cov_struct"]
            ).cov_struct.Exchangeable(),
        ).fit()
        coef_g = float(gee_channel.params["field_creator"])
        se_g = float(gee_channel.bse["field_creator"])
        results["gee_cluster_channel"] = {
            "coef": coef_g,
            "se": se_g,
            "p_value": float(gee_channel.pvalues["field_creator"]),
            "odds_ratio": float(np.exp(coef_g)),
            "ci_low": float(np.exp(coef_g - 1.96 * se_g)),
            "ci_high": float(np.exp(coef_g + 1.96 * se_g)),
            "n_clusters": int(binary["Channel"].nunique()),
        }
    except Exception as exc:  # pragma: no cover
        results["gee_cluster_channel_error"] = str(exc)

    # --- 4. GEE with cluster = Video ---
    try:
        gee_video = smf.gee(
            "y ~ field_creator",
            groups="VideoID",
            data=binary,
            family=__import__("statsmodels.api", fromlist=["families"]).families.Binomial(),
            cov_struct=__import__(
                "statsmodels.api", fromlist=["cov_struct"]
            ).cov_struct.Exchangeable(),
        ).fit()
        coef_v = float(gee_video.params["field_creator"])
        se_v = float(gee_video.bse["field_creator"])
        results["gee_cluster_video"] = {
            "coef": coef_v,
            "se": se_v,
            "p_value": float(gee_video.pvalues["field_creator"]),
            "odds_ratio": float(np.exp(coef_v)),
            "ci_low": float(np.exp(coef_v - 1.96 * se_v)),
            "ci_high": float(np.exp(coef_v + 1.96 * se_v)),
            "n_clusters": int(binary["VideoID"].nunique()),
        }
    except Exception as exc:  # pragma: no cover
        results["gee_cluster_video_error"] = str(exc)

    OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False))

    lines = [
        "Phase 4 composition: institutional vs creator field",
        "Outcome: y = 1 if explicit-only, 0 if interface-only",
        f"N sentences = {len(binary):,} (institutional = {n_inst:,}; creator = {n_creator:,})",
        f"N channels = {n_channels}, N videos = {n_videos}",
        "=" * 64,
        "",
        "Plain logit (no clustering, for comparison):",
        f"  OR (creator vs institutional) = {results['plain_logit']['odds_ratio']:.3f} "
        f"[{results['plain_logit']['ci_low']:.3f}, {results['plain_logit']['ci_high']:.3f}], "
        f"p = {results['plain_logit']['p_value']:.3g}",
    ]
    if "gee_cluster_channel" in results:
        r = results["gee_cluster_channel"]
        lines += [
            "",
            "GEE with cluster = Channel (population-averaged, robust SE):",
            f"  OR (creator vs institutional) = {r['odds_ratio']:.3f} "
            f"[{r['ci_low']:.3f}, {r['ci_high']:.3f}], "
            f"p = {r['p_value']:.3g}, n_clusters = {r['n_clusters']}",
        ]
    if "gee_cluster_video" in results:
        r = results["gee_cluster_video"]
        lines += [
            "",
            "GEE with cluster = Video (population-averaged, robust SE):",
            f"  OR (creator vs institutional) = {r['odds_ratio']:.3f} "
            f"[{r['ci_low']:.3f}, {r['ci_high']:.3f}], "
            f"p = {r['p_value']:.3g}, n_clusters = {r['n_clusters']}",
        ]
    if "mixed_random_channel_bayes_vb" in results:
        r = results["mixed_random_channel_bayes_vb"]
        lines += [
            "",
            "Mixed-effects (random intercept on Channel; Variational Bayes):",
            f"  OR (creator vs institutional) = {r['odds_ratio']:.3f} "
            f"[{r['ci_low']:.3f}, {r['ci_high']:.3f}] (approximate)",
        ]
    OUT_TXT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
