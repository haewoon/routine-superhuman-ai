# Expanded-Only Audit Codebook

This audit evaluates the `expanded-only` layer: sentences that are captured by the expanded AI-salient subset but **not** by the strict backbone.

The goal is not to recover a fine-grained taxonomy. The goal is to check whether this expanded layer is conservative enough to function as a sensitivity analysis for `routinized` or `indirect` AI mediation.

## Unit of Judgment

Judge the `TargetSentence` first.

Use `PrevSentence` and `NextSentence` only to resolve ellipsis or reportive forms whose source is unclear in isolation.

## Labels

### `R1` Clear AI-Mediated

Use `R1` when the sentence is best understood as relaying, paraphrasing, or operationalizing AI output in a Go-commentary context.

Typical cases:
- win probability / percentage / point-gap reports that function like engine metrics
- reportive forms that clearly relay an engine or graph recommendation
- indirect but still recognizable AI-mediated move guidance

Examples:
- `김은지가 이길 확률이 2.9%라고 합니다`
- `여기를 쳐서 이걸 버리라고 합니다`
- `그래프로 보면 10% 떨어진다고 합니다`

### `R2` Ambiguous but Plausibly AI-Mediated

Use `R2` when the sentence could reasonably be an AI-mediated relay, but the source is not fully clear from the sentence and its adjacent context.

Typical cases:
- reportive or recommendation-like language where AI is plausible but not fully secured
- move guidance that feels engine-like but could also be human expert speech
- context that suggests AI mediation, but only weakly

### `R3` Not AI-Mediated

Use `R3` when the sentence should not be counted as routinized or indirect AI mediation.

Typical cases:
- ordinary human recommendation or shape judgment
- tournament logistics, rankings, player background, or event talk
- general reportive speech not tied to AI output
- commentary where percentages or numbers are not functioning as AI-style metrics

## Decision Heuristics

- If the sentence contains `%`, `퍼센트`, `승률`, or `확률` and clearly functions as a game-state probability report, lean `R1`.
- If the sentence uses `~한다고 합니다` or `~라고 하네요`, ask: does it appear to relay a machine-like judgment about move choice, graph interpretation, or game-state evaluation?
- Do not mark a sentence `R1` just because it sounds authoritative.
- Do not mark a sentence `R1` just because it contains a general Go term such as `정수`, `최선`, or `추천`.
- When the evidence is mixed, prefer `R2` over `R1`.
- When the sentence is just ordinary human commentary, use `R3`.

## Practical Goal

This audit is intended to answer a narrow methodological question:

`Among the sentences added by the expanded layer, how many are genuinely plausible cases of routinized or indirect AI mediation?`

If `R3` becomes too common, the expanded layer is too loose and should be tightened.
