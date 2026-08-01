#!/usr/bin/env python3
"""
Sub-type analysis within the interface-only AI-salient stratum.

For each interface-only AI-salient sentence (no explicit AI naming,
interface/metric marker present), we tag four sub-types based on the
lexical cue present:

  - bluespot   : matches r"블루\\s*스" (covers STT variants of 블루스팟)
  - winrate    : matches r"승률|\\d+\\s*%|\\d+\\.\\d+\\s*%|\\d+\\s*퍼센트"
  - pointgap   : matches r"집차|\\d+\\.\\d+\\s*집"
  - graph      : matches r"그래프"

These are non-exclusive (a sentence can fire multiple sub-types).

Outputs:
  paper/analyses/subtype_distribution.txt
  paper/analyses/subtype_distribution.json
  paper/analyses/subtype_gee_results.txt
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SUBSET_MAIN = DATA / "ai_salient_subset_main.csv"
SUBSET_FIELD = DATA / "ai_salient_subset_creator_field.csv"
D_LONG = DATA / "dataset_lists" / "D_Long.csv"

OUT_DIR = Path(__file__).resolve().parent
OUT_TXT = OUT_DIR / "subtype_distribution.txt"
OUT_JSON = OUT_DIR / "subtype_distribution.json"
OUT_GEE = OUT_DIR / "subtype_gee_results.txt"

INSTITUTIONAL_CHANNELS = {"BadukTV", "KBaduk"}

SUBTYPE_PATTERNS = {
    "bluespot": re.compile(r"블루\s*스"),
    "winrate": re.compile(r"승률|\d+\s*%|\d+\.\d+\s*%|\d+\s*퍼센트"),
    "pointgap": re.compile(r"집차|\d+\.\d+\s*집"),
    "graph": re.compile(r"그래프"),
}


def load_phase4_interface_only() -> pd.DataFrame:
    sub_main = pd.read_csv(SUBSET_MAIN)
    sub_field = pd.read_csv(SUBSET_FIELD)
    d_long = pd.read_csv(D_LONG)

    # D_Long Phase 4 only
    main_p4 = sub_main[
        sub_main.VideoID.isin(d_long.video_id) & (sub_main.Phase == "Phase 4")
    ].copy()
    main_p4["source"] = "D_Long"
    field = sub_field.copy()
    field["source"] = "CreatorField"

    combined = pd.concat([main_p4, field], ignore_index=True, sort=False)

    combined["field"] = combined.Channel.apply(
        lambda c: "institutional" if c in INSTITUTIONAL_CHANNELS else "creator"
    )

    # Tag sub-types
    for name, pat in SUBTYPE_PATTERNS.items():
        combined[f"st_{name}"] = (
            combined.Text.fillna("").apply(lambda t: bool(pat.search(t))).astype(int)
        )

    # Interface-only stratum: interface marker present, explicit naming absent
    io = combined[
        (~combined.has_explicit_ai_naming.astype(bool))
        & combined.has_interface_metric_marker.astype(bool)
    ].copy()
    return io


def per_channel_dist(io: pd.DataFrame) -> pd.DataFrame:
    g = io.groupby(["Channel", "field"]).agg(
        N=("Text", "size"),
        bluespot=("st_bluespot", "mean"),
        winrate=("st_winrate", "mean"),
        pointgap=("st_pointgap", "mean"),
        graph=("st_graph", "mean"),
    )
    g[["bluespot", "winrate", "pointgap", "graph"]] = (
        g[["bluespot", "winrate", "pointgap", "graph"]] * 100
    ).round(1)
    return g.reset_index()


def per_field_dist(io: pd.DataFrame) -> pd.DataFrame:
    g = io.groupby("field").agg(
        N=("Text", "size"),
        bluespot=("st_bluespot", "mean"),
        winrate=("st_winrate", "mean"),
        pointgap=("st_pointgap", "mean"),
        graph=("st_graph", "mean"),
    )
    g[["bluespot", "winrate", "pointgap", "graph"]] = (
        g[["bluespot", "winrate", "pointgap", "graph"]] * 100
    ).round(1)
    return g.reset_index()


def gee_subtype(io: pd.DataFrame, cluster_col: str) -> dict:
    import statsmodels.formula.api as smf
    import statsmodels.api as sm

    results = {}
    io = io.copy()
    io["field_creator"] = (io.field == "creator").astype(int)

    for st in ["bluespot", "winrate", "pointgap", "graph"]:
        col = f"st_{st}"
        try:
            mod = smf.gee(
                f"{col} ~ field_creator",
                groups=cluster_col,
                data=io,
                family=sm.families.Binomial(),
                cov_struct=sm.cov_struct.Exchangeable(),
            ).fit()
            coef = float(mod.params["field_creator"])
            se = float(mod.bse["field_creator"])
            results[st] = {
                "coef": coef,
                "se": se,
                "p_value": float(mod.pvalues["field_creator"]),
                "odds_ratio": float(np.exp(coef)),
                "ci_low": float(np.exp(coef - 1.96 * se)),
                "ci_high": float(np.exp(coef + 1.96 * se)),
                "n_clusters": int(io[cluster_col].nunique()),
            }
        except Exception as exc:
            results[st] = {"error": str(exc)}
    return results


def main() -> None:
    io = load_phase4_interface_only()
    print(f"Phase 4 interface-only AI-salient sentences: {len(io):,}")

    by_ch = per_channel_dist(io)
    by_f = per_field_dist(io)

    print("\n=== Sub-type prevalence by channel (%) ===")
    print(by_ch.to_string(index=False))
    print("\n=== Sub-type prevalence by field (%) ===")
    print(by_f.to_string(index=False))

    # GEE
    gee_video = gee_subtype(io, "VideoID")
    gee_channel = gee_subtype(io, "Channel")

    txt = [
        f"Phase 4 interface-only AI-salient sentences: {len(io):,}",
        "",
        "=== Sub-type prevalence by channel (%) ===",
        by_ch.to_string(index=False),
        "",
        "=== Sub-type prevalence by field (%) ===",
        by_f.to_string(index=False),
        "",
        "=== GEE: sub-type presence ~ field (creator vs institutional) ===",
        "Outcome: binary sub-type presence within interface-only AI-salient.",
        f"N sentences = {len(io):,}, N videos = {io.VideoID.nunique()}, "
        f"N channels = {io.Channel.nunique()}",
        "",
    ]
    for cluster_label, results in [
        ("Video-clustered", gee_video),
        ("Channel-clustered", gee_channel),
    ]:
        txt.append(f"--- {cluster_label} ---")
        for st, r in results.items():
            if "error" in r:
                txt.append(f"  {st:10s}: ERROR {r['error']}")
            else:
                txt.append(
                    f"  {st:10s}: OR(creator vs inst) = {r['odds_ratio']:.2f} "
                    f"[{r['ci_low']:.2f}, {r['ci_high']:.2f}], "
                    f"p = {r['p_value']:.3g}, "
                    f"n_clusters = {r['n_clusters']}"
                )
        txt.append("")

    OUT_TXT.write_text("\n".join(txt))
    OUT_JSON.write_text(
        json.dumps(
            {
                "by_channel": by_ch.to_dict(orient="records"),
                "by_field": by_f.to_dict(orient="records"),
                "gee_video_clustered": gee_video,
                "gee_channel_clustered": gee_channel,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    OUT_GEE.write_text("\n".join(txt))
    print("\n" + "\n".join(txt[-30:]))
    print(f"\nWrote {OUT_TXT}")


if __name__ == "__main__":
    main()
