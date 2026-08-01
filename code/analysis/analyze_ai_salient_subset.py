#!/usr/bin/env python3
"""
Generate paper-ready summaries for the keyword-anchored AI-salient subset.

Outputs:
- strict:
  - data/ai_salient_backbone_summary.csv
  - data/ai_salient_phase4_field_tests.csv
  - data/ai_salient_case_tests.csv
  - data/ai_salient_analysis_report.md
- strict vs expanded sensitivity:
  - data/ai_salient_sensitivity_summary.csv
  - data/ai_salient_sensitivity_report.md
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

FULL_MAIN = DATA / "taxonomy_final_clustered_filtered.csv"
FULL_FIELD = DATA / "creator_field_clustered.csv"
SUBSET_MAIN = DATA / "ai_salient_subset_main.csv"
SUBSET_FIELD = DATA / "ai_salient_subset_creator_field.csv"
SUBSET_MAIN_EXPANDED = DATA / "ai_salient_subset_main_expanded.csv"
SUBSET_FIELD_EXPANDED = DATA / "ai_salient_subset_creator_field_expanded.csv"

D_LONG = DATA / "dataset_lists" / "D_Long.csv"
D_CASE = DATA / "dataset_lists" / "D_Case.csv"
D_CREATOR_FIELD = DATA / "dataset_lists" / "D_CreatorField.csv"
LHW_MATCHED = DATA / "lhw_matched_dataset.csv"

OUT_BACKBONE = DATA / "ai_salient_backbone_summary.csv"
OUT_FIELD_TESTS = DATA / "ai_salient_phase4_field_tests.csv"
OUT_CASE_TESTS = DATA / "ai_salient_case_tests.csv"
OUT_REPORT = DATA / "ai_salient_analysis_report.md"
OUT_SENSITIVITY_CSV = DATA / "ai_salient_sensitivity_summary.csv"
OUT_SENSITIVITY_REPORT = DATA / "ai_salient_sensitivity_report.md"

COMPOSITION_COLS = [
    "has_explicit_ai_naming",
    "has_interface_metric_marker",
    "has_frictional_uptake",
    "has_indirect_ai_citation",
]


def load_inputs() -> dict[str, pd.DataFrame]:
    return {
        "full_main": pd.read_csv(FULL_MAIN),
        "full_field": pd.read_csv(FULL_FIELD),
        "subset_main": pd.read_csv(SUBSET_MAIN),
        "subset_field": pd.read_csv(SUBSET_FIELD),
        "subset_main_expanded": pd.read_csv(SUBSET_MAIN_EXPANDED),
        "subset_field_expanded": pd.read_csv(SUBSET_FIELD_EXPANDED),
        "d_long": pd.read_csv(D_LONG),
        "d_case": pd.read_csv(D_CASE),
        "d_creator_field": pd.read_csv(D_CREATOR_FIELD),
        "lhw_matched": pd.read_csv(LHW_MATCHED),
    }


def video_share_table(full_df: pd.DataFrame, subset_df: pd.DataFrame) -> pd.DataFrame:
    out = (
        full_df.groupby("VideoID")
        .size()
        .rename("total_sentences")
        .reset_index()
        .merge(
            subset_df.groupby("VideoID").size().rename("ai_salient_sentences").reset_index(),
            on="VideoID",
            how="left",
        )
        .fillna({"ai_salient_sentences": 0})
    )
    out["ai_salient_share"] = out["ai_salient_sentences"] / out["total_sentences"]
    return out


def summarize_backbone(inputs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    full_main = inputs["full_main"]
    subset_main = inputs["subset_main"]
    d_long = inputs["d_long"]

    meta = d_long.rename(columns={"video_id": "VideoID", "channel": "Channel", "phase": "Phase"})[
        ["VideoID", "Channel", "Phase"]
    ]
    full_long = full_main[full_main["VideoID"].isin(meta["VideoID"])].merge(meta, on="VideoID", how="left")
    subset_long = subset_main[subset_main["VideoID"].isin(meta["VideoID"])].copy()
    if "Phase" not in subset_long.columns or "Channel" not in subset_long.columns:
        subset_long = subset_long.merge(meta, on="VideoID", how="left")

    summary = (
        full_long.groupby(["Phase", "Channel"])
        .size()
        .rename("total_sentences")
        .reset_index()
        .merge(
            subset_long.groupby(["Phase", "Channel"])
            .size()
            .rename("ai_salient_sentences")
            .reset_index(),
            on=["Phase", "Channel"],
            how="left",
        )
        .fillna({"ai_salient_sentences": 0})
    )
    summary["ai_salient_share"] = summary["ai_salient_sentences"] / summary["total_sentences"]

    comp = (
        subset_long.groupby(["Phase", "Channel"])[COMPOSITION_COLS]
        .mean()
        .reset_index()
    )
    summary = summary.merge(comp, on=["Phase", "Channel"], how="left").fillna(0)
    return summary


def summarize_phase4_field(inputs: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict[str, float]]:
    full_main = inputs["full_main"]
    subset_main = inputs["subset_main"]
    full_field = inputs["full_field"]
    subset_field = inputs["subset_field"]
    d_long = inputs["d_long"]

    inst_meta = d_long[(d_long["phase"] == "Phase 4") & (d_long["channel"].isin(["BadukTV", "KBaduk"]))].rename(
        columns={"video_id": "VideoID", "channel": "Channel"}
    )[["VideoID", "Channel"]]
    full_inst = full_main[full_main["VideoID"].isin(inst_meta["VideoID"])].merge(inst_meta, on="VideoID", how="left")
    subset_inst = subset_main[subset_main["VideoID"].isin(inst_meta["VideoID"])].copy()
    if "Channel" not in subset_inst.columns:
        subset_inst = subset_inst.merge(inst_meta, on="VideoID", how="left")

    inst_video = video_share_table(full_inst, subset_inst)
    field_video = video_share_table(full_field, subset_field)

    rows: list[dict[str, float | str]] = []
    share_test = stats.ttest_ind(field_video["ai_salient_share"], inst_video["ai_salient_share"], equal_var=False)
    rows.append(
        {
            "measure": "ai_salient_share",
            "creator_mean": field_video["ai_salient_share"].mean(),
            "institutional_mean": inst_video["ai_salient_share"].mean(),
            "t_stat": share_test.statistic,
            "p_value": share_test.pvalue,
        }
    )

    for col in COMPOSITION_COLS:
        inst = subset_inst.groupby("VideoID")[col].mean()
        creator = subset_field.groupby("VideoID")[col].mean()
        test = stats.ttest_ind(creator, inst, equal_var=False)
        rows.append(
            {
                "measure": col,
                "creator_mean": creator.mean(),
                "institutional_mean": inst.mean(),
                "t_stat": test.statistic,
                "p_value": test.pvalue,
            }
        )

    tests = pd.DataFrame(rows)
    aggregate = {
        "institutional_share": len(subset_inst) / len(full_inst),
        "creator_field_share": len(subset_field) / len(full_field),
        "institutional_explicit": subset_inst["has_explicit_ai_naming"].mean(),
        "creator_field_explicit": subset_field["has_explicit_ai_naming"].mean(),
        "institutional_interface": subset_inst["has_interface_metric_marker"].mean(),
        "creator_field_interface": subset_field["has_interface_metric_marker"].mean(),
        "institutional_friction": subset_inst["has_frictional_uptake"].mean(),
        "creator_field_friction": subset_field["has_frictional_uptake"].mean(),
        "institutional_indirect": subset_inst["has_indirect_ai_citation"].mean(),
        "creator_field_indirect": subset_field["has_indirect_ai_citation"].mean(),
    }
    return tests, aggregate


def summarize_case(inputs: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict[str, float]]:
    full_main = inputs["full_main"]
    subset_main = inputs["subset_main"]
    d_case = inputs["d_case"]
    matched = inputs["lhw_matched"]

    meta = d_case.rename(columns={"video_id": "VideoID", "channel": "Channel"})[["VideoID", "Channel"]]
    full_case = full_main[full_main["VideoID"].isin(meta["VideoID"])].merge(meta, on="VideoID", how="left")
    subset_case = subset_main[subset_main["VideoID"].isin(meta["VideoID"])].copy()
    if "Channel" not in subset_case.columns:
        subset_case = subset_case.merge(meta, on="VideoID", how="left")

    per_video = video_share_table(full_case, subset_case)
    for col in COMPOSITION_COLS:
        means = subset_case.groupby("VideoID")[col].mean().rename(col).reset_index()
        per_video = per_video.merge(means, on="VideoID", how="left")

    paired = matched.merge(per_video.add_prefix("tv_"), left_on="tv_video_id", right_on="tv_VideoID", how="left")
    paired = paired.merge(per_video.add_prefix("lhw_"), left_on="lhw_video_id", right_on="lhw_VideoID", how="left")

    rows: list[dict[str, float | str | int]] = []
    for metric in ["ai_salient_share", *COMPOSITION_COLS]:
        left = paired[f"tv_{metric}"]
        right = paired[f"lhw_{metric}"]
        valid = paired[left.notna() & right.notna()].copy()
        test = stats.ttest_rel(valid[f"lhw_{metric}"], valid[f"tv_{metric}"])
        rows.append(
            {
                "measure": metric,
                "n_pairs": len(valid),
                "personal_mean": valid[f"lhw_{metric}"].mean(),
                "tv_mean": valid[f"tv_{metric}"].mean(),
                "t_stat": test.statistic,
                "p_value": test.pvalue,
            }
        )

    tests = pd.DataFrame(rows)

    aggregate = {}
    for channel in ["BadukTV", "LeeHyunWookTV"]:
        full_ch = full_case[full_case["Channel"] == channel]
        subset_ch = subset_case[subset_case["Channel"] == channel]
        key = "tv" if channel == "BadukTV" else "personal"
        aggregate[f"{key}_share"] = len(subset_ch) / len(full_ch)
        aggregate[f"{key}_explicit"] = subset_ch["has_explicit_ai_naming"].mean()
        aggregate[f"{key}_interface"] = subset_ch["has_interface_metric_marker"].mean()
        aggregate[f"{key}_friction"] = subset_ch["has_frictional_uptake"].mean()
        aggregate[f"{key}_indirect"] = subset_ch["has_indirect_ai_citation"].mean()
    return tests, aggregate


def write_report(
    backbone: pd.DataFrame,
    field_tests: pd.DataFrame,
    field_agg: dict[str, float],
    case_tests: pd.DataFrame,
    case_agg: dict[str, float],
) -> None:
    lines: list[str] = ["# AI-Salient Analysis Report", ""]
    lines.append("## Longitudinal Backbone")
    lines.append("")
    lines.append("| Phase | Channel | Total Sentences | AI-Salient | AI-Salient Share | Explicit AI Naming | Interface / Metric | Frictional Uptake | Indirect Citation |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for row in backbone.sort_values(["Phase", "Channel"]).itertuples(index=False):
        lines.append(
            f"| {row.Phase} | {row.Channel} | {int(row.total_sentences):,} | {int(row.ai_salient_sentences):,} | "
            f"{row.ai_salient_share:.4f} | {row.has_explicit_ai_naming:.4f} | {row.has_interface_metric_marker:.4f} | "
            f"{row.has_frictional_uptake:.4f} | {row.has_indirect_ai_citation:.4f} |"
        )
    lines.append("")
    lines.append("## Phase 4 Institutional vs Creator Field")
    lines.append("")
    lines.append(
        f"- institutional AI-salient share: {field_agg['institutional_share']:.4f}"
    )
    lines.append(
        f"- creator-field AI-salient share: {field_agg['creator_field_share']:.4f}"
    )
    lines.append(
        f"- institutional explicit / interface / friction / indirect: "
        f"{field_agg['institutional_explicit']:.4f} / {field_agg['institutional_interface']:.4f} / "
        f"{field_agg['institutional_friction']:.4f} / {field_agg['institutional_indirect']:.4f}"
    )
    lines.append(
        f"- creator-field explicit / interface / friction / indirect: "
        f"{field_agg['creator_field_explicit']:.4f} / {field_agg['creator_field_interface']:.4f} / "
        f"{field_agg['creator_field_friction']:.4f} / {field_agg['creator_field_indirect']:.4f}"
    )
    lines.append("")
    lines.append(field_tests.to_markdown(index=False))
    lines.append("")
    lines.append("## Within-Speaker Case")
    lines.append("")
    lines.append(
        f"- TV aggregate share: {case_agg['tv_share']:.4f}; personal aggregate share: {case_agg['personal_share']:.4f}"
    )
    lines.append(
        f"- TV explicit / interface / friction / indirect: "
        f"{case_agg['tv_explicit']:.4f} / {case_agg['tv_interface']:.4f} / "
        f"{case_agg['tv_friction']:.4f} / {case_agg['tv_indirect']:.4f}"
    )
    lines.append(
        f"- personal explicit / interface / friction / indirect: "
        f"{case_agg['personal_explicit']:.4f} / {case_agg['personal_interface']:.4f} / "
        f"{case_agg['personal_friction']:.4f} / {case_agg['personal_indirect']:.4f}"
    )
    lines.append("")
    lines.append(case_tests.to_markdown(index=False))
    lines.append("")
    OUT_REPORT.write_text("\n".join(lines), encoding="utf-8")


def sensitivity_summary(inputs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    full_main = inputs["full_main"]
    full_field = inputs["full_field"]
    d_long = inputs["d_long"]
    d_case = inputs["d_case"]

    variants = [
        ("strict", inputs["subset_main"], inputs["subset_field"]),
        ("expanded", inputs["subset_main_expanded"], inputs["subset_field_expanded"]),
    ]
    rows: list[dict[str, float | str]] = []

    for label, subset_main, subset_field in variants:
        # BadukTV longitudinal anchors
        for phase in ["Phase 1", "Phase 2", "Phase 3", "Phase 4"]:
            vids = d_long[(d_long["channel"] == "BadukTV") & (d_long["phase"] == phase)]["video_id"]
            full = full_main[full_main["VideoID"].isin(vids)]
            sub = subset_main[subset_main["VideoID"].isin(vids)]
            rows.append(
                {
                    "variant": label,
                    "setting": f"BadukTV {phase}",
                    "measure": "ai_salient_share",
                    "value": len(sub) / len(full) if len(full) else 0.0,
                }
            )
        # phase 4 institutional vs creator field
        inst_vids = d_long[(d_long["phase"] == "Phase 4") & (d_long["channel"].isin(["BadukTV", "KBaduk"]))]["video_id"]
        full_inst = full_main[full_main["VideoID"].isin(inst_vids)]
        sub_inst = subset_main[subset_main["VideoID"].isin(inst_vids)]
        rows.extend(
            [
                {
                    "variant": label,
                    "setting": "Phase 4 institutional",
                    "measure": "ai_salient_share",
                    "value": len(sub_inst) / len(full_inst),
                },
                {
                    "variant": label,
                    "setting": "Phase 4 creator field",
                    "measure": "ai_salient_share",
                    "value": len(subset_field) / len(full_field),
                },
                {
                    "variant": label,
                    "setting": "Phase 4 institutional",
                    "measure": "explicit_ai_naming_in_subset",
                    "value": sub_inst["has_explicit_ai_naming"].mean(),
                },
                {
                    "variant": label,
                    "setting": "Phase 4 creator field",
                    "measure": "explicit_ai_naming_in_subset",
                    "value": subset_field["has_explicit_ai_naming"].mean(),
                },
                {
                    "variant": label,
                    "setting": "Phase 4 institutional",
                    "measure": "indirect_ai_citation_in_subset",
                    "value": sub_inst["has_indirect_ai_citation"].mean(),
                },
                {
                    "variant": label,
                    "setting": "Phase 4 creator field",
                    "measure": "indirect_ai_citation_in_subset",
                    "value": subset_field["has_indirect_ai_citation"].mean(),
                },
            ]
        )
        # case
        case_vids = d_case["video_id"]
        full_case = full_main[full_main["VideoID"].isin(case_vids)].copy()
        sub_case = subset_main[subset_main["VideoID"].isin(case_vids)].copy()
        chan = d_case.set_index("video_id")["channel"].to_dict()
        full_case["Channel"] = full_case["VideoID"].map(chan)
        sub_case["Channel"] = sub_case["VideoID"].map(chan)
        for channel, setting in [("BadukTV", "Case TV"), ("LeeHyunWookTV", "Case personal")]:
            full_ch = full_case[full_case["Channel"] == channel]
            sub_ch = sub_case[sub_case["Channel"] == channel]
            rows.extend(
                [
                    {
                        "variant": label,
                        "setting": setting,
                        "measure": "ai_salient_share",
                        "value": len(sub_ch) / len(full_ch),
                    },
                    {
                        "variant": label,
                        "setting": setting,
                        "measure": "indirect_ai_citation_in_subset",
                        "value": sub_ch["has_indirect_ai_citation"].mean(),
                    },
                ]
            )

    return pd.DataFrame(rows)


def write_sensitivity_report(summary: pd.DataFrame) -> None:
    pivot = summary.pivot(index=["setting", "measure"], columns="variant", values="value").reset_index()
    pivot["delta_expanded_minus_strict"] = pivot["expanded"] - pivot["strict"]
    pivot.to_csv(OUT_SENSITIVITY_CSV, index=False)

    lines = ["# AI-Salient Strict vs Expanded Sensitivity", ""]
    lines.append(
        "Expanded adds Korean reportive forms such as `~한다고 합니다` and `~라고 하네요` when they occur in game-progress context together with probability/interface language or narrower move-recommendation cues."
    )
    lines.append("")
    lines.append(pivot.to_markdown(index=False))
    lines.append("")
    OUT_SENSITIVITY_REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    inputs = load_inputs()
    backbone = summarize_backbone(inputs)
    field_tests, field_agg = summarize_phase4_field(inputs)
    case_tests, case_agg = summarize_case(inputs)
    sensitivity = sensitivity_summary(inputs)

    backbone.to_csv(OUT_BACKBONE, index=False)
    field_tests.to_csv(OUT_FIELD_TESTS, index=False)
    case_tests.to_csv(OUT_CASE_TESTS, index=False)
    write_report(backbone, field_tests, field_agg, case_tests, case_agg)
    write_sensitivity_report(sensitivity)


if __name__ == "__main__":
    main()
