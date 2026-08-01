#!/usr/bin/env python3
"""
Summarize alternative denominator checks for the keyword-anchored AI-salient subset.

Outputs:
- data/ai_salient_unit_robustness_summary.csv
- data/ai_salient_unit_robustness_tests.csv
- data/ai_salient_unit_robustness_report.md
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

FULL_MAIN = DATA / "taxonomy_final_clustered_filtered.csv"
FULL_FIELD = DATA / "creator_field_clustered.csv"
SUBSET_MAIN = DATA / "ai_salient_subset_main.csv"
SUBSET_FIELD = DATA / "ai_salient_subset_creator_field.csv"

D_LONG = DATA / "dataset_lists" / "D_Long.csv"
D_LONG_META = DATA / "dataset_lists" / "D_Long_metadata.json"
D_CASE = DATA / "dataset_lists" / "D_Case.csv"
D_CREATOR_FIELD = DATA / "dataset_lists" / "D_CreatorField.csv"
LHW_MATCHED = DATA / "lhw_matched_dataset.csv"
META_DIR = DATA / "metadata"

OUT_SUMMARY = DATA / "ai_salient_unit_robustness_summary.csv"
OUT_TESTS = DATA / "ai_salient_unit_robustness_tests.csv"
OUT_REPORT = DATA / "ai_salient_unit_robustness_report.md"


def count_whitespace_words(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.split().str.len()


def load_main_metadata() -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for path in sorted(META_DIR.glob("*.csv")):
        df = pd.read_csv(path)
        if {"Video ID", "Duration"}.issubset(df.columns):
            sub = df[["Video ID", "Duration", "Title"]].copy()
            sub.columns = ["video_id", "duration", "title_meta"]
            sub["source_file"] = path.name
            frames.append(sub)

    if not frames:
        raise RuntimeError("No metadata CSVs with duration found.")

    meta = pd.concat(frames, ignore_index=True)
    meta["video_id"] = meta["video_id"].astype(str)
    meta["duration"] = pd.to_numeric(meta["duration"], errors="coerce")
    meta = meta.dropna(subset=["video_id", "duration"]).drop_duplicates("video_id", keep="first")
    return meta


def load_dlong_meta() -> pd.DataFrame:
    d_long = pd.read_csv(D_LONG)
    with D_LONG_META.open() as fh:
        listed = pd.DataFrame(json.load(fh))
    listed["video_id"] = listed["video_id"].astype(str)
    return d_long.merge(listed[["video_id", "source"]], on="video_id", how="left")


def build_video_metrics(
    full_df: pd.DataFrame,
    subset_df: pd.DataFrame,
    meta_df: pd.DataFrame,
) -> pd.DataFrame:
    full_counts = (
        full_df.groupby("VideoID")
        .agg(
            total_sentences=("Text", "size"),
            total_words=("Text", lambda s: count_whitespace_words(s).sum()),
        )
        .reset_index()
    )
    subset_counts = (
        subset_df.groupby("VideoID")
        .agg(ai_sentences=("Text", "size"))
        .reset_index()
    )
    out = (
        meta_df.copy()
        .merge(full_counts, left_on="video_id", right_on="VideoID", how="left")
        .merge(subset_counts, on="VideoID", how="left")
    )
    out["ai_sentences"] = out["ai_sentences"].fillna(0)
    out["ai_share"] = out["ai_sentences"] / out["total_sentences"]
    out["ai_per_1k_words"] = out["ai_sentences"] / out["total_words"] * 1000
    out["ai_per_minute"] = out["ai_sentences"] / (out["duration"] / 60.0)
    return out


def aggregate_row(label: str, df: pd.DataFrame) -> dict[str, float | str | int]:
    return {
        "setting": label,
        "videos": int(len(df)),
        "ai_sentences": int(df["ai_sentences"].sum()),
        "total_sentences": int(df["total_sentences"].sum()),
        "total_words": int(df["total_words"].sum()),
        "total_minutes": float(df["duration"].sum() / 60.0),
        "ai_share_pct": float(df["ai_sentences"].sum() / df["total_sentences"].sum() * 100.0),
        "ai_per_1k_words": float(df["ai_sentences"].sum() / df["total_words"].sum() * 1000.0),
        "ai_per_minute": float(df["ai_sentences"].sum() / (df["duration"].sum() / 60.0)),
        "video_mean_ai_share_pct": float(df["ai_share"].mean() * 100.0),
        "video_mean_ai_per_1k_words": float(df["ai_per_1k_words"].mean()),
        "video_mean_ai_per_minute": float(df["ai_per_minute"].mean()),
    }


def clean_metric(df: pd.DataFrame, metric: str) -> pd.Series:
    return df[metric].replace([np.inf, -np.inf], np.nan).dropna()


def ttest_row(label: str, left: pd.Series, right: pd.Series) -> dict[str, float | str | int]:
    test = stats.ttest_ind(left, right, equal_var=False)
    return {
        "comparison": label,
        "test_type": "welch_t",
        "left_n": int(len(left)),
        "right_n": int(len(right)),
        "left_mean": float(left.mean()),
        "right_mean": float(right.mean()),
        "t_stat": float(test.statistic),
        "p_value": float(test.pvalue),
    }


def paired_ttest_row(label: str, left: pd.Series, right: pd.Series) -> dict[str, float | str | int]:
    test = stats.ttest_rel(left, right)
    return {
        "comparison": label,
        "test_type": "paired_t",
        "left_n": int(len(left)),
        "right_n": int(len(right)),
        "left_mean": float(left.mean()),
        "right_mean": float(right.mean()),
        "t_stat": float(test.statistic),
        "p_value": float(test.pvalue),
    }


def main() -> None:
    full_main = pd.read_csv(FULL_MAIN)
    full_field = pd.read_csv(FULL_FIELD)
    subset_main = pd.read_csv(SUBSET_MAIN)
    subset_field = pd.read_csv(SUBSET_FIELD)
    d_long = load_dlong_meta()
    d_case = pd.read_csv(D_CASE)
    d_creator_field = pd.read_csv(D_CREATOR_FIELD)
    matched = pd.read_csv(LHW_MATCHED)
    main_meta = load_main_metadata()

    long_meta = (
        d_long.merge(main_meta[["video_id", "duration"]], on="video_id", how="left")
        .rename(columns={"channel": "Channel", "phase": "Phase"})
    )
    if long_meta["duration"].isna().any():
        missing = long_meta[long_meta["duration"].isna()]["video_id"].tolist()
        raise RuntimeError(f"Missing durations for D_Long videos: {missing[:5]}")

    long_video = build_video_metrics(
        full_main[full_main["VideoID"].isin(long_meta["video_id"])],
        subset_main[subset_main["VideoID"].isin(long_meta["video_id"])],
        long_meta,
    )

    field_meta = d_creator_field.rename(
        columns={"video_id": "video_id", "channel_label": "Channel"}
    )[["video_id", "Channel", "duration"]].copy()
    field_video = build_video_metrics(full_field, subset_field, field_meta)

    case_meta = (
        d_case.merge(main_meta[["video_id", "duration"]], on="video_id", how="left")
        .rename(columns={"channel": "Channel"})
    )
    if case_meta["duration"].isna().any():
        missing = case_meta[case_meta["duration"].isna()]["video_id"].tolist()
        raise RuntimeError(f"Missing durations for D_Case videos: {missing[:5]}")

    case_video = build_video_metrics(
        full_main[full_main["VideoID"].isin(case_meta["video_id"])],
        subset_main[subset_main["VideoID"].isin(case_meta["video_id"])],
        case_meta,
    )

    summary_rows: list[dict[str, float | str | int]] = []
    for phase in ["Phase 2", "Phase 3", "Phase 4"]:
        summary_rows.append(
            aggregate_row(
                f"BadukTV {phase}",
                long_video[(long_video["Channel"] == "BadukTV") & (long_video["Phase"] == phase)],
            )
        )

    phase4_inst = long_video[
        (long_video["Phase"] == "Phase 4") & (long_video["Channel"].isin(["BadukTV", "KBaduk"]))
    ].copy()
    summary_rows.append(aggregate_row("Phase 4 institutional", phase4_inst))
    summary_rows.append(aggregate_row("Phase 4 creator field", field_video))
    summary_rows.append(aggregate_row("BadukTV (Lee Hyunwook TV-side)", case_video[case_video["Channel"] == "BadukTV"]))
    summary_rows.append(
        aggregate_row(
            "LeeHyunWookTV (personal-side)",
            case_video[case_video["Channel"] == "LeeHyunWookTV"],
        )
    )
    summary = pd.DataFrame(summary_rows)
    summary.to_csv(OUT_SUMMARY, index=False)

    tests: list[dict[str, float | str | int]] = []
    for metric in ["ai_share", "ai_per_1k_words", "ai_per_minute"]:
        tests.append(
            ttest_row(
                f"Phase 4 creator field vs institutional ({metric})",
                clean_metric(field_video, metric),
                clean_metric(phase4_inst, metric),
            )
        )

    paired = (
        matched.merge(case_video.add_prefix("tv_"), left_on="tv_video_id", right_on="tv_VideoID", how="left")
        .merge(case_video.add_prefix("lhw_"), left_on="lhw_video_id", right_on="lhw_VideoID", how="left")
    )
    for metric in ["ai_share", "ai_per_1k_words", "ai_per_minute"]:
        valid = paired[
            paired[f"tv_{metric}"].notna() & paired[f"lhw_{metric}"].notna()
        ].copy()
        tests.append(
            paired_ttest_row(
                f"Within-speaker personal vs TV ({metric})",
                valid[f"lhw_{metric}"],
                valid[f"tv_{metric}"],
            )
        )

    tests_df = pd.DataFrame(tests)
    tests_df.to_csv(OUT_TESTS, index=False)

    report_lines = [
        "# AI-Salient Unit Robustness Report",
        "",
        "Alternative denominators use the same AI-salient sentence counts while replacing the denominator with total whitespace-delimited transcript words or video duration.",
        "",
        "## Aggregated Key Settings",
        "",
        "| Setting | Videos | AI-salient share (%) | AI-salient per 1,000 words | AI-salient per minute |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in summary.itertuples(index=False):
        report_lines.append(
            f"| {row.setting} | {row.videos} | {row.ai_share_pct:.3f} | "
            f"{row.ai_per_1k_words:.3f} | {row.ai_per_minute:.3f} |"
        )

    report_lines.extend(
        [
            "",
            "## Tests",
            "",
            "| Comparison | Test | Left n | Right n | Left mean | Right mean | t | p |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in tests_df.itertuples(index=False):
        report_lines.append(
            f"| {row.comparison} | {row.test_type} | {row.left_n} | {row.right_n} | "
            f"{row.left_mean:.4f} | {row.right_mean:.4f} | {row.t_stat:.3f} | {row.p_value:.4f} |"
        )

    OUT_REPORT.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"Saved {OUT_SUMMARY}")
    print(f"Saved {OUT_TESTS}")
    print(f"Saved {OUT_REPORT}")


if __name__ == "__main__":
    main()
