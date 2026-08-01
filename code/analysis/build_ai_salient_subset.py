#!/usr/bin/env python3
"""
Build a conservative keyword-anchored AI-salient subset from the sentence corpus.

Outputs:
- strict:
  - data/ai_salient_subset_main.csv
  - data/ai_salient_subset_creator_field.csv
  - data/ai_salient_summary_by_phase_channel.csv
  - data/ai_salient_summary_overall.md
- expanded:
  - data/ai_salient_subset_main_expanded.csv
  - data/ai_salient_subset_creator_field_expanded.csv
  - data/ai_salient_summary_by_phase_channel_expanded.csv
  - data/ai_salient_summary_overall_expanded.md

The script is designed for the paper pivot away from sentence-wide family
assignment toward an AI-salient subset anchored in explicit lexical markers.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

MAIN_FILE = DATA / "taxonomy_final_clustered_filtered.csv"
CREATOR_FIELD_FILE = DATA / "creator_field_clustered.csv"

D_LONG = DATA / "dataset_lists" / "D_Long.csv"
D_CASE = DATA / "dataset_lists" / "D_Case.csv"
D_CREATOR_FIELD = DATA / "dataset_lists" / "D_CreatorField.csv"

OUT_MAIN = DATA / "ai_salient_subset_main.csv"
OUT_FIELD = DATA / "ai_salient_subset_creator_field.csv"
OUT_SUMMARY_CSV = DATA / "ai_salient_summary_by_phase_channel.csv"
OUT_SUMMARY_MD = DATA / "ai_salient_summary_overall.md"

OUT_MAIN_EXPANDED = DATA / "ai_salient_subset_main_expanded.csv"
OUT_FIELD_EXPANDED = DATA / "ai_salient_subset_creator_field_expanded.csv"
OUT_SUMMARY_CSV_EXPANDED = DATA / "ai_salient_summary_by_phase_channel_expanded.csv"
OUT_SUMMARY_MD_EXPANDED = DATA / "ai_salient_summary_overall_expanded.md"


CORE_AI_PATTERNS = [
    r"\bAI\b",
    r"인공지능",
    r"카타고",
    r"KataGo",
    r"절예",
    # NOTE: "엔진" intentionally excluded. In Korean Go commentary STT data
    # this token almost always refers to automotive metaphors ("슈퍼 엔진",
    # "4억짜리 엔진") or appears in STT noise; it does NOT reliably signal
    # an AI engine. Manual inspection of all 17 occurrences confirmed only
    # 2-3 metaphorical AI references; the rest were false positives.
]

INTERFACE_PATTERNS = [
    r"그래프",
    # "블루\s*스" covers all observed STT variants of "블루스팟":
    # 블루스, 블루스팟, 블루스파, 블루스판, 블루스팝, 블루 스, 블루 스파,
    # 블루 스파시, 블루스 파, 블루스 바, 블루스타드, etc.
    # False positives in non-AI context (e.g. 블루오션, 텀블루, 블루레이)
    # do not match because they lack the "스" after 블루.
    r"블루\s*스",
    r"파란색",
]

PROBABILITY_METRIC_PATTERNS = [
    r"승률",
]

RECORD_CONTEXT_PATTERNS = [
    r"연간",
    r"통산",
    r"상대전적",
    r"역대\s*최고",
    r"기록",
    r"성적",
    r"대국\s*수",
    r"다승",
    r"승수",
    r"패수",
    r"기사\s*승률",
    r"프로기사",
    r"리그",
    r"준결승",
    r"결승",
    r"우승",
    r"순위",
    r"농심배",
    r"갑조리그",
]

ADVERTISEMENT_CONTEXT_PATTERNS = [
    r"할인",
    r"주문",
    r"클렌징",
    r"한\s*달",
    r"선물",
]

POINT_GAP_PATTERNS = [
    r"집차",
]

FRICTION_PATTERNS = [
    r"이상하",
    r"말이 안",
    r"이해가 안",
    r"이해 안",
    r"모르겠",
    r"어렵",
    r"못 둔",
    r"못 두",
    r"사람은 못",
    r"인간은 못",
    r"납득이 안",
    r"왜 이런",
]

# NOTE: friction_candidate and translation_candidate are EXPLORATORY ONLY.
# The columns has_friction_candidate / has_translation_candidate are written
# to the subset CSVs but are NOT used in any salience definition
# (is_ai_salient_strict / is_ai_salient_expanded) or in any reported number
# in the paper. They exist so qualitative inspection scripts can surface
# recurrent micro-patterns (e.g., for the mediation-form typology section)
# without re-running the regex pipeline. Do not promote these to backbone
# rules without a precision audit.
FRICTION_CANDIDATE_PATTERNS = [
    r"사람은",
    r"판단이 어렵",
    r"냉정하게",
    r"실수라고 합니다",
    r"안 좋다고 합니다",
]

TRANSLATION_CANDIDATE_PATTERNS = [
    r"무슨 얘기냐면",
]

GAME_MOVE_PATTERNS = [
    r"흑",
    r"백",
    r"여기",
    r"이곳",
    r"이 자리",
    r"이 수",
    r"정수",
    r"악수",
    r"집",
    r"반집",
    r"수순",
    r"형세",
    r"두면",
    r"두는",
    r"둘",
    r"둬",
    r"둡",
    r"놓",
    r"붙",
    r"젖히",
    r"끊",
    r"막",
    r"밀",
    r"치",
    r"뛰",
    r"받",
    r"나가",
    r"지키",
    r"늘",
    r"이어",
    r"끊으",
    r"잡",
]

INDIRECT_GAME_ACTION_PATTERNS = [
    r"정수",
    r"악수",
    r"최선",
    r"추천",
    r"반집",
    r"승부",
    r"집차",
    r"젖히",
    r"끊으",
    r"막으",
    r"밀어",
    r"붙여",
    r"나가",
    r"찌르",
    r"단수",
    r"이어",
    r"받아",
    r"치받",
    r"뛰",
    r"눌",
    r"죽이",
    r"살아",
    r"연결",
    r"버리",
]

INDIRECT_CITATION_PATTERNS = [
    r"한다고 합니다",
    r"라고 합니다",
    r"라고 하네요",
    r"라고 하거든요",
    r"얘기하네요",
    r"이야기하고 있습니다",
]

COMPILED = {
    "core_ai": re.compile("|".join(CORE_AI_PATTERNS), flags=re.IGNORECASE),
    "interface": re.compile("|".join(INTERFACE_PATTERNS), flags=re.IGNORECASE),
    "probability_metric": re.compile("|".join(PROBABILITY_METRIC_PATTERNS), flags=re.IGNORECASE),
    "record_context": re.compile("|".join(RECORD_CONTEXT_PATTERNS), flags=re.IGNORECASE),
    "advertisement_context": re.compile("|".join(ADVERTISEMENT_CONTEXT_PATTERNS), flags=re.IGNORECASE),
    "point_gap": re.compile("|".join(POINT_GAP_PATTERNS), flags=re.IGNORECASE),
    "friction": re.compile("|".join(FRICTION_PATTERNS), flags=re.IGNORECASE),
    "friction_candidate": re.compile("|".join(FRICTION_CANDIDATE_PATTERNS), flags=re.IGNORECASE),
    "translation_candidate": re.compile("|".join(TRANSLATION_CANDIDATE_PATTERNS), flags=re.IGNORECASE),
    "game_move": re.compile("|".join(GAME_MOVE_PATTERNS), flags=re.IGNORECASE),
    "indirect_game_action": re.compile("|".join(INDIRECT_GAME_ACTION_PATTERNS), flags=re.IGNORECASE),
    "indirect_citation": re.compile("|".join(INDIRECT_CITATION_PATTERNS), flags=re.IGNORECASE),
}


def load_metadata() -> pd.DataFrame:
    d_long = pd.read_csv(D_LONG).rename(
        columns={"video_id": "VideoID", "channel": "Channel", "phase": "Phase", "title": "Title"}
    )[["VideoID", "Channel", "Phase", "Title"]]
    d_case = pd.read_csv(D_CASE).rename(
        columns={"video_id": "VideoID", "channel": "Channel", "phase": "Phase", "title": "Title"}
    )[["VideoID", "Channel", "Phase", "Title"]]
    d_field = pd.read_csv(D_CREATOR_FIELD).rename(
        columns={"video_id": "VideoID", "channel_label": "Channel", "title": "Title"}
    )[["VideoID", "Channel", "Title"]]
    d_field["Phase"] = "Phase 4"

    meta = (
        pd.concat(
            [
                d_case.assign(MetaSource="D_Case"),
                d_field.assign(MetaSource="D_CreatorField"),
                d_long.assign(MetaSource="D_Long"),
            ],
            ignore_index=True,
        )
        .drop_duplicates(subset=["VideoID"], keep="first")
        .reset_index(drop=True)
    )
    return meta


def add_keyword_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["Text"] = out["Text"].fillna("").astype(str)
    counts: Counter[str] = Counter()
    row_order: list[int] = []
    for video_id in out["VideoID"].astype(str).tolist():
        row_order.append(counts[video_id])
        counts[video_id] += 1
    out["RowOrder"] = row_order

    for key, pattern in COMPILED.items():
        out[f"has_{key}"] = out["Text"].str.contains(pattern, regex=True)

    out["has_decimal_point_gap"] = out["Text"].str.contains(r"\d+\.\d+\s*집", regex=True)
    out["has_percent_number"] = out["Text"].str.contains(
        r"\b(?!100(?:\s*(?:%|퍼센트)))(?:\d+(?:\.\d+)?)\s*(?:%|퍼센트)",
        regex=True,
    )
    out["has_metric"] = out["has_probability_metric"] | out["has_point_gap"]

    out["has_local_ai_anchor"] = out["has_core_ai"] | out["has_interface"]
    out["context_ai_anchor"] = False
    out["context_game_window"] = False
    out["context_record_window"] = False
    for video_id, idxs in out.groupby("VideoID").groups.items():
        ordered = out.loc[list(idxs)].sort_values("RowOrder")
        local = ordered["has_local_ai_anchor"]
        context = local | local.shift(1, fill_value=False) | local.shift(-1, fill_value=False)
        out.loc[ordered.index, "context_ai_anchor"] = context.values
        local_game = (
            ordered["has_game_move"]
            | ordered["has_metric"]
            | ordered["has_interface"]
            | ordered["has_core_ai"]
            | ordered["has_decimal_point_gap"]
            | ordered["has_percent_number"]
        )
        context_game = local_game | local_game.shift(1, fill_value=False) | local_game.shift(-1, fill_value=False)
        out.loc[ordered.index, "context_game_window"] = context_game.values
        local_record = ordered["has_record_context"] | ordered["has_advertisement_context"]
        context_record = local_record | local_record.shift(1, fill_value=False) | local_record.shift(-1, fill_value=False)
        out.loc[ordered.index, "context_record_window"] = context_record.values

    out["has_probability_metric_strict"] = out["has_probability_metric"] & ~out["context_record_window"]
    out["has_percent_number_strict"] = out["has_percent_number"] & ~out["context_record_window"]

    out["has_explicit_ai_naming"] = out["has_core_ai"]
    out["has_interface_metric_marker"] = (
        out["has_interface"]
        | out["has_probability_metric_strict"]
        | out["has_percent_number_strict"]
        | out["has_decimal_point_gap"]
        | (out["has_point_gap"] & out["context_ai_anchor"])
    )
    out["has_frictional_uptake"] = (
        out["has_friction"] & (out["has_core_ai"] | out["has_interface"] | out["has_metric"])
    )
    out["has_indirect_ai_citation"] = (
        out["has_indirect_citation"]
        & (
            out["has_metric"]
            | out["has_interface"]
            | out["has_core_ai"]
            | out["has_decimal_point_gap"]
            | out["has_percent_number_strict"]
            | (out["has_indirect_game_action"] & out["context_game_window"])
        )
    )

    out["is_ai_salient_strict"] = out["has_explicit_ai_naming"] | out["has_interface_metric_marker"]
    out["is_ai_salient_expanded"] = out["is_ai_salient_strict"] | out["has_indirect_ai_citation"]
    out["is_ai_salient"] = out["is_ai_salient_strict"]
    return out


def load_corpus(path: Path, meta: pd.DataFrame, source_name: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.merge(meta, on="VideoID", how="left")
    df["SourceCorpus"] = source_name
    df = add_keyword_features(df)
    return df


def summarize(df: pd.DataFrame, subset_col: str) -> pd.DataFrame:
    df = df.dropna(subset=["Phase", "Channel"]).copy()
    sent_counts = (
        df.groupby(["Phase", "Channel"], dropna=False)
        .agg(
            total_sentences=("Text", "size"),
            ai_salient_sentences=(subset_col, "sum"),
            explicit_ai_naming=("has_explicit_ai_naming", "sum"),
            interface_metric=("has_interface_metric_marker", "sum"),
            frictional_uptake=("has_frictional_uptake", "sum"),
            indirect_ai_citation=("has_indirect_ai_citation", "sum"),
        )
        .reset_index()
    )
    sent_counts["ai_salient_share"] = sent_counts["ai_salient_sentences"] / sent_counts["total_sentences"]
    sent_counts["explicit_ai_naming_share_in_subset"] = sent_counts["explicit_ai_naming"] / sent_counts["ai_salient_sentences"].clip(lower=1)
    sent_counts["interface_metric_share_in_subset"] = sent_counts["interface_metric"] / sent_counts["ai_salient_sentences"].clip(lower=1)
    sent_counts["frictional_uptake_share_in_subset"] = sent_counts["frictional_uptake"] / sent_counts["ai_salient_sentences"].clip(lower=1)
    sent_counts["indirect_ai_citation_share_in_subset"] = sent_counts["indirect_ai_citation"] / sent_counts["ai_salient_sentences"].clip(lower=1)
    return sent_counts


def write_markdown_summary(
    summary: pd.DataFrame,
    main_subset: pd.DataFrame,
    field_subset: pd.DataFrame,
    unknown_main: int,
    unknown_field: int,
    out_md: Path,
    out_main: Path,
    out_field: Path,
    out_summary_csv: Path,
    label: str,
) -> None:
    total_main = len(main_subset)
    total_field = len(field_subset)
    lines = ["# AI-Salient Subset Summary", ""]
    lines.append(f"This summary reports the {label} keyword-anchored AI-salient subset used for the paper redesign.")
    lines.append("")
    lines.append(f"- main-core AI-salient sentences: {total_main:,}")
    lines.append(f"- creator-field AI-salient sentences: {total_field:,}")
    lines.append(f"- combined AI-salient sentences: {total_main + total_field:,}")
    lines.append(f"- AI-salient rows with missing phase/channel metadata (excluded from summary table): {unknown_main + unknown_field:,}")
    lines.append("")
    lines.append("## Overall Counts by Phase / Channel")
    lines.append("")
    lines.append("| Phase | Channel | Total Sentences | AI-Salient | AI-Salient Share | Explicit AI Naming | Interface / Metric | Frictional Uptake | Indirect AI Citation |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for row in summary.sort_values(["Phase", "Channel"]).itertuples(index=False):
        lines.append(
            f"| {row.Phase} | {row.Channel} | {row.total_sentences:,} | {row.ai_salient_sentences:,} | "
            f"{row.ai_salient_share:.3f} | {row.explicit_ai_naming:,} | {row.interface_metric:,} | "
            f"{row.frictional_uptake:,} | {row.indirect_ai_citation:,} |"
        )
    lines.append("")
    lines.append("Generated files:")
    lines.append(f"- `{out_main.relative_to(ROOT)}`")
    lines.append(f"- `{out_field.relative_to(ROOT)}`")
    lines.append(f"- `{out_summary_csv.relative_to(ROOT)}`")
    lines.append("")
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    meta = load_metadata()
    main_df = load_corpus(MAIN_FILE, meta, "main_core")
    field_df = load_corpus(CREATOR_FIELD_FILE, meta, "creator_field")

    keep_cols = [
        "VideoID",
        "Channel",
        "Phase",
        "Title",
        "Text",
        "Cluster_ID",
        "Taxonomy_Detailed",
        "Taxonomy_Macro",
        "SourceCorpus",
        "has_explicit_ai_naming",
        "has_interface_metric_marker",
        "has_frictional_uptake",
        "has_indirect_ai_citation",
        "has_core_ai",
        "has_interface",
        "has_probability_metric",
        "has_point_gap",
        "has_metric",
        "has_game_move",
        "has_indirect_game_action",
        "context_ai_anchor",
        "context_game_window",
        "has_friction",
        "has_friction_candidate",
        "has_translation_candidate",
        "has_decimal_point_gap",
        "has_percent_number",
        "is_ai_salient_strict",
        "is_ai_salient_expanded",
    ]
    variants = [
        (
            "strict",
            "is_ai_salient_strict",
            OUT_MAIN,
            OUT_FIELD,
            OUT_SUMMARY_CSV,
            OUT_SUMMARY_MD,
        ),
        (
            "expanded",
            "is_ai_salient_expanded",
            OUT_MAIN_EXPANDED,
            OUT_FIELD_EXPANDED,
            OUT_SUMMARY_CSV_EXPANDED,
            OUT_SUMMARY_MD_EXPANDED,
        ),
    ]

    for label, subset_col, out_main, out_field, out_csv, out_md in variants:
        main_subset = main_df[main_df[subset_col]].copy()
        field_subset = field_df[field_df[subset_col]].copy()
        unknown_main = int(main_subset[["Phase", "Channel"]].isna().any(axis=1).sum())
        unknown_field = int(field_subset[["Phase", "Channel"]].isna().any(axis=1).sum())

        main_subset[keep_cols].to_csv(out_main, index=False)
        field_subset[keep_cols].to_csv(out_field, index=False)

        combined_summary = summarize(pd.concat([main_df, field_df], ignore_index=True), subset_col)
        combined_summary.to_csv(out_csv, index=False)
        write_markdown_summary(
            combined_summary,
            main_subset,
            field_subset,
            unknown_main,
            unknown_field,
            out_md,
            out_main,
            out_field,
            out_csv,
            label,
        )


if __name__ == "__main__":
    main()
