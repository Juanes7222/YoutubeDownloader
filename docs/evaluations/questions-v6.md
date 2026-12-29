# Phase 2: Questions for Identifying a Recording

December 13, 2026 · [Case results](results/question-v6-results.json) · [Tests](../../tests/test_recording_questions.py) · [Phase 1](selection-v5.md)

**Decider and Kev chose Marcos Witt’s [“De Gloria en Gloria” from *Tú y Yo (En Vivo)*](https://www.youtube.com/watch?v=E_ryat31qT8)** when replaying the saved search in both orders. With incompatible editions and no data to distinguish them, both left the decision for review. When the album was specified, both chose the expected publication.

## Changes

The selector always asks about main title and artist role. For title matching, the model receives the title and aliases. To distinguish performer from composer or guest, it receives credits and channel. The [evidence extractor](../../ytdl_core/question_evidence.py) finds up to three relevant excerpts per question in the first 8,192 description characters and limits each note to 360 characters, allowing a credit after a long intro to be found.

The [v6 selector](../../ytdl_core/recording.py) adds questions based on available signals:

| Signal | Question |
| --- | --- |
| Different language or alternate title that may be an adaptation | Was the performance translated, only the title translated, or sung in two languages? |
| Instrumental, cover, or medley | Is the requested vocal performance of one song audible? A live recording may still be instrumental. |
| Reissue, remix, or new recording | Is this the same performance, a remaster, a different mix, or a re-recording? |
| Unusual duration or mention of an excerpt | Does the description identify a crop or a full recording? |

Explicit credit for a different lead singer blocks automatic selection. If the description indicates an unrequested adaptation or remix, an ambiguous answer can leave it under review. With a reference duration, a track **more than 25 seconds and more than 15% shorter** is sent for review unless a crop was requested. This conservative rule can reject a legitimate recording when the reference is from another edition.

For a close tie between two distinct finalists, the model receives both candidate orders in one additional request. A majority above 50% is required, and votes must agree after order correction, including repeats. Answers can indicate equivalence, neither, or insufficient information. Position cannot resolve disagreement or missing evidence. If the question budget excludes a distinct alternative with an equal or better heuristic score, request review unless there is already a supported preference for the original.

## Local model comparison

`Mapika/decider-4b@v2` and `jaredpalmer/kev-4b@v1.0` ran on a local GPU. Selector v5 and v6 were compared on the same **14 metadata-built cases**, one candidate each. Six positives included a translated alias, bilingual version, and remaster. Eight negatives included conflicting credits, a no-vocal track, live remix, adaptation, and short recordings.

| Model | Correct v5 → v6 | Incorrect accepts v5 → v6 | Positives retained in v6 |
| --- | ---: | ---: | ---: |
| Decider | 8 → 14 | 6 → 0 | 6/6 |
| Kev | 6 → 14 | 8 → 0 | 6/6 |

The complete selector, including rules, was measured. For example, Decider identified the adaptation as a translation. Kev was uncertain and the insufficient-evidence rule stopped selection. These cases informed question tuning, so they **do not estimate accuracy on new songs**.

Each model received 41 questions with v5 and 37 with v6 over 14 requests per pass. The 9.8% reduction applies only to these controls. The multi-edition case needed 19 questions. The theoretical maximum for four candidates increased from 17 to 26 to separate recording type and duration and check both orders. `--decision-questions` remains 32 per run by default.

## Additional v6 checks

- **11 saved searches, 483 candidates.** Three searches reached inference. Both selectors chose “De Gloria en Gloria” and “Majestuoso Poderoso.” Nine remained under review, including “Alza Tu Voz.” Only “De Gloria en Gloria” had reference IDs in the capture.
- **Five selection controls.** Both resolved all five as expected: edition conflict, explicit album, instrumental, guest artist, and two publications sharing a recording ID. Some cases were resolved by pre-model filters.
- **40 artists with specified albums.** Both retained all 40 expected IDs, with one candidate per artist after filtering. This measures retention of known positives.
- **Constructed tie.** Two candidates differed in year and two seconds of duration. Both models reported insufficient information in both orders, using four initial questions and two comparison questions.

Reversing lists did not change a selection. Saved metadata and constructed controls were used. No audio was listened to, downloaded, or replaced. Jev was not queried.

## Reproduction

With the selected local model server running, repeat independent controls from the project root. Default ports are 8010 for Decider and 8009 for Kev; `--port` changes them.

```powershell
.venv\Scripts\python.exe -X utf8 -m tools.benchmark_recordings decider-questions.json --questions --provider decider
.venv\Scripts\python.exe -X utf8 -m tools.benchmark_recordings kev-questions.json --questions --provider kev
.venv\Scripts\python.exe -X utf8 -m tools.benchmark_recordings kev-tie.json --tie --provider kev
.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_recording_questions.py
```

Historical search and album tests need the capture and local catalogue from [phase 1](selection-v5.md). These commands run current code; v5 measurements used an earlier selector copy. In result files, empty `expected_ids` means review was expected and `null` means no label was available. The listed figures summarize the initial pass; reversed-list choices are saved separately.
