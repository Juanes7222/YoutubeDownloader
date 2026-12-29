# Recording Selection v5

December 12, 2026 · [Current selection behavior](selection-status.md) · [Case results](results/selection-v5-results.json) · [Regressions](../../tests/test_selection_gaps.py)

**Main result.** Kev 4B and Decider 4B selected [“De Gloria en Gloria” from *Tú y Yo*](https://www.youtube.com/watch?v=E_ryat31qT8) in both orders of the saved search. When given four distinct editions and no reference to distinguish them, both abstained. When *Tú y Yo (En Vivo)* was specified, both chose the expected publication.

## Changes

1. **Recording and performer.** Preserve Unicode aliases and requested guests. Compare titles, albums, duration, credits, roles, and available IDs. A secondary credit without enough evidence goes to review. Releases with the same title are no longer interchangeable merely because they share an artist. Between an edition and an unrequested remaster, prefer the first when artist ID, title, and base album match and duration differs by at most four seconds. Do not use this preference when recording IDs differ.
2. **Questions.** Version 5 distinguishes lead singer, duet, guest, author, and publisher. It asks about translation, aliases, bilingual performance, and edition when signals warrant it. Tie-break options include equivalent, neither, and insufficient information. Split answers without a majority do not authorize selection by position. Minimums of 0.50 for title and 0.75 to resolve a secondary credit are conservative and provisional. Four candidates still use 8–17 questions per run.
3. **AcoustID.** Check strong matches against artist, version, collaboration, and ID. An incompatible result with confidence equal to, above, or within 0.05 of the best compatible result triggers review; the margin is provisional. Carry the ID with results even when caching is disabled and check replacements too. Earlier verdicts have a new cache key. These tests used simulated responses.
4. **Search.** RRF accumulates votes across rounds by source and query family, keeping the best position for equivalent queries. Weight words by frequency in the artist’s batch titles, falling back to candidates when repertoire is unknown. New captures keep full lists before truncation for later fusion.
5. **Review and traceability.** Include searches without files and conflicts after positive fingerprints. Record human acceptance separately. Keep the channel attached to a correction if the file changes. Optional JSONL links selection, outcome, and correction with `decision_id`. Use the same file for download and review to record all three. Show points out of 100 and distinguish one-run stability from multi-run measurement.
6. **Performance.** Break out catalogue, recovery, ranking, inference, verification, and queue wait. In 200 warm rankings of 40 candidates, median was 1.025 ms and p95 1.602 ms. Keep Python.

## Tests with real models

Tests used an RTX 5060 Ti with local `jaredpalmer/kev-4b@v1.0` and `Mapika/decider-4b@v2` weights. The prior selector copy was compared with the current one. Servers listened on loopback. Jev was excluded at the user’s request. No inference requests went to hosted services.

| Scenario | Before, Kev | Before, Decider | Current, both |
| --- | --- | --- | --- |
| Saved “De Gloria en Gloria” search | Tú y Yo | Tú y Yo | Tú y Yo |
| Conflicting editions without reference | Changed between 234 s and 148 s when reversed | Chose Japanese album release | Review |
| Explicit *Tú y Yo (En Vivo)* album | Correct | Correct | Correct |
| Instrumental only | Review | Review | Review |
| Requested artist only a guest | Accepted | Accepted | Review |
| Two test publications with same recording ID | Changed publication | Changed publication | Same publication in both orders |

Both orders were run for 11 searches with 483 candidates and five controls. Guest and shared-ID cases were constructed. Application filters handled some cases before inference. With the new version, three searches and three controls per model/order reached the model; rules resolved the rest.

- **Original searches.** Both chose “De Gloria en Gloria” and “Majestuoso Poderoso,” and left nine for review. Kev also accepted “Oh Fuego Ven” before; its available credits were insufficient. Only the Marcos Witt request had reference IDs. These data cannot estimate general accuracy.
- **Known-positive retention.** One request from each of 40 artists had an album specified. Filtering left one candidate per artist. Both models retained all 40 in both orders. First-pass p95 was 341 ms for Kev and 281 ms for Decider, without network search or download. This checks retention of known positives only.
- **Order and titles.** All 24 orders of four publications with equal simulated answers ended in review without a reference. An explicit album kept the requested ID. Exact title won 77 adversarial pairs from 1,905 titles.
- **RRF.** Values 10, 30, and 60 produced the same three heuristic choices in the historical capture. Only one request had labeled IDs and the old capture was already truncated. Keep 30. Pre-truncation fusion tests use controlled lists.

## Training and calibration

The experiment built 1,831 requests from saved real album listings. Each case groups publications with the same title and performer. The label is the publication ID from the specified album. Shared IDs across albums and targets with multiple answers in one album are excluded. The algorithm receives reference-track duration. The evaluation measures retrieving the album’s publication, not voice or audio authenticity.

Artists were split into training (771 requests, 20 artists), calibration (92, 10), and test (968, 10), with independent logistic calibration. A valid answer passed filtering in 954 of 968 test requests; the other 14 count as retrieval failures and are excluded from equal-coverage ranking comparison.

| Method | Top-one correct | Candidate Brier score (lower is better) |
| --- | ---: | ---: |
| Heuristic | 679/954 | Not calibrated |
| Logistic regression | 680/954 | 0.16523 |
| LightGBM | 680/954 | 0.16533 |
| XGBoost | 680/954 | 0.16537 |

**Deployment decision.** Each learned method improves by only one case. The [experimental logistic weights](models/ranker.catalog.experimental.json) remain available through `--selection-ranker` and disabled by default. Catalogue labels and duration are unusually informative. Independent corrections from real searches, including covers, homonyms, and no-valid-answer cases, are needed before enabling them. The decision model’s score out of 100 remains a score; catalogue-classifier calibration cannot be transferred to it.

## Code verification and reproduction

The original report recorded 844 passing tests in 85.11 s, including 19 new regressions. Ruff passed on core, tools, and tests. Mypy passed on 53 files with Python 3.14. Local test servers were stopped; lists and music files were left intact.

From the project root in PowerShell. Historical capture and album listings are in the work cache. JSON reports retain results if the cache is cleared. New capture results may differ.

```powershell
.venv\Scripts\python.exe -X utf8 -m pytest -q
.venv\Scripts\python.exe -X utf8 -m tools.audit_selection_gaps
.venv\Scripts\python.exe -X utf8 -m tools.replay_selection --input .pytest_cache/live.json --sweep
.venv\Scripts\python.exe -X utf8 -m tools.benchmark_recordings .pytest_cache/live.json kev.json --provider kev
.venv\Scripts\python.exe -X utf8 -m tools.benchmark_recordings .pytest_cache/live.json decider.json --provider decider
.venv\Scripts\python.exe -X utf8 -m tools.catalog_experiment .pytest_cache/library docs/evaluations/models/ranker.catalog.experimental.json
```

Start the corresponding local model server before benchmarking; use `--port` for another port. Add `--catalog-directory .pytest_cache/library` to repeat the 40-artist check. The optional `comparison` extra is required for training experiments.
