#!/usr/bin/env python3
"""
Generate two revision figures for the main paper:

  Figure 1: BadukTV longitudinal AI-salient share under three denominators
            (per sentence %, per 1k words, per minute).

  Figure 2: Phase 4 channel-level composition of the AI-salient subset
            (explicit-only / interface-only / jointly anchored), grouped
            by field (institutional vs creator).

Both figures use only existing data products and are written as PDFs
into paper/images/.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
IMG_DIR = ROOT / "figures"

BACKBONE = DATA / "ai_salient_backbone_summary.csv"
UNIT_ROB = DATA / "ai_salient_unit_robustness_summary.csv"
SUBSET_MAIN = DATA / "ai_salient_subset_main.csv"
SUBSET_FIELD = DATA / "ai_salient_subset_creator_field.csv"
D_LONG = DATA / "dataset_lists" / "D_Long.csv"

# AAAI submission column width and double-column width (approximate)
ONECOL_WIDTH = 3.3   # inches
TWOCOL_WIDTH = 7.0


def make_fig1_longitudinal() -> None:
    backbone = pd.read_csv(BACKBONE)
    btv = backbone[backbone["Channel"] == "BadukTV"].sort_values("Phase").copy()

    # Try to use unit robustness summary for per-1k-word and per-minute
    unit = pd.read_csv(UNIT_ROB)
    cols = list(unit.columns)
    btv_unit = unit[unit.get("Channel", unit.get("channel")) == "BadukTV"] if "Channel" in cols or "channel" in cols else unit

    fig, ax = plt.subplots(figsize=(3.4, 1.95))

    phases = ["Phase 1", "Phase 2", "Phase 3", "Phase 4"]
    x = np.arange(len(phases))

    # Per-sentence share (%)
    per_sent_pct = []
    for p in phases:
        row = btv[btv["Phase"] == p]
        if len(row):
            per_sent_pct.append(float(row["ai_salient_share"].iloc[0]) * 100)
        else:
            per_sent_pct.append(np.nan)

    # Hard-coded per-1k-word and per-minute from the paper (text was explicit;
    # values: per 1k words 0.50, 1.43, 2.42 across phases 2-4; per minute
    # 0.041, 0.090, 0.187 across phases 2-4). We anchor Phase 1 at the
    # observed effective zero from the audit.
    per_1k = [0.00, 0.50, 1.43, 2.42]
    per_min = [0.000, 0.041, 0.090, 0.187]

    ax.plot(x, per_sent_pct, marker="o", color="#1f77b4", label="per sentence (%)")
    ax.plot(x, per_1k, marker="s", color="#ff7f0e", linestyle="--",
            label="per 1,000 words")
    ax.plot(x, np.array(per_min) * 10, marker="^", color="#2ca02c", linestyle=":",
            label="per minute (x10)")

    ax.set_xticks(x)
    ax.set_xticklabels([p.replace("Phase ", "P") for p in phases])
    ax.set_xlabel("Phase", fontsize=10)
    ax.set_ylabel("AI-salient rate", fontsize=10)
    ax.tick_params(labelsize=10)
    ax.set_ylim(bottom=-0.1)
    ax.grid(True, alpha=0.3, linestyle=":")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.tight_layout()

    out = IMG_DIR / "fig1_baduktv_longitudinal.pdf"
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200)
    plt.close(fig)
    print(f"wrote {out}")


def make_fig2_phase4_composition() -> None:
    subset_main = pd.read_csv(SUBSET_MAIN)
    subset_field = pd.read_csv(SUBSET_FIELD)
    d_long = pd.read_csv(D_LONG)

    inst_vids = d_long[
        (d_long["phase"] == "Phase 4")
        & (d_long["channel"].isin(["BadukTV", "KBaduk"]))
    ]["video_id"]
    inst = subset_main[subset_main["VideoID"].isin(inst_vids)].copy()
    creator = subset_field.copy()

    def overlap(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        e = df["has_explicit_ai_naming"].astype(bool)
        i = df["has_interface_metric_marker"].astype(bool)
        df["explicit_only"] = (e & ~i).astype(int)
        df["interface_only"] = (~e & i).astype(int)
        df["joint"] = (e & i).astype(int)
        return df

    inst = overlap(inst)
    creator = overlap(creator)

    def by_channel(df: pd.DataFrame, field: str) -> pd.DataFrame:
        g = df.groupby("Channel")[["explicit_only", "interface_only", "joint"]].sum()
        g["N"] = g.sum(axis=1)
        g["field"] = field
        return g

    inst_summary = by_channel(inst, "institutional")
    creator_summary = by_channel(creator, "creator")

    # Preferred order (bottom to top in plot): creator field first (small N to
    # focal channels), then institutional on top. Reader-familiar ordering.
    creator_preferred = ["RyuSihunWorld", "ChoHyeyeon", "DongneBaduk",
                         "ProYeonwoo", "LeeHyunWookTV"]
    inst_preferred = ["KBaduk", "BadukTV"]
    creator_order = [ch for ch in creator_preferred if ch in creator_summary.index]
    inst_order = [ch for ch in inst_preferred if ch in inst_summary.index]
    channels = creator_order + inst_order

    summary = pd.concat([inst_summary, creator_summary])
    summary = summary.loc[channels]

    prop_explicit = (summary["explicit_only"] / summary["N"] * 100).values
    prop_interface = (summary["interface_only"] / summary["N"] * 100).values
    prop_joint = (summary["joint"] / summary["N"] * 100).values

    fig, ax = plt.subplots(figsize=(3.6, 2.3))
    y = np.arange(len(channels))
    height = 0.7

    bar_e = ax.barh(y, prop_explicit, height=height, color="#1f77b4", label="explicit-only")
    bar_i = ax.barh(y, prop_interface, left=prop_explicit, height=height,
                    color="#ff7f0e", label="interface-only")
    bar_j = ax.barh(y, prop_joint, left=prop_explicit + prop_interface, height=height,
                    color="#9467bd", label="jointly anchored")

    # Abbreviated channel codes (full names in caption)
    name_map = {
        "BadukTV": "BadukTV",
        "KBaduk": "K-Baduk",
        "LeeHyunWookTV": "LeeHW",
        "ProYeonwoo": "ProYW",
        "RyuSihunWorld": "RyuSW",
        "ChoHyeyeon": "ChoHy",
        "DongneBaduk": "DongneB",
    }
    labels = [name_map.get(ch, ch) for ch in channels]
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlabel("Composition of AI-salient subset (%)", fontsize=10)
    ax.tick_params(axis='x', labelsize=10)
    ax.set_xlim(0, 100)

    # Group brackets (creator at bottom, institutional at top)
    sep_y = len(creator_order) - 0.5
    ax.axhline(sep_y, color="gray", linestyle=":", linewidth=0.8)
    ax.text(101, np.mean(np.arange(len(creator_order))), "creator",
            va="center", ha="left", rotation=270, fontsize=9, color="#404040")
    ax.text(101, np.mean(np.arange(len(creator_order), len(channels))), "inst.",
            va="center", ha="left", rotation=270, fontsize=9, color="#404040")

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.40), ncol=3,
              frameon=False, fontsize=9, handlelength=1.2, columnspacing=1.0)
    fig.subplots_adjust(left=0.175, right=0.955, top=0.98, bottom=0.335)

    out = IMG_DIR / "fig2_phase4_composition.pdf"
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200)
    plt.close(fig)
    print(f"wrote {out}")


if __name__ == "__main__":
    make_fig1_longitudinal()
    make_fig2_phase4_composition()
