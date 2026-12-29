# Phase 3: Recovery, Learning, and Evaluation

December 13, 2026 · [Measurements](results/phase-3-results.json) · [Experimental weights](models/ranker.duration.experimental.json) · [Tests](../../tests/test_phase3.py)

## Active changes

- Search combines query, source, and second-round ranks **before final truncation** with Reciprocal Rank Fusion. Equivalent query families contribute their best position per source. Keep top results from each query and catalogue entries, then distribute the rest of the budget by global score. The cache key changed to avoid reusing already-truncated results.
- The local index has **8,493 entries from 153 artists**. Ambiguous artist identities and 26 IDs listed under different titles on one album were excluded. Word frequency is calculated over distinct artist titles. If the catalogue is missing, use batch repertoire and ultimately available candidates.
- When ordinary search lacks a strong match, try to recover the track from the index. Title must match the request and the indexed artist must be a lead performer. Version, duration, and correction filters remain in effect. `--deep-search` can complete the lookup through YouTube Music.
- The CLI looks for `artist-index.local.json` in the working directory. Generated files stay out of Git. Use `--artist-index` to choose another index or `--no-artist-index` to disable it. This is a local copy of saved catalogues and may become stale.
- Each manual acceptance or rejection in `--review` is recorded in `selection-rules.json` history, even without JSONL logging. Decisions apply to artist, song, platform, and ID. If an accepted YouTube video disappears from results, search can recover its metadata by ID. Corrections remain when audio changes. Back up the rules file.

## Index recovery

The expected ID was deliberately removed from the initial search for 965 test requests, while the requested album remained in the local catalogue. Search recovered all 965 IDs; **964 ranked first** and one 39-second track was excluded by the 60-second minimum. This tests recovery when the catalogue contains the answer and the album is known. Labels come from that same catalogue and do not generalize to open search.

Across **11 historical searches with 483 candidates**, three requests still reached the model. Both selectors chose [Marcos Witt’s “De Gloria en Gloria”](https://www.youtube.com/watch?v=E_ryat31qT8) and “Majestuoso Poderoso.” The other nine remain under review. Evidence was insufficient to treat “Alza Tus Ojos” as “Alza Tu Voz,” a medley as “El Shaddai,” or a full concert as “Fuego.” Only the Marcos Witt choice had reference IDs. The historical capture was already truncated, so pre-truncation fusion was checked separately with controlled lists.

## Classifier comparison

The experiment used **1,826 metadata-built requests from real album listings**, splitting artists between training (769 requests, 20 artists), calibration (92, 10), and test (965, 10). Each list contains releases matching title and performer. The algorithm receives a reference duration but not the target album. A deterministic deviation up to three seconds simulates differences between sources. The filter excluded a valid answer in 14 requests. The same 951 remaining lists were compared by top rank before model decision.

| Method | Correct top result | Share | Candidate Brier score |
| --- | ---: | ---: | ---: |
| Heuristic | 703/951 | 73.92% | — |
| Logistic regression | 723/951 | 76.03% | 0.15352 |
| LightGBM | 749/951 | 78.76% | 0.13736 |
| XGBoost | 749/951 | 78.76% | 0.13743 |

Lower Brier means lower mean squared probability error. Each model was calibrated separately. A duration-proximity feature preserves differences previously lost by grouping all deviations up to four seconds.

| Test reference duration | Heuristic | Regression with same weights |
| --- | ---: | ---: |
| Exact, from same catalogue | 676 | 902 |
| Deviation up to 3 s | 703 | 723 |
| Deviation up to 10 s | 627 | 604 |
| No duration | 447 | 447 |

Exact duration is an unusually strong signal because it comes from the same record as the label. As error grows, regression loses 23 correct results to the heuristic. **Learned weights are disabled by default.** Try regression with `--selection-ranker docs/evaluations/models/ranker.duration.experimental.json`. Tree models were also evaluated. Independent user corrections and external duration references are still needed.

## Local Decider and Kev

`Mapika/decider-4b@v2` and `jaredpalmer/kev-4b@v1.0` ran on GPU with the same 205-case manifest. Reversing the 15 multi-candidate lists yielded 220 selector runs per provider. Each provider received 204 inference requests and 539 questions. Manifest SHA-256 and evaluated candidate IDs were checked. A later cleanup of 26 IDs changed five repertoire lists but not candidates, scores, or labels in local model tests.

Both selectors got all **20 identity, version, credit, and abstention controls** correct. Reversing list order changed no choice. Jev was not used and no audio was downloaded or played.

### Calibration for edition identification

One candidate at a time was shown, alternating between the reference album and another album by the same song and artist. The reference was advisory; an explicit user album rule already requires a match. A logistic curve was fit per model with 76 examples and evaluated on 98 examples from ten other artists (49 positives and 49 negatives). The simulated policy required calibrated probability of at least 0.50 in addition to prior filters.

| Provider | Incorrect editions accepted before → after | Correct retained | Brier before → calibrated |
| --- | ---: | ---: | ---: |
| Decider | 46 → 0 | 49/49 | 0.27330 → 0.00392 |
| Kev | 49 → 0 | 49/49 | 0.25293 → 0.00380 |

Album already affects scoring and defines this balanced experiment’s label, so results measure this specific task. **These coefficients are not used for normal downloads.** This test cannot estimate whether a person accepts a cover, adaptation, or recording with incomplete credits.

### Learning from human review

The current file has one historical rejection without the original decision attributes, so there are zero complete human samples for reliable training. The training flow was checked with synthetic data in a temporary directory. Real training needs positive and negative labels in artist-disjoint partitions. It keeps the latest decision for each request and recording. Other candidates are not assumed negative, and an automatic download is not a positive label.

With enough reviews, `tools.train_selection --feedback` trains the classifier and `tools.acceptance --feedback` calibrates human acceptance by provider, model, and question version. The CLI reports `acceptance_probability` only with compatible human calibration. It does not change vetoes. Historical `decision_probability` remains the selector score; `calibrated_probability` is the optional candidate-classifier score.

## Reproduction

Training tools use the optional `comparison` extra. Commands use local capture and catalogues from the prior phase. Run both inference servers in turn; pass `--port` for non-default ports. Keep the same input file between runs for exact comparisons.

```powershell
python -m tools.artist_index .pytest_cache/library artist-index.local.json
python -m tools.recovery_trial .pytest_cache/library artist-index.local.json recovery.json
python -m tools.catalog_experiment .pytest_cache/library docs/evaluations/models/ranker.duration.experimental.json --jitter
python -m tools.phase3_manifest .pytest_cache/live.json .pytest_cache/library artist-index.local.json cases.json
python -m tools.benchmark_recordings decider.json --frozen cases.json --provider decider
python -m tools.benchmark_recordings kev.json --frozen cases.json --provider kev
python -m tools.acceptance comparison.json --benchmarks decider.json kev.json
python -m pytest -q
```

For human history, replace the model ID with the one shown in reviews for the selected provider.

```powershell
python -m tools.train_selection selection-rules.json human.json --feedback
python -m tools.acceptance acceptance.json --feedback selection-rules.json --provider decider --model decider-4b-v2
```

The original report recorded 885 passing tests. Ruff and mypy found no errors in reviewed modules. Test servers were stopped; the audio library, song lists, and existing corrections were kept.
