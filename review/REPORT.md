# Final team review

The team reviewed 30 saved answers from the same ten matched test questions: ten answers per chunking method. We used the questions, all released references and the exact packed passages supplied to the reader. Kevin's and Miky's supplied rating sheets match the earlier agreed final judgments on every item. We retained these sheets unchanged and exported a single final table with the agreed reasons.

This was a joint team review after earlier ratings and method labels had been seen. It differs from the proposal's independent blind-review plan. Identical rating sheets record the same agreed decisions; they do not establish independent inter-rater agreement. No new independent review or adjudication is claimed.

## Stable rules

1. Correctness is 1 when an answer supplies the essential information in at least one complete released reference. Accept accurate paraphrases and ignore harmless formatting and capitalization.
2. Give correctness 0 for a broad topic, repeated question or missing identifying detail. A substantive task description matching a complete reference can be sufficient.
3. Lists need their essential components. A supported but incomplete list receives correctness 0; flag it as partial.
4. Additional material assertions must be justified. Training from another system's alignments does not establish independent verification of those alignments.
5. Resolve ambiguous wording using the paper-specific references. The versification case asks for the line-ending ratio. The alignment case accepts the reference descriptions of ART or KL-divergence training without treating them as proof of correctness.
6. An abstention is reference-correct if a released reference says Unanswerable. Score its support separately as 0 if the actual passages explicitly contain an answer, and flag the annotation conflict.
7. Exclude the whole matched question from correctness when all substantive numerical references lack the requested values because of unresolved placeholders. This affects items 8, 14 and 21, which are marked `NA` for every method. Keep support ratings and all original automatic F1 scores.
8. Support is 1 when all material answer claims follow from that answer's supplied passages, allowing paraphrases and simple inferences. An answer can be supported yet fail correctness. Do not fill gaps using another method's passages or outside knowledge.

These rules were finalized after inspection of earlier examples, so the exclusion is post hoc. They are unchanged from the agreed final rubric used for the supplied ratings.

## Results

| Method | Reference-correct | Passage-supported | Correct and supported |
|---|---:|---:|---:|
| Fixed-size | 6/9 | 8/10 | 5/9 |
| Semantic | 3/9 | 7/10 | 2/9 |
| Agentic | 6/9 | 8/10 | 6/9 |
| Total | 15/27 | 23/30 | 13/27 |

Nine assessable answers were supported but did not answer the question adequately. Two abstentions matched an Unanswerable reference despite explicit numerical answers in their passages. Items 8, 14 and 21 belong to one matched question with unresolved numerical placeholders; its three answers remain in the support denominator.

These counts illustrate error types. Nine assessable questions per method are too few to establish a reliable ranking, and the review does not replace the 150-question automatic comparison. The controls and this review suggest reader limitations; they do not prove that the reader causes most test errors.

## Files and reproduction

- `ratings_Kevin.csv` and `ratings_Miky.csv`: original supplied rating sheets.
- `review_sheet.csv` and `review_key.csv`: original items and method mapping.
- `final_team_ratings.csv`: agreed ratings, IDs, method mapping and reasons.
- `final_team_summary.csv`: summary calculated from those ratings.

Run `python3 scripts/reproduce_results.py` from the repository root to verify and regenerate the summary in `reproduced/team_review_summary.csv`. Correctness uses 27 assessable answers; support uses all 30. The original notebook's 0/1-only condition skipped review export because `NA` was not supported. This offline exporter handles the approved exclusion explicitly, without changing the original notebook or inventing independent agreement.

## Paragraph for the final report

We jointly reviewed 30 saved answers from ten matched test questions using fixed rules for reference correctness and support from the supplied passages. One question was excluded from correctness for every method because its numerical references contained unresolved placeholders, leaving nine assessable questions per method. Correctness was 6/9 for fixed-size, 3/9 for semantic and 6/9 for agentic chunking; passage support was 8/10, 7/10 and 8/10. Nine assessable answers were supported but did not answer the question adequately. The review followed exposure to earlier ratings and method labels and was joint rather than independently blinded, so we report descriptive counts without inter-rater agreement.
