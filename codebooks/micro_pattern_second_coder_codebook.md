# Micro-Pattern Second-Coder Codebook

This packet is meant to assess whether the qualitative micro-patterns discussed
in the paper can be recognized by a second coder with reasonable consistency.

The unit is a single target sentence, shown together with one previous and one
next sentence for context.

The packet is multi-label. A sentence can receive more than one label.

## Labels

### Reportive Citation

Use when the sentence relays machine judgment through ordinary reportive stance
without repeatedly naming the machine as an external authority.

Typical cues:
- `...한다고 합니다`
- `...라고 하네요`
- `...라고 합니다`

Examples of the underlying function:
- relaying that a move is good/bad
- relaying what the engine prefers
- relaying a probability or evaluation through reportive Korean

### Translation Move

Use when the sentence explains or unpacks what an AI-facing evaluation means in
more publicly intelligible language.

Typical cues:
- `무슨 얘기냐면`
- explanatory restatement after an AI/graph/winrate claim

Examples of the underlying function:
- turning a graph or probability into plain-language board meaning
- bridging from machine output to practical explanation

### Human-Machine Contrast

Use when the sentence explicitly contrasts human playability, visibility, or
understanding with machine evaluation.

Typical cues:
- `사람은`
- `인간은`
- `냉정하게`
- formulations like `사람은 못 둔다`, `AI는 보는데 인간은 어렵다`

Examples of the underlying function:
- contrasting what the engine sees with what a human would choose
- highlighting difficulty or impossibility for a human player

### Judgment Relay

Use when the sentence relays a machine-backed evaluative judgment toward a move
or board situation.

Typical cues:
- `실수라고 합니다`
- `안 좋다고 합니다`
- closely related machine-backed negative or corrective evaluation

Examples of the underlying function:
- ventriloquizing a norm of correctness
- relaying that a move is a mistake, bad, or inferior

## Decision Notes

1. Use `PrevSentence` and `NextSentence` to resolve elliptical cases, but code
   the target sentence itself.
2. Do not label a sentence based only on broad theme. The target should perform
   the discourse move itself, or very clearly inherit it from the immediate
   context.
3. A sentence can receive more than one label.
4. If none apply, leave all `SC_*` labels at `0`.
5. If the case is unclear, add a brief note rather than overcoding.

## Important Caveat

The internal comparison file currently contains draft primary heuristic labels
used only to scaffold later agreement checking. Those primary labels should be
manually reviewed before any agreement metric is interpreted substantively.
