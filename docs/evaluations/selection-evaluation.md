# Recording Selection Evaluation

December 12, 2026 · [Earlier audit](selection-review.md) · [Regression cases](../../tests/selection_cases.json)

**Marcos Witt, “De Gloria En Gloria.”** With candidates in either order, the selector chose the [*Tú y Yo* publication](https://www.youtube.com/watch?v=E_ryat31qT8) without pinning a winner. Given only the [reported download](https://www.youtube.com/watch?v=0O2XfbxNIPc), it abstained because its Spanish title appears only as an alias. Integration also surfaced an instrumental with the exact title (`weT0GESfRbk`); album checks now detect that case.

The [project rule](../../selection-rules.json) keeps the user’s rejection for this request. Earlier tests also work without loading it. This evaluation treated both the *Tú y Yo* live edition and its remaster (`4iUEq3VOHos`) as acceptable, preferring the live release. Vocal attribution and desired edition still need listening confirmation. Hashes of all 11 MP3s matched history after the tests.

## Results from two searches

The first search gathered 483 YouTube and YouTube Music candidates for 11 requests. Selection was repeated with each list reversed using local Decider 2B v11 on GPU. Only three requests passed pre-model filters. A second search returned 482 candidates and was tested through the CLI with heuristic `--dry-run`, after adjusting remaster penalties, uncertain credits, and tie-breaking. The lists differ, so the table cannot attribute differences to the model.

| Artist | Song | Decider 2B integration | Final CLI run |
| --- | --- | --- | --- |
| Marcos Witt | De Gloria En Gloria | [E_ryat31qT8](https://www.youtube.com/watch?v=E_ryat31qT8) | E_ryat31qT8 |
| Marcos Witt | Majestuoso Poderoso | [JNsrGoMZLq4](https://www.youtube.com/watch?v=JNsrGoMZLq4) | JNsrGoMZLq4 |
| Los Hijos del Rey | Oh Fuego Ven | [_l31mefbaYs](https://www.youtube.com/watch?v=_l31mefbaYs) | _l31mefbaYs |
| Los Hijos del Rey | Vámonos Hermanos | Review | [6CxQk_jCF60](https://www.youtube.com/watch?v=6CxQk_jCF60) |
| José Luis Reyes | Alza Tu Voz | Review | Review |
| José Luis Reyes | Cuán Grande | Review | Review |
| José Luis Reyes | Solo Dios | Review | Review |
| José Luis Reyes | Mi Esperanza | Review | Review |
| Juan Carlos Alvarado | El Shaddai | Review | Review |
| Juan Carlos Alvarado | Fuego | Review | Review |
| Juan Carlos Alvarado | Mi Todo Eres Tú | Review | Review |

“Review” means the selector abstained. Simulation creates neither a download nor a review task. Before these changes, “Alza Tus Ojos” could be selected for “Alza Tu Voz,” and a medley for “El Shaddai.” In isolated tests none of the 11 historical records passed automatically. `previous_filter_reason` stores the first rejection reason found in historical metadata. Only the Marcos Witt case has a user correction and reference recordings. The other ten are based on metadata signals. Links are candidates waiting to be heard. One labeled request cannot estimate general accuracy.

## Changes and measurements

- **Search.** The coordinator distributes queries without blocking a thread while waiting on the same group. Positions are kept and results are fused by platform and ID using Reciprocal Rank Fusion. In three disjoint lists of ten results with a cap of twenty, distribution changed from 10/10/0 to 7/7/6. Simulated lists tested k values 10, 30, and 60; 30 is provisional.
- **Selection.** Main title, distinctive words, credits, album, and version are compared. Vetoes also apply to replacement searches. On 77 adversarial pairs from 1,905 titles, exact title won 77 times, versus 5 before. The test places the long title first and holds channel and duration equal.
- **Cost of caution.** Of 70 historically fingerprint-confirmed downloads, 67 still passed the filter. Three need more review: Alejandro Alonso’s “Salmo 61,” Danny Berríos’ “Mi Cristo Vive,” and Jorge Lozano’s “Verdadero Adorador” track version. This measures retention in historical metadata without re-identifying audio.
- **Model.** Contract v4 asks about title and performer, adds language and version questions when signals warrant them, and compares close finalists with an abstention option. Four candidates need 8–17 questions per run, down from 29. Veto policies were tested with simulated Kev, Jev, and Decider responses. Real inference used Decider 2B; the GPU run was not repeated after the latest changes.
- **Audio.** Optional Whisper Base detection on two vocal clips agreed on Spanish for “El Shaddai” and “Oh Fuego Ven” and abstained on the other nine. For “De Gloria En Gloria,” only one clip indicated Portuguese (0.942). This does not identify the singer.
- **Performance.** An 11-request simulation took 51.02 s with an empty cache and 1.25 s on repeat. In 200 local rankings of 40 candidates, median was 1.01 ms and p95 1.86 ms. Additional analysis raised CPU time from 0.24 to 0.38 ms median. Python and RapidFuzz were retained because this is small compared with search.
- **Validation.** 809 tests passed, including 39 recording-selection tests. Regression tests do not need the library recordings. Ruff and mypy completed without errors.

## Repeat the tests

From the project root in PowerShell, the first two commands do not query YouTube. The third requests metadata and saves the candidate list; the fourth reuses that capture without searching again. Live results may change.

```powershell
.venv\Scripts\python.exe -X utf8 -m pytest -q
.venv\Scripts\python.exe -X utf8 -m tools.audit_selection
.venv\Scripts\python.exe -X utf8 -m tools.replay_selection --capture candidates.json
.venv\Scripts\python.exe -X utf8 -m tools.replay_selection --input candidates.json --reverse
```

To repeat with a local Decider server, add `--decider-url http://127.0.0.1:8010` to the last command. The evaluation tool uses rules only when `--selection-rules selection-rules.json` is specified. The download CLI reads that file from the working directory by default. To compare fusion, change `--rrf-k` when capturing new results. The CLI’s optional `--decision-calibration-log decisions.jsonl` lets selections be reviewed by ID.

## Optional training

Logistic-regression training and calibration were checked with synthetic data. No weights trained from history were activated. A download alone is not a correct-result label.

1. Copy a capture to `labels.json`. For each reviewed request, add `expected` with all acceptable IDs. Use `[]` if none is acceptable; omit the field when unknown.
2. Set `split` to `train`, `calibrate`, or `test`. Keep each artist in one partition. Each partition needs positive and negative examples that pass filters.
3. Install the optional dependency, train, and inspect Brier score and calibration curve before using weights.

```powershell
.venv\Scripts\python.exe -m pip install ".[training]"
.venv\Scripts\python.exe -m tools.train_selection labels.json ranker.json
.venv\Scripts\ytdl.exe --selection-ranker ranker.json --file song.json --dry-run
```

Independent labels are still needed to compare the trained model with the heuristic at equal automatic-selection coverage. Review label count alongside recall at 4 and 20, top-one accuracy, false-accept rate, and the share sent for review.
