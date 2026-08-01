# Inter-Coder Reliability Codebook v3.1: AI-Salient Backbone

> **Before you start — what this task is really asking**
>
> This task is **NOT asking you to evaluate Go moves or understand what is happening in a game.** You do not need to have ever played Go.
>
> What you are actually doing is:
> 1. Read **100 Korean sentences** one at a time.
> 2. For each sentence, decide whether it is **talking about an AI system**, using the lexical rules in this codebook.
> 3. About **half** of the 100 sentences have nothing to do with AI (e.g., move analysis, player commentary, small talk). Your job is to identify which ones DO involve AI.
>
> The only things you need to recognize are a few specific Korean words and patterns:
> - AI system names (카타고, 인공지능, 알파고, 절예, etc.) — see §3.1
> - Interface terms for how AI appears on screen (그래프, 승률, 블루스팟, 1.6집, etc.) — see §3.2
> - Reportive citation endings (~라고 하네요, ~다는데, ~로 봐요, etc.) — see §5.4
>
> Take a look at the attached **`visual_primer.png`** first. It shows where "그래프", "블루스팟", and "참고도" appear on a real Korean Go broadcast. You don't need to *interpret* that screen — you just need to match each word to the picture once, so the term is concrete.
>
> Expected effort: **2–3 hours** (about 30–60 seconds per sentence on average). If you're unsure on a particular sentence, leave a brief note in the `notes` column and move on — the lead coder reviews those together with you afterward.

This codebook governs the second-coder pass on a 100-sentence reliability sample drawn from Korean professional Go commentary (YouTube). Read sections 1–3 once before you start, then refer back to sections 4–8 as you code.

## 1. Background

This task examines how Korean Go commentators publicly mediate AI judgment.
In Korean professional Go broadcasts since around 2018, AI engines such as
**KataGo**, **AlphaGo**, and **절예 (Jueyi / Fine Art)** routinely produce
live evaluations that appear on screen — typically as a vertical winrate graph
(white % vs black % of estimated victory) and as recommended-move overlays
on the board itself. Commentators talk *over* this AI-mediated visual
environment.

In late-period commentary (~2018+), AI is the *unmarked default*: it is
visually present on virtually every broadcast, and its outputs implicitly
inform what commentators say. Our research interest is the **marked moments**
— when commentators verbally surface AI as a source ("AI says X"), use AI
interface terms ("the graph dropped"), or otherwise make the AI presence
visible in speech.

You don't need to *play* Go to do this task. You DO need to understand a few
domain conventions, which the glossary in §3 explains.

The data is automatic speech-to-text (STT) output, so some sentences will
contain transcription errors. Section 6.2 explains how to handle them.

## 2. Task

For each sentence, decide:

1. Is the sentence **AI-SALIENT**? (yes / no)
2. If yes, mark which **surface markers** apply (1 = present, 0 = absent;
   non-exclusive — a sentence may have multiple markers).
3. If the sentence is too STT-corrupted to interpret, mark `unclear=1`.

You will fill in seven columns per row in `coding_sheet.csv`:
`is_ai_salient`, `explicit_naming`, `interface_metric`, `frictional_uptake`,
`indirect_citation`, `unclear`, and free-text `notes`.

## 3. Domain Cue Glossary

The following terms appear frequently in Go commentary and signal AI presence.
Read this section before coding.

### 3.1 AI engine names (always count as AI reference)

| Term | What it is |
|---|---|
| **AI**, **인공지능** | Generic AI references |
| **카타고** (KataGo) | Most common open-source Go engine |
| **알파고** (AlphaGo) | DeepMind's engine that defeated Lee Sedol in 2016 |
| **절예** (Jueyi / Fine Art) | Tencent's Go AI |
| **릴라**, **릴라제로** (Leela / Leela Zero) | Open-source engine |
| **돌바람** | Korean-developed Go AI |

> **Note**: The Korean word **엔진** is NOT used in this corpus to refer
> to AI engines in any reliable way. In our data it almost always
> appears in automotive metaphors ("슈퍼 엔진을 달다", "4억짜리 엔진")
> or STT noise. Do NOT count "엔진" as explicit AI naming.

### 3.2 Interface / metric terms in late-period commentary

| Term | Meaning | When it counts as AI |
|---|---|---|
| **그래프** (graph) | In Go commentary, almost always the AI winrate graph | Default: AI. Only NOT AI if explicitly framed otherwise (e.g., "통산 승률 그래프"). |
| **승률** (winrate) | Win probability | Live commentary → AI engine output. Distinguish from career win rate (§6.5). |
| **블루스팟** (blue spot) | KataGo's blue-circle marking the engine's top recommendation | Always AI. |
| **참고도** (reference diagram) | Engine variation display | Always AI when described as engine output. |
| **집** (jip / point) | Territory unit (e.g., "1.6집" = 1.6 points) | Decimal precision X.Y집 where Y ≠ 5 (e.g., 1.6, 2.3, 0.7) is almost always AI display, because humans count integer points. **Exception: 반집 / X집 반 / X.5집** is *traditional human counting* — Korean komi (덤) is 6.5 points, so end-game scores always have a 반집 component (e.g., "반집 차이", "두집 반", "다섯집 반 이깁니다"). Do NOT treat 반집 / X집 반 / X.5집 as AI evidence on its own. |
| **집차** (jip-cha / point gap) | Point difference between players | AI-salient ONLY if same sentence contains another AI/interface anchor (§6.6). |
| **1번 / 2번 / 3번** (1st move / 2nd move) | Engine displays recommendations as a ranked list | When commentary references "1번", "1순위" in a candidate-move context, this is engine ranking. |

### 3.3 Common STT corruptions to recognize and recover

The Whisper STT used here makes systematic errors. When you see one of these,
read the *recovered* meaning (this is Tier 1, see §6.2):

| STT shows | Likely meant | Notes |
|---|---|---|
| 흙 | 흑 | "black" |
| 100 / 백이 | 백 | "white" — STT often hears "백이" as "100이" |
| 발파고 | 알파고 | "AlphaGo" |
| 이공지능 / 인공지 / 인공조 | 인공지능 | "AI" — STT mishears the second syllable |
| 카타 + garbled suffix | 카타고 | "KataGo" |
| 그래플드 / 그래프든 | 그래프 | "graph" |
| 100이 75% | 백이 75% | "white at 75%" |
| 에이아이 | AI | English "AI" transliterated |

If you see these, code as if the recovered word were present.

## 4. AI-Salient Definition

A sentence is **AI-SALIENT** if it satisfies at least ONE of:

**(a) Explicit AI reference** — contains an AI engine name from §3.1 as a
clean, recognizable token. (Note: "엔진" is excluded — see §3.1.)

**(b) Interface / metric marker** — contains language from §3.2 that
publicly renders AI output:
- **그래프** (winrate graph)
- **블루스팟**, **참고도** (KataGo visualizations)
- **승률** in engine context (see §6.5)
- decimal-precision % (e.g., 52.3%, 75.6%) or integer % in live engine
  context (see §6.5)
- **1.6집** / **2.3집** etc. (decimal point-gap)
- **집차** when locally anchored (§6.6)

**(c) Indirect AI relay** — Korean reportive form in game-progress context
even without naming AI:
- **~라고 합니다 / 하네요** ("[engine] says")
- **~한다고 합니다 / 하네요** ("[engine] does X, [it] says")
- **~라고 해요** (casual variant)
- **~다고 얘기하고 있습니다 / 얘기하네요** ("[engine] is saying that...")
- **~라긴 한데 / ~다긴 한데** ("[engine] says X, but...") — reportive +
  qualifying
- **~다는데 / ~라는데 / ~한다는데** — colloquial contractions of
  "~다고/라고/한다고 하는데"; carry the same reportive force
  ("[engine] says X, but...")

These count as AI-salient when the sentence is about a game move or
evaluation; the implicit speaker in late-period Go commentary is the engine.
(If the reportive form clearly relays a *human* speaker — interview,
player quote — it does NOT count. See §6.4.)

If NONE of (a)–(c) applies, the sentence is **non-AI-salient**.

## 5. Surface Markers (Non-Exclusive)

For each AI-salient sentence, mark all that apply.

### 5.1 EXPLICIT_NAMING (column: `explicit_naming`)
Direct mention of an AI engine name from the §3.1 glossary.
- "AI가 이 수를 추천하고 있어요" → 1
- "카타고는 여기를 가장 좋게 봐요" → 1
- "지금 인공지능 형세는..." → 1

### 5.2 INTERFACE_METRIC (column: `interface_metric`)
Interface or metric term in engine context, per §4(b).
- "승률이 52.3%로 올라갔네요" → 1 (decimal % in winrate context)
- "그래프가 흑 쪽으로 넘어갔어요" → 1
- "1.6집 차이로 흑이 앞서네요" → 1
- "지금 70% 정도네요" in live commentary → 1
- "이 선수의 통산 승률은 65%" → 0 (player record)

### 5.3 FRICTIONAL_UPTAKE (column: `frictional_uptake`)
Co-occurring lexical markers of difficulty, disbelief, or interpretive
strain. Includes ALL FOUR sub-types below:

| Sub-type | Examples |
|---|---|
| **(a) Human ability markers** | "사람은 못 찾죠", "사람은 그렇게 못 두죠", "찾기가 어렵죠", "사람은 어렵다". **Variant**: when the commentator marks a human limit due to lack of access to AI tools — e.g., "저희는 그래프 보면서 말씀드릴 수 있지만 두 대국자는 그게 없으니까 다르게 두는 거죠" ("We can speak with the graph in front of us, but the two players don't have it, so they play differently") — also count as friction (a). |
| **(b) Commentator disbelief** | "야 이게", "어?", "엇", "놀랍다", "신기하네", "이해가 힘들다", "믿기지 않는". **Variant**: when conflicting interface signals lead the commentator to mark surprise ("그래프는 이긴다고 하는데 집차 보면 어?") also count as friction (b). |
| **(c) Engine self-uncertainty** | "AI도 모르겠다", "AI도 헤매고", "AI도 갈등이", "AI 자체가 헷갈리는" |
| **(d) Explicit qualification of engine output** | "AI는 이렇게 보지만 실전에선", "정답이라긴 한데 사람은…", "AI는 이긴다고 하긴 하는데" |

**(d) vs. mere contrast**: friction (d) requires *explicit qualifying language* about AI's judgment ("~지만 실전에선", "~라긴 한데", "~라는데 야 이게"). A *purely descriptive contrast* — "AI does X, the human does Y" — without qualifying lexicon does NOT trigger friction.

| Pattern | friction (d)? | Reason |
|---|---|---|
| "AI는 이렇게 두라고 하지만 실전에서는 사람이 그렇게 못 두죠" | ✓ TRUE | "~지만 실전에서는" qualification |
| "AI는 이쪽을 더 좋게 보고 사람은 저쪽을 더 좋게 봐요" | ✗ FALSE | bare contrast; no qualifying lexicon |
| "AI는 이긴다고 하긴 하는데 잘 모르겠네요" | ✓ TRUE | "~긴 한데 ~모르겠다" qualification |

**Conceptual core**: the sentence does not just transparently relay AI
output — it adds qualification, contrast, surprise, or marks the AI
output as difficult, unusual, or itself uncertain.

### 5.4 INDIRECT_CITATION (column: `indirect_citation`)
Korean reportive form used to relay machine judgment. The recognized
forms (also see §4(c)):

- canonical: **~라고 합니다 / 하네요**, **~한다고 합니다 / 하네요**,
  **~라고 해요**, **~다고 얘기하고 있습니다**
- contracted (colloquial): **~다는데 / ~라는데 / ~한다는데** — these
  are spoken contractions of "~다고/라고/한다고 하는데" and carry the
  same reportive force ("[engine] says X, but...")
- engine-perspective form: **~로 보거든요 / ~로 봐요 / ~로 봅니다**
  ("[engine] sees X as Y") — when an evaluative perspective is asserted
  about a game move/state without an explicit subject, the implicit
  perspective-holder in late-period Go commentary is the engine.
  Example: "이수를 실수로 보거든요" → engine sees this move as a
  mistake → indirect_citation = 1. **When the engine IS explicitly named alongside a ~봐요 / ~로 봐요 perspective form, mark BOTH EXPLICIT_NAMING and INDIRECT_CITATION** (per the §2.2 non-exclusive rule). Example: "절예는 이 자리를 1순위로 봐요" → explicit_naming = 1 AND indirect_citation = 1.
- reportive + qualifying: **~라긴 한데 / ~다긴 한데** ("[engine] says
  X, but...") — when this form appears, also mark FRICTIONAL_UPTAKE
  sub-type (d)

**This marker is non-exclusive with EXPLICIT_NAMING — both can be 1 on
the same sentence.**

- "이쪽으로 막으라고 하네요" → 1 (pure reportive relay)
- "카타고는 여길 잡으라고 하네요" → 1 (explicit naming AND reportive —
  both surface markers fire)
- "인공지능은 여기 두면 된다는데 야 이게…" → 1 (contracted reportive +
  also FRICTIONAL_UPTAKE for "야 이게")
- "박정환 선수가 그렇게 말했다고 합니다" → 0 (relays *human* speech)

A reportive form relaying a player or interview quote does NOT count.
Engine-relayed reportives are recognizable because the relayed content
is a move recommendation, evaluation, or move sequence — engine-style
content.

## 6. Special Rules

### 6.1 Context rule
**Code each sentence using ONLY the sentence text provided.** Do not infer
from surrounding context, video metadata, or other sentences.

### 6.2 STT (speech-to-text) handling — 3-tier rule

**Tier 1 — Recoverable**: STT has minor typos but the meaning is clear
(e.g., "흙" → "흑", "100이" → "백이", "발파고" → "알파고"). Code based on
the *recovered* meaning. The §3.3 list covers the most common typos.

**Tier 2 — Partially recoverable**: An AI-salient keyword appears glued
to a garbled token (e.g., "AI1쥐리"). The keyword is NOT a clean token,
so do NOT count it. If no other clean AI/interface cue exists in the
sentence → `is_ai_salient=no`, `unclear=0`. **Tier 2 is treated as non-AI, NOT as unclear**: parts of the sentence are recoverable, but the AI markers are not.

**Tier 3 — Unrecoverable**: the *meaning of the sentence itself* cannot be inferred at all (most words garbled, the topic of the utterance itself unknown). Set `unclear=1`, `is_ai_salient=no`, all surface markers = 0. Move to next sentence.

**Tier 2 vs. Tier 3 boundary**: if you can guess "what topic the sentence is about", it is Tier 2 (non-AI). If you cannot even guess "what topic the sentence is about", it is Tier 3 (unclear). `unclear` is reserved for Tier 3 — Tier 2 partial garbles are *not* unclear.

### 6.3 Cut-off / truncated sentences
If a sentence ends mid-clause AND the AI-relevant fragment is incomplete
(e.g., "...이 자리에서 흑이 승률을..."), apply Tier 2: do not infer
markers from the truncated fragment alone. If the truncation is the only
candidate AI cue, mark non-AI-salient.

### 6.4 Meta-discourse about AI
Mentions of AI as a topic, tool, era, or research methodology — not
just as a live source of judgment — also count as AI-salient. Do not
try to distinguish "AI as quoted source" from "AI as topic" at this
stage.

- "AI 시대에 바둑이 많이 변했어요" → AI-salient, EXPLICIT_NAMING=1
- "이따 인공지능으로 찍어볼게요" → AI-salient, EXPLICIT_NAMING=1
- "인공지능 프로그램 어디서 사요?" → AI-salient, EXPLICIT_NAMING=1

The exception is reportives that relay *human* speech (e.g., "그 선수가
그렇게 말했다고 합니다"); see §5.4.

### 6.5 Percentage and 집 disambiguation

| Pattern | Reading | Code as |
|---|---|---|
| Decimal % (52.3%, 75.6%) | Almost always AI display | INTERFACE_METRIC = 1 |
| Decimal 집 X.Y where Y ≠ 5 (1.6집, 2.3집, 0.7집) | Almost always AI estimate (humans count integer points) | INTERFACE_METRIC = 1 |
| 반집 / X집 반 / X.5집 ("반집 차이", "두집 반 이깁니다", "다섯집 반") | Traditional human counting derived from komi (덤 = 6.5집) | non-AI on its own (treat as integer-style commentary) |
| Integer % (50%, 70%) + live game commentary, "지금 ~%로 올라갔다" framing | Engine winrate | INTERFACE_METRIC = 1 |
| Integer % + "통산", "이 선수의", "지금까지" framing | Player career record | non-AI |
| Integer % as commentator's subjective probability ("저는 70%로 ~할 거 같다", "선수가 그 수를 못 봤을 가능성이 80%") | Speaker estimate, not engine | non-AI |
| **Player name + 흑/백승률 + style/personality framing** ("X 선수는 흑승률이 더 높은 스타일이죠", "Y는 백을 잡았을 때 승률이 좋습니다") | Player attribute / career commentary; not live engine output | non-AI |
| Bare 승률 with no engine context, in live game commentary | Default: AI engine output (winrate graph is on screen by default) | INTERFACE_METRIC = 1 |
| Bare 승률 framed as career stat | Player record | non-AI |

When in doubt about a bare integer %, lean toward AI in live game
commentary; lean non-AI when the framing is about player history or
commentator opinion.

### 6.6 집차 / point-gap rule
**집차** alone is AI-salient ONLY if the same sentence contains another
AI/interface anchor (AI keyword, 그래프, 승률, decimal %, 카타고, etc.).
Without same-sentence anchor → non-AI-salient.

This rule extends to **integer point-gap expressions** ("두집 차이",
"세집 차이", "X집 차이") when an AI/interface anchor is present in the
same sentence: anchor wins, integer counts as engine-relayed evaluation
even though it's an integer. Without anchor, integer "X집 차이" is
ordinary human counting → non-AI.

| Pattern | Anchor in same sentence? | Code |
|---|---|---|
| "아직까지는 집차가 거의 변하지 않았습니다" | no | non-AI |
| "카타고 분석으로는 두집 정도 차이입니다" | yes (카타고) | INTERFACE_METRIC = 1 |
| "카타고는 흑이 두집 차이로 앞선다고 보네요" | yes (카타고 + reportive) | INTERFACE_METRIC = 1 |
| "두집 차이입니다" (no anchor) | no | non-AI (integer human counting) |

## 7. Coding Workflow

For each row in `coding_sheet.csv`:

1. Read the `sentence_text` once.
2. **Tier 3 check**: Is the sentence too garbled to interpret? If yes →
   `unclear=1`, `is_ai_salient=no`, all four surface markers = 0.
   Move on.
3. **AI-salient check (§4)**: Does the sentence satisfy any of (a)–(c)?
   If no → `is_ai_salient=no`, all four surface markers = 0.
4. **Surface marker check (§5)**: For each of the four markers
   (`explicit_naming`, `interface_metric`, `frictional_uptake`,
   `indirect_citation`), mark 1 if applicable, 0 otherwise. Note:
   `explicit_naming` and `indirect_citation` can BOTH be 1 on the
   same sentence.
5. Use the `notes` column to flag genuinely ambiguous cases or
   anything you want the lead coder to review.

## 8. Walked-Through Examples

These cover the most common edge cases. Read them all once before
starting; refer back when uncertain.

**Example 1 — clean explicit naming**
> "AI가 이 수를 추천하고 있어요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 1 | 0 | 0 | 0 | 0 |

Reasoning: "AI가" is a clean explicit AI reference (§4(a), §5.1).

---

**Example 2 — clean interface marker**
> "승률이 52.3%로 올라갔네요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 0 | 1 | 0 | 0 | 0 |

Reasoning: "승률" + decimal % is engine winrate display (§4(b), §5.2,
§6.5).

---

**Example 3 — pure reportive (implicit AI source)**
> "이쪽으로 막으라고 하네요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 0 | 0 | 0 | 1 | 0 |

Reasoning: "~라고 하네요" relays a move recommendation. The unstated
speaker in late-period Go commentary is almost always the engine
(§4(c), §5.4).

---

**Example 4 — explicit + reportive (both flags)**
> "카타고는 여기를 잡으라고 하네요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 1 | 0 | 0 | 1 | 0 |

Reasoning: "카타고" is explicit naming AND "라고 하네요" is reportive
relay. INDIRECT_CITATION is non-exclusive with EXPLICIT_NAMING (§5.4).

---

**Example 5 — human-machine contrast (friction sub-type a)**
> "AI는 여기를 추천하지만 사람은 그렇게 두기 어렵죠"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 1 | 0 | 1 | 0 | 0 |

Reasoning: Explicit AI naming + "사람은 ... 어렵죠" matches friction
sub-type (a) human ability marker (§5.3).

---

**Example 6 — engine self-uncertainty (friction sub-type c)**
> "AI도 이번 판은 답을 찾기 어려워 보이네요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 1 | 0 | 1 | 0 | 0 |

Reasoning: "AI도 ... 어려워" marks engine self-uncertainty — friction
sub-type (c) (§5.3).

---

**Example 7 — player record (non-AI despite "승률")**
> "박정환 선수의 통산 승률은 65%입니다"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| no | 0 | 0 | 0 | 0 | 0 |

Reasoning: "통산 승률" frames this as career statistic, not live
engine output (§6.5).

---

**Example 8 — commentator's subjective probability (non-AI)**
> "이 선수는 이걸 못 봤을 가능성이 80% 정도일 것 같아요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| no | 0 | 0 | 0 | 0 | 0 |

Reasoning: 80% is the commentator's own estimate of a player's
knowledge state, not engine winrate (§6.5).

---

**Example 9 — 집차 alone (non-AI)**
> "초반 대비해서 집차에는 거의 변동이 없네요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| no | 0 | 0 | 0 | 0 | 0 |

Reasoning: "집차" appears alone with no same-sentence AI anchor (§6.6).

---

**Example 10 — cut-off (non-AI)**
> "이 시점에서 흑이 승률을..."

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| no | 0 | 0 | 0 | 0 | 0 |

Reasoning: Sentence truncates before establishing engine context;
markers cannot be inferred from the truncated fragment alone (§6.3
Tier 2).

---

**Example 11 — STT unrecoverable**
> "그러서메 카지나 누가 그저랬으니 보네 어"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| no | 0 | 0 | 0 | 0 | 1 |

Reasoning: STT too garbled to determine the meaning of the sentence
itself (§6.2 Tier 3).

---

**Example 12 — meta-discourse about AI**
> "이따 인공지능으로 한번 찍어볼게요"

| is_ai_salient | explicit_naming | interface_metric | frictional_uptake | indirect_citation | unclear |
|---|---|---|---|---|---|
| yes | 1 | 0 | 0 | 0 | 0 |

Reasoning: Even though AI isn't being live-relayed, "인공지능" is
mentioned as a tool (§6.4).

## 9. Output Format

In `coding_sheet.csv`, fill in seven columns per row:

| Column | Values |
|---|---|
| `is_ai_salient` | `yes` / `no` |
| `explicit_naming` | `1` / `0` |
| `interface_metric` | `1` / `0` |
| `frictional_uptake` | `1` / `0` |
| `indirect_citation` | `1` / `0` |
| `unclear` | `1` (only for Tier 3 STT) / `0` |
| `notes` | free-text, optional |

Constraints:
- If `is_ai_salient = no`, all four marker columns must be `0`.
- If `unclear = 1`, all four marker columns must be `0` and
  `is_ai_salient = no`.
- `explicit_naming = 1` and `indirect_citation = 1` may co-occur.

If you find a case the codebook doesn't clearly resolve, code it as
best you can and write a short note in `notes`. Send the completed
CSV back to the lead coder.

Thank you for the careful work.
