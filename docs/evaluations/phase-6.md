# Phase 6: Search, Recording Selection, and Review

December 13, 2026 · [Terminal guide](../terminal-dashboard.md) · [Regression tests](../../tests/test_phase6.py)

## What the terminal shows

**Decision** shows how many candidates were considered, the strongest supporting signals, the closest runner-up by score, and common rejection reasons. In a simulation, **Proposed ID** may still require verification. Press `C` to compare credits, edition, and available model answers.

History stores why a second search ran, its extra queries, new candidate count, and a decision summary. Older downloads show only evidence retained when they ran.

## Engine changes

- When the first search is uncertain, run up to two additional YouTube queries based on the observed issue: album reference, alternate-title match, ambiguous credit, or wrong version. Avoid duplicate queries and combine appearances of the same video with RRF.
- Conflicting structured credits for the same ID require review. User rules can pin a recording and retain rejections.
- An edition outside the reference album needs evidence that it is the same recording. If a reference recording ID exists but the candidate lacks one, require fingerprint confirmation. Explicit album rules remain binding.
- Distinguish remasters, live and acoustic versions, re-recordings, tracks, mixes, excerpts, medleys, and covers. A concert can be the original edition. Compare credits, title, duration, and album as well as remaster metadata. Metadata alone cannot prove historical first release.
- Active review considers disagreements, conflicting fingerprints, and duplicates. For pending requests from the same artist and channel, it estimates how much a human response could reduce channel uncertainty, using a beta prior of 1 and 1. This estimate only orders the queue. Automatic alerts are not training labels.

## Local audit

```powershell
ytdl --audit-library --output ./downloads
ytdl --file song.json --output ./downloads --tui --review --active-review
```

The first command reads `.download_state.json` and configured rules, then writes or updates `selection_audit.json` in the output folder. It checks paths, titles, decisions, and saved IDs. It looks for distinct requests sharing a publication ID or recorded MD5. It does not recalculate fingerprints, listen to audio, or modify library files. A duplicate is a review clue, not a deletion instruction.

The terminal queue recalculates findings and shows those related to the open list. A song with a confirmed fingerprint can still appear if an independent conflict exists. Human approval is honored while it refers to the same media. This flow was checked using temporary files.

## Local model results

[Full comparison](results/phase-6-results.json) · [New searches](results/phase-6-search-results.json)

The same frozen manifest of 205 requests from phase 3 was reused. The 194 controls included 87 requests with the expected album, 87 with another edition presented alone, and 20 identity, language, and version cases. A correct result includes either choosing an allowed option or abstaining when none is valid.

| Engine | Previous correct | Current correct | Wrong-album accepts, before → after | Control questions, before → after |
| --- | ---: | ---: | ---: | ---: |
| Heuristic | 98/194 | 185/194 | 87 → 0 | 0 → 0 |
| Local Decider | 110/194 | 194/194 | 84 → 0 | 437 → 254 |
| Local Kev | 107/194 | 194/194 | 87 → 0 | 437 → 254 |

All three engines retained the 87 expected-album positives. The pre-filter accounts for the higher correct count. Each model received 183 fewer control questions (41.9%). Reversing candidate order in 15 multi-candidate cases did not change a selection. Model baselines came from saved phase 3 runs; the heuristic baseline was measured before this change.

The other 11 requests are historical captures. Only “De Gloria en Gloria” has labeled acceptable options. Both models chose the same publication for that song and proposed “Majestuoso Poderoso,” which still needs human validation. They abstained on the other nine. Control results therefore do not estimate accuracy across the full library.

### Second check with new searches

Public metadata was retrieved and frozen identically for both models. Repeating each evaluation in reverse order did not change decisions.

| Request | Candidates | Eligible | Result |
| --- | ---: | ---: | --- |
| Marcos Witt · De Gloria en Gloria | 32 | 5 | Both chose [E_ryat31qT8](https://www.youtube.com/watch?v=E_ryat31qT8), using 16 questions each. The Portuguese version matched only through its alternate title. |
| José Luis Reyes · Cuán Grande | 44 | 0 | The second round added 11 candidates. None passed identity filters, so no model questions were sent. |

Network result counts can change. The second request remains unresolved; lack of a match does not prove the song does not exist. Only local Decider and Kev on the GPU were used. This evaluated metadata without downloading audio or changing lists.

## Reproduce the evaluation

The catalogues, captures, and local index from [phase 3](phase-3-learning.md) can prepare a manifest. For exact comparisons, keep the same input and its previous results. The tool checks manifest SHA-256 and request, label, and group-size alignment.

```powershell
python -m pytest -q
python -m tools.phase3_manifest .pytest_cache/live.json .pytest_cache/library artist-index.local.json cases.json
python -m tools.benchmark_recordings heuristic.json --frozen cases.json --provider heuristic
python -m tools.benchmark_recordings decider.json --frozen cases.json --provider decider
python -m tools.benchmark_recordings kev.json --frozen cases.json --provider kev
python -m tools.compare_selection comparison.json heuristic.json decider.json kev.json
```

The last two evaluations need their local model servers. Pass `--port` for a different port. Summary JSON includes the manifest ID and omits full provider responses. Full local run files are in `.pytest_cache`, which can be cleaned between runs.
