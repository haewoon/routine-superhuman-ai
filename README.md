# Routine Superhuman AI: Public AI Mediation in Korean Go Commentary

Code and data for:

> **When AI Becomes Routine: A Decade of Public AI Mediation in Korean Go Commentary.**
> Haewoon Kwak. AAAI/ACM Conference on AI, Ethics, and Society (AIES), 2026.

The paper studies how human commentators publicly mediate superhuman AI
judgment in Korean Go YouTube commentary over 2015--2024, using a
precision-first, keyword-anchored "AI-salient" subset of commentary.

## What is here, and what is not

This repository contains code, keyword rules, per-video metadata, and
validation templates. It does **not** contain raw media, transcripts, chat
message text, or user identifiers. See [ETHICS.md](ETHICS.md) for the
reasoning and the exact columns removed.

The practical consequence: analyses that operate on the de-identified
AI-salient subset can be re-run end to end from this repository, while
analyses that consume the transcript corpus cannot. Both kinds of script
are included, because the second kind still documents the exact procedure
behind the paper's numbers. The table below says which is which.

## Layout

```
code/analysis/     analysis scripts (see the table below)
code/figures/      figure generation for Figures 2 and 3
data/              de-identified subsets, per-video metadata, derived tables
codebooks/         coding manuals used for the audits and reliability checks
```

## Reproducing the paper's numbers

Install dependencies (`pip install -r requirements.txt`), then run scripts
from the repository root:

```bash
python code/analysis/composition_mixed_effects.py
```

| Script | Runs here? | Paper claim it supports |
|---|---|---|
| `composition_mixed_effects.py` | yes | §5.2 GEE: OR = 0.66 [0.48, 0.91], p = 0.010 (video-clustered, 172 clusters); OR = 0.66 [0.26, 1.66], p = 0.37 (channel-clustered) |
| `composition_chisq.py` | yes | §5.2 per-video Welch tests; Appendix G aggregated chi-square |
| `bootstrap_stability.py` | yes | Appendix E bootstrap CIs for the precision and false-negative audits |
| `compute_reliability.py` | yes | §3 intra-rater kappa (default run) and inter-rater kappa (pass the calibrated second-coder sheet as an argument) |
| `make_revision_figures.py` | yes | Figures 2 and 3 |
| `build_ai_salient_subset.py` | no | The keyword rules themselves (paper Table 2). Needs the transcript corpus |
| `analyze_ai_salient_subset.py` | no | §5.1 longitudinal shares and Table 3. Needs the transcript corpus for denominators |
| `analyze_ai_salient_unit_robustness.py` | no | §5.1 per-1,000-word and per-minute denominators |
| `analyze_interface_subtypes.py` | no | §5.2 interface sub-types. Re-derives sub-types from sentence text; the resulting distribution is in `data/subtype_distribution.json` |

To reproduce the reported inter-rater agreement, pass the second-coder sheet:

```bash
python code/analysis/compute_reliability.py data/intercoder_sample/second_coder/coding_sheet_second_coder.csv
```

Three differences from the working-repository originals, all applied by the
build script: figures are written to `figures/` instead of into the paper
tree, the reliability script prints a placeholder where it would otherwise
echo a coded sentence, and `bootstrap_stability.py` stops after the two
statistics Appendix E reports.

Figure 1 (broadcast layouts) is an annotated composite of two broadcast
screenshots. Its generator is not included because the source frames are
copyrighted broadcast material that this repository does not redistribute.

The OCR winrate-visibility check is likewise not included as code. That
analysis rested on per-video manually annotated regions of interest and
manual frame verification rather than on an automated pipeline; the
per-video visibility ratios behind those figures are in
`data/visual_presence_phase4.csv` (54 Phase 4 videos, mean 97.99%, median
99.83%, 51 of 54 at or above 95%) and `data/visual_presence_phase3.csv`
(6 Phase 3 videos under the format-specific detector, mean 86.9%), and
Appendix C of the paper documents the calibration procedure.

## Data files

`data/ai_salient_subset_main.csv` and `data/ai_salient_subset_creator_field.csv`
are the AI-salient subsets with the sentence text removed. Every marker
column the analyses depend on is retained, so the composition analyses
reproduce exactly. `data/dataset_lists/` holds the per-video sampling
frames, and `data/validation/` holds the audit and coding sheets with text
columns removed.

## Citation

```bibtex
@inproceedings{kwak2026routine,
  title     = {When {AI} Becomes Routine: A Decade of Public {AI} Mediation
               in Korean Go Commentary},
  author    = {Kwak, Haewoon},
  booktitle = {Proceedings of the AAAI/ACM Conference on AI, Ethics,
               and Society (AIES)},
  year      = {2026}
}
```

## License

The original code, documentation, and data in this repository are licensed
under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE). Section 2 excludes
Anthropic and related parties as defined there. Third-party materials remain
subject to their respective terms.

## Contact

Haewoon Kwak, Indiana University Bloomington, hwkwak@iu.edu
