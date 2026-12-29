# Choosing the Correct Recording

> Earlier audit. See [current recording-selection behavior](selection-status.md) and [later evaluation results](selection-evaluation.md) for the current implementation and the evidence recorded after this audit.

Review of `537b19a` · December 12, 2026 · [Reproducible diagnostic](../../tools/audit_selection.py)

**Priority:** separate the musical work, performer, and requested edition. Channel popularity and history should only rank compatible recordings. When evidence indicates another version and no reliable alternative is available, leave the request for review. This is the preference inferred from the Marcos Witt correction.

## Real case: Marcos Witt, “De Gloria En Gloria”

The MP3’s BLAKE2b hash matches its local record. Source metadata contains ID `0O2XfbxNIPc`, album *Você e Eu*, and duration 234.17 s. Filename and artist field show the requested values, but cannot verify the audio itself.

- [Downloaded publication](https://www.youtube.com/watch?v=0O2XfbxNIPc) is titled “De Glória em Glória (De Gloria en Gloria).” CanZion credits Marcos Witt on YouTube. [Apple Music catalogues *Você E Eu – Ao Vivo*](https://music.apple.com/us/album/voc%C3%AA-e-eu-ao-vivo/17399258) under Adhemar de Campos, which conflicts with the YouTube credit. The voice was not independently identified.
- [1991 *Tú y Yo* publication](https://www.youtube.com/watch?v=E_ryat31qT8) has the Spanish title and matches the song block in [song.json](../../song.json#L201). It is the candidate to use as reference. [*Instrumento de Adoración III*](https://music.apple.com/us/song/1584410334) also has a recording by this name. If a specific edition matters, album or ID should be optional request data.
- The record shows 29 ranked candidates, method `decider`, two runs, 216 heuristic points (140 match, 25 channel, 51 prior trust), no failed gate, no review, and no AcoustID match. It used the old `identity` question; current code separates `song` and `artist`. History stores only the winner, so it is unknown whether the Spanish edition competed or its rank.

**Current reproduction.** Channel, source, and duration were held equal with no history bonus. The requested title appears in full in parentheses, so `token_set_ratio` gives both candidates 100 and the heuristic gives both 165. Input order chooses the winner. Whole-string similarity is 65.5 versus 100.

| Candidate order | Current heuristic | Audit prototype |
| --- | --- | --- |
| Portuguese, Spanish | Portuguese | Spanish |
| Spanish, Portuguese | Spanish | Spanish |
| Portuguese only | Portuguese | Review |

The prototype detects a parenthetical subtitle identical to the request alongside a different main title. That is an ambiguity signal; a legitimate alias can look the same. In production, check language, credits, and album before deciding. Apply checks to the winner, replacements, and fallback after model failure. Save user rejection by **request and video**, with a way to correct it. The same video may be valid for the Portuguese edition request.

## Fixes by priority

| Priority | Verified finding | Change and acceptance test |
| --- | --- | --- |
| 1 | [Nested search](../../ytdl_core/search.py#L588): one task sends variants to the same thread pool and waits. With one worker and uncached simulated sources, the test exceeded 5 s; with two it finished. The [batch](../../ytdl_core/core.py#L657) shares the pool. | Coordinator should submit individual queries; no pool task should wait for work in the same pool. Test two songs, one search worker, offline, with timeout. |
| 1 | [Duplicates](../../ytdl_core/search.py#L485): ID position is stored before duplicate signature removal. With equal title, channel, and duration, A–B–B raises `IndexError`; A–B–C–B adds the vote to C. | Index only inserted rows. Merge by platform and ID, grouping YouTube and YouTube Music by video ID. Keep distinct IDs as alternatives even with identical text. Count unique sources. |
| 1 | [Deterministic protection](../../ytdl_core/decision_questions.py#L483): “Barak Fans” is treated as an artist channel. With exact title and simulated 0.01 answers to all four gates, [vetoes are cleared](../../ytdl_core/jev.py#L365). | Require artist ID or validated channel ID. Keep original reasons. Performer, language, or version conflict must require a check or review even on an official channel. |
| 1 | [Fallback policy](../../ytdl_core/core.py#L1486): Kev and Jev can restore a vetoed row if it passes the heuristic minimum; Decider follows another policy. Marcos Witt was directly accepted. | Separate technical error, insufficient evidence, and explicit contradiction. On contradiction, broaden search or review. Test all three with each provider. |
| 2 | [Order truncation](../../ytdl_core/search.py#L305): three queries with ten distinct IDs and cap 20 yielded 10/10/0; canonical searches are appended later. | Reserve a slot per query and fuse before truncation. The third query’s first result must be eligible even if earlier lists fill the cap. |
| 2 | [Catalogue](../../ytdl_core/search.py#L400): one track from up to three albums is chosen by title similarity, labeled `itunes` even when from YouTube Music. [Reference data](../../ytdl_core/core.py#L1412) may still pass discarded MusicBrainz duration metadata. | Validate release, credits, and version before scoring. Keep true album, ID, year, and source. Propagate only validated fields. Check the [track list](../../ytdl_core/metadata.py#L426) for the same issue. |
| 2 | [Term filters](../../ytdl_core/scorer.py#L141): requesting “Remix” also disables rejection of “Karaoke.” [Cleanup](../../ytdl_core/utils.py#L175) reduces “With or Without You” to empty and “Left Behind” to “Le.” | Match requested categories. Detect credits only with valid separators and word boundaries. Always retain original text. |

## Search and scoring proposals

1. **Recover first.** Search in parallel by artist and exact title, catalogue, and known channel. On conflict, tie, or low coverage, expand using canonical title, album, and variants. Keep source, query, and rank for every result. Record network failures separately from empty results to avoid [caching errors for six hours](../../ytdl_core/search.py#L648).
2. **Fuse lists.** Compare round-robin allocation with [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). Sum `1 / (k + rank)` per list using one-based ranks. Test k=10, 30, and 60. Limit repeated votes from near-identical queries. Measure valid-recording presence in top 4 and top 20.
3. **Compare main title.** Separate credits, aliases, and version traits before normalization. For ties, use whole-string similarity and word coverage. Down-weight terms common in the artist’s repertoire. Do not automatically remove “live,” “track,” or “acoustic” when explicitly requested.
4. **Separate channel trust.** [ChannelTrust](../../ytdl_core/channels.py#L174) also learns from unconfirmed downloads. To avoid reinforcing mistakes, count confirmed outcomes and corrections by channel ID and artist. An initial experiment could use `(correct + 1) / (correct + incorrect + 2)` with confirmed labels only. Missing fingerprint is not an error.
5. **Verify by risk.** In history, 386/386 downloaded or verified entries meet the 70-point threshold that currently [skips fingerprints](../../ytdl_core/core.py#L1644) in automatic mode. Only 70 have confirmed fingerprints. This does not reveal which options were used or how many are wrong. Try a fingerprint when margin is small, edition is uncertain, or credits conflict. Keep the recording ID that [is currently discarded](../../ytdl_core/fingerprint.py#L243). If there is no match and conflict remains, try another candidate or review.

## Questions for the model

Keep separate song and performer questions. Update the [question contract](../../ytdl_core/decision_questions.py#L202) to ask about observable evidence. Send original title, main title, and alias separately, with credit source and any requested edition or language. A channel does not replace vocal credit. When data is missing, Python can omit a question or interpret an explicit insufficient-evidence option.
