#!/usr/bin/env python3
"""
Compute inter-coder (or intra-coder test-retest) reliability between a
filled-in coding sheet and the answer key.

Usage:
    python compute_reliability.py [path/to/filled_coding_sheet.csv]

Defaults to data/intercoder_sample/self_check/coding_sheet_lead_v2.csv.

Outputs Cohen's kappa for:
  - is_ai_salient (binary, excluding unclear=1 from EITHER coder)
  - each surface marker (binary), computed only on items where BOTH coders
    say is_ai_salient=yes (markers are only defined inside AI-salient)

Includes:
  - 2x2 confusion matrix per metric
  - observed agreement, expected agreement, kappa
  - normal-approximation 95% CI on kappa (Fleiss/Cohen large-sample SE)

No scipy dependency.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANSWER = ROOT / "data" / "intercoder_sample" / "answer_key.csv"
DEFAULT_CODER = ROOT / "data" / "intercoder_sample" / "self_check" / "coding_sheet_lead_v2.csv"


def to_bool(v: str) -> bool:
    return str(v).strip().lower() in ("true", "1", "yes", "y")


def cohens_kappa(a: list[bool], b: list[bool]) -> dict[str, float]:
    """Cohen's kappa for two binary raters."""
    n = len(a)
    if n == 0:
        return {"n": 0, "kappa": float("nan"), "po": float("nan"), "pe": float("nan"),
                "tp": 0, "tn": 0, "fp": 0, "fn": 0, "ci_low": float("nan"), "ci_high": float("nan")}
    tp = sum(1 for x, y in zip(a, b) if x and y)
    tn = sum(1 for x, y in zip(a, b) if not x and not y)
    fp = sum(1 for x, y in zip(a, b) if not x and y)  # b says yes, a says no
    fn = sum(1 for x, y in zip(a, b) if x and not y)  # a says yes, b says no
    po = (tp + tn) / n
    pa_yes = (tp + fn) / n
    pb_yes = (tp + fp) / n
    pe = pa_yes * pb_yes + (1 - pa_yes) * (1 - pb_yes)
    if pe >= 1.0:
        kappa = 1.0 if po == 1.0 else 0.0
    else:
        kappa = (po - pe) / (1 - pe)
    # Cohen (1960) large-sample SE
    if 0 < pe < 1:
        se = math.sqrt(po * (1 - po) / (n * (1 - pe) ** 2))
    else:
        se = float("nan")
    return {
        "n": n,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "po": po,
        "pe": pe,
        "kappa": kappa,
        "se": se,
        "ci_low": kappa - 1.96 * se if not math.isnan(se) else float("nan"),
        "ci_high": kappa + 1.96 * se if not math.isnan(se) else float("nan"),
    }


def kappa_label(k: float) -> str:
    """Landis & Koch interpretation."""
    if math.isnan(k):
        return "n/a"
    if k < 0:
        return "poor (<0)"
    if k < 0.20:
        return "slight (0.00–0.20)"
    if k < 0.40:
        return "fair (0.21–0.40)"
    if k < 0.60:
        return "moderate (0.41–0.60)"
    if k < 0.80:
        return "substantial (0.61–0.80)"
    return "almost perfect (0.81–1.00)"


def load(path: Path, coder_label: str) -> dict[int, dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return {int(r["item_id"]): r for r in csv.DictReader(f)}


def main() -> None:
    coder_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CODER
    if not coder_path.exists():
        print(f"ERROR: coder file not found: {coder_path}")
        sys.exit(1)

    answer = load(ANSWER, "answer_key")
    coder = load(coder_path, "coder")
    common = sorted(set(answer) & set(coder))

    # ---- 1. is_ai_salient (binary), excluding items where EITHER coder marked unclear=1
    ai_a, ai_b = [], []
    excluded = 0
    for iid in common:
        a = answer[iid]
        c = coder[iid]
        a_unclear = to_bool(a.get("unclear", "False"))
        c_unclear = to_bool(c.get("unclear", "False"))
        if a_unclear or c_unclear:
            excluded += 1
            continue
        a_label = a["true_label"] == "AI-salient"
        c_label = (c.get("is_ai_salient", "").strip().lower() in ("yes", "y", "true", "1"))
        ai_a.append(a_label)
        ai_b.append(c_label)
    k = cohens_kappa(ai_a, ai_b)

    print("=" * 70)
    print(f"Reliability: {coder_path.name} vs answer_key.csv")
    print("=" * 70)
    print()
    print(f"is_ai_salient (binary)  --  N={k['n']} (excluded {excluded} unclear)")
    print(f"  confusion: tp={k['tp']}  tn={k['tn']}  fp={k['fp']}  fn={k['fn']}")
    print(f"  observed agreement P_o = {k['po']:.3f}")
    print(f"  expected agreement P_e = {k['pe']:.3f}")
    print(f"  Cohen's kappa = {k['kappa']:.3f}  [95% CI {k['ci_low']:.3f}, {k['ci_high']:.3f}]")
    print(f"  → {kappa_label(k['kappa'])}")
    print()

    # ---- 2. surface markers, computed only on items where BOTH say AI-salient
    marker_pairs = {
        "explicit_naming": ("has_explicit_ai_naming", "explicit_naming"),
        "interface_metric": ("has_interface_metric_marker", "interface_metric"),
        "frictional_uptake": ("has_frictional_uptake", "frictional_uptake"),
        "indirect_citation": ("has_indirect_ai_citation", "indirect_citation"),
    }

    both_ai = [
        iid for iid in common
        if answer[iid]["true_label"] == "AI-salient"
        and coder[iid].get("is_ai_salient", "").strip().lower() in ("yes", "y", "true", "1")
    ]
    print(f"Surface markers  --  computed on N={len(both_ai)} items where BOTH say AI-salient")
    print()
    for label, (a_col, c_col) in marker_pairs.items():
        a_vals = [to_bool(answer[i][a_col]) for i in both_ai]
        b_vals = [to_bool(coder[i].get(c_col, "")) for i in both_ai]
        k = cohens_kappa(a_vals, b_vals)
        print(f"  {label}  (n={k['n']})")
        print(f"    confusion: tp={k['tp']} tn={k['tn']} fp={k['fp']} fn={k['fn']}")
        print(f"    P_o={k['po']:.3f}  P_e={k['pe']:.3f}  kappa={k['kappa']:.3f}  "
              f"[95% CI {k['ci_low']:.3f}, {k['ci_high']:.3f}]  → {kappa_label(k['kappa'])}")
        print()

    # ---- 3. show disagreements for review
    print("=" * 70)
    print("Disagreements on is_ai_salient (review these to refine codebook):")
    print("=" * 70)
    for iid in common:
        a = answer[iid]
        c = coder[iid]
        if to_bool(a.get("unclear", "False")) or to_bool(c.get("unclear", "False")):
            continue
        a_label = a["true_label"] == "AI-salient"
        c_label = c.get("is_ai_salient", "").strip().lower() in ("yes", "y", "true", "1")
        if a_label != c_label:
            print(f"  item {iid:>3}: answer={'AI' if a_label else 'non-AI'}  coder={'AI' if c_label else 'non-AI'}")
            print("    [sentence text withheld from the public release]")


if __name__ == "__main__":
    main()
