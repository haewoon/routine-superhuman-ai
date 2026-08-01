# Release boundary

The paper's Ethical Considerations Statement commits to releasing code,
keyword rules, per-video metadata, and validation templates, but not raw
media, transcripts, chat text, or user identifiers. This file records how
that boundary is implemented here.

## Not released

- **Raw media.** No audio or video is redistributed. Broadcasts remain the
  property of their producers.
- **Transcripts.** Every released CSV has its sentence-text columns
  removed: `Text`, `sentence_text`, `PrevSentence`, `TargetSentence`,
  `NextSentence`, and the `context_ai_anchor` / `context_game_window`
  windows used by the context-anchored keyword rules.
- **Chat text and user identifiers.** The audience coding file keeps its
  labels and window structure but drops `message`, `author_name`, and
  `RepresentativeText`.
- **Free-form coder fields.** `Notes`, `rationale`, and `justification`
  columns are dropped, because coders sometimes quoted the coded sentence
  in them.

## Released

- Per-video metadata: video identifiers, channel, phase, view counts, and
  YouTube video titles. These are public properties of public videos.
- Boolean marker columns for every AI-salient sentence, which is what the
  composition analyses actually consume.
- Aggregate and derived tables, coding labels, and codebooks.

## How this is enforced

The build script drops the columns above by exact name, copying cells
verbatim with the `csv` module rather than through a dataframe round-trip
that would retype flag columns. It then audits every released CSV and JSON
for residual runs of Korean text. Video titles are exempt from that audit
as public metadata; anything else that trips it is treated as a leaked
transcript column and the build reports a failure rather than shipping.

## Reconstructing the text

Because video identifiers are released, anyone can retrieve the source
videos and regenerate transcripts with the pipeline described in the paper
(Whisper Base, then Kiwi for sentence segmentation). The released row order
and identifiers make it possible to rejoin such a reconstruction to the
labels here. This keeps the work verifiable without redistributing the
underlying speech.

## Quoted examples

Short illustrative quotations appear in the paper itself as analytic
examples, with Korean originals for commentator speech in the paper's
appendix. Viewer chat is quoted in English translation only, without
usernames.
