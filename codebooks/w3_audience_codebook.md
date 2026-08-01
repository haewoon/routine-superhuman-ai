# W3 Audience Codebook

This codebook is for hand-coding audience messages in chat windows around AI-salient commentary events.

The coding goal is not to classify all chat discourse exhaustively. It is to determine whether and how audience talk takes up AI-salient commentary moments.

## Unit

The primary unit is a single chat message.

Messages can be multi-labeled.

Because YouTube live chat messages are usually short, reactive, and elliptical, richer discourse moves such as translation uptake and human--machine contrast are expected to be relatively rare. Do not force `U6` or `U7` unless the message makes those functions explicit.

## Core Labels

### U1. AI Uptake

Use when the message directly references AI-facing content from commentary.

Examples:
- AI / 인공지능 / KataGo / 엔진
- 그래프 / 승률 / 확률 / 집차
- blue spot / recommendation point

This includes repetition or paraphrase of the AI-facing object even when the message is very short.

This also includes some contextual uptake cases, but only when the inherited object is still clearly AI-facing. In practice, use `U1` for context-dependent uptake when one of the following is true:
- the message clearly inherits an AI-facing metric or interface object from the immediately preceding commentary
- the message repeats a winrate/probability-style numeric judgment that would normally be understood as an AI-facing evaluation in context

Examples of contextual `U1`:
- "갑자기 저렇게 달라집니까?" after commentary about a graph/winrate shift
- "90프로요?" after commentary reporting a probability estimate
- "7대3으로 이기고 있네요" if the surrounding commentary makes clear that this is a win-probability style report rather than a tournament score update

Do **not** use `U1` for contextual reactions when the AI-facing object has dropped out and the remaining message is only general player praise, generic board talk, or broad game-status commentary.

Examples that are better treated as `U5` than `U1`:
- "그럼 스웨가 그 짧은 시간에 엄청 잘 둔 거네요" when the message is mainly praising the player rather than taking up the AI object itself
- generic comments like "잘 뒀네요", "끝났나 보다", or "흑이 이기겠네요" when they no longer clearly point back to an AI-facing metric or interface object

### U2. Deference / Alignment

Use when the message treats AI or AI-facing evaluation as correct, trustworthy, or authoritatively decisive.

Examples:
- "역시 AI"
- "그래프가 맞네"
- "AI가 맞다"
- "확률상 그렇네"

This also includes exaggerated praise or comparison that presumes AI as the standard of correctness.

Examples:
- "치팅 수준이다" when the intended meaning is that the player's move matches AI too perfectly
- "카타고급 바둑"

### U3. Skepticism / Challenge

Use when the message questions, resists, or challenges AI-facing evaluation.

Examples:
- "그래프 이상하다"
- "AI도 틀린 것 같은데"
- "이건 사람 판단이 더 맞다"

The target of skepticism must be the AI-facing evaluation itself.
Do **not** use `U3` when the audience is instead mocking a player, reacting to a bad position, or expressing disbelief about the game situation while still accepting the AI-facing metric as valid.

Examples that are **not** `U3`:
- laughing at a player because the winrate is only 5%
- "실화인가" when the surprise is about the board situation rather than about the graph being wrong

### U4. Commentator Challenge

Use when the audience evaluates the commentator's authority relative to AI or relative to another expert.

Examples:
- "해설보다 AI가 낫다"
- "해설이 놓쳤다"
- "기사보다 그래프를 믿어야"

This label is about metacommentary on the expert, not only on the board.

### U5. Phatic / Background

Use when the message is mostly social, emotional, player-oriented, or operational rather than AI-relevant.

Examples:
- greetings
- cheering
- player fandom
- "누가 이김"
- moderation / stream logistics

This label can co-occur with others if a message contains both phatic and AI-relevant content.

## Optional Secondary Labels

### U6. Translation Uptake

Use when the audience repeats or responds to an explanatory translation move, especially after commentary like "what this means is..."

Examples:
- paraphrasing the commentator's explanation
- reformulating why the move is good/bad in plain language

Do **not** use `U6` merely because the message asks a short follow-up question in an AI-framed window. Reserve it for cases where the audience is clearly taking up the explanatory or interpretive move itself.

### U7. Human--Machine Contrast

Use when the message explicitly contrasts human playability with machine evaluation.

Examples:
- "사람은 못 둔다"
- "AI는 보는데 인간은 어렵다"

Because chat messages are typically brief, only use `U7` when the human-versus-machine contrast is overt rather than merely implied by context.

## Decision Rules

1. Use `U1` whenever the audience clearly takes up an AI-facing lexical object.
2. Contextual `U1` is allowed only when the immediately preceding commentary provides a clearly AI-facing frame and the chat message still preserves that frame through an inherited metric, interface, or probability-style judgment.
3. If the AI-facing object has dropped out and the remaining message is mostly player praise, broad board evaluation, or generic game reaction, prefer `U5` over `U1`.
4. Use `U2` and `U3` only when the stance is clear.
5. In most cases, `U2` implies `U1` as well, because deference normally presupposes uptake of an AI-facing object. If you assign `U2`, you should usually also assign `U1`.
6. `U3` should be used only when the object of challenge is the AI-facing metric, graph, recommendation, or machine judgment itself.
7. Use `U4` only when the message comments on the commentator's authority or competence.
8. Use `U5` liberally for pure chat noise, greetings, cheers, and player talk.
9. For final analysis, fill every reviewed `U1`-`U7` cell with explicit `0` or `1` rather than leaving blanks.
10. If the message is too ambiguous, leave a note rather than overcoding.

## Coding Goal

The main analytic questions are:

1. Do AI-salient commentary windows produce more `U1` than matched non-AI windows?
2. Do some event types produce more `U2` or `U3`?
3. Does audience uptake target the AI itself, the commentator, or both?
