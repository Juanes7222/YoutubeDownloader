# Phase 9: Recording Recovery and Comparison

December 14, 2026 · [Comparison of 325 requests](comparison.csv) · [Metrics and row changes](metrics.json) · [Corrected titles](adjusted_titles.csv) · [Marcos Witt case](marcos_witt.csv)

The same 95 catalogue-reference requests and 230 original phase 8 requests were repeated, including the 12 later resolved. Titles and candidates from the initial test were retained to isolate code changes. New results are compared with [phase 8 records](../phase_8/REPORT.md).

| Test | Candidates | Reference present | In top 20 eligible | In top 4 |
| --- | ---: | ---: | ---: | ---: |
| Phase 8 | 13,175 | 93/95 | 79/95 | 77/95 |
| Phase 9, same input | 13,175 | 93/95 | 90/95 | 88/95 |
| Phase 9, expanded catalogue | 13,210 | 95/95 | 94/95 | 93/95 |

New title interpretation recovered 11 of 14 references previously excluded by filters. Catalogue data recovered two guest credits and added two missing references. One reference remains filtered and another ranks fifth.

| Method | Test | Exact ID | Other ID | Review | Exact among selected |
| --- | --- | ---: | ---: | ---: | ---: |
| Heuristic | Phase 8 | 49 | 35 | 11 | 58.3% |
| Heuristic | Phase 9, same candidates | 49 | 35 | 11 | 58.3% |
| Heuristic | Phase 9, with catalogue | 52 | 33 | 10 | 61.2% |
| Decider | Phase 8 | 43 | 22 | 30 | 66.2% |
| Decider | Phase 9, same candidates | 45 | 17 | 33 | 72.6% |
| Decider | Phase 9, with catalogue | 50 | 11 | 34 | 82.0% |
| Kev | Phase 8 | 46 | 22 | 27 | 67.6% |
| Kev | Phase 9, same candidates | 46 | 17 | 32 | 73.0% |
| Kev | Phase 9, with catalogue | 51 | 11 | 33 | 82.3% |

Exact ID is the catalogue reference. Another video may contain the same audio. The final column uses automatic choices only; total correct denominator is always 95. The sample was used to develop these changes, and the expanded index shares data with the reference catalogue. It is a known-case regression test and may overestimate performance on new artists.

With unchanged candidates, Decider improved rows 90 and 753 (“Alguien” and “Amanece”). Kev kept its 46 exact matches and sent five more choices to review. With the catalogue expansion, Decider gained seven exact IDs over phase 8 and Kev gained five; neither lost a prior match. Both got “Samuel” right with full credit. The heuristic had 52 exact IDs, one more than Kev, and selected 33 other IDs. Differences are too small to change the default provider. Choices were stable after reversing input order.

## Downloader changes

- Remove quotes, trailing labels, and descriptions such as “Official Video” during title comparison while preserving original text for version checks. This recovered “Amanece,” “Salmo 5,” and “Hombres de Dios.”
- Separate credits such as “Artist ft. Guest - Song” from work title. A missing guest may be filled from the same catalogue publication when base title, performer, and duration within five seconds match. Keep visible video title and check album and artist-ID conflicts.
- Distinguish an album field on a single video from a full album. The exception requires an independent matching title and is limited to 12 minutes. Explicit full-album warnings remain vetoes. A slash between title and artist is allowed; if it separates two works, do not choose the medley for a single-song request.
- The local index can suggest a query rewrite when title words appear in a different order or a sufficiently long unique prefix is abbreviated. Prefixes are for search and review only. Keep edition numbers and user restrictions. Keep at most two refinement queries and avoid reusing searches from the prior version.
- Local alternatives for a strong match must share title, album, and compatible duration. Keep ID-based result fusion and avoid voting twice for one catalogue.

## Observed limits

“Ilumina” (789) has a 227-second reference video while the index says 326 seconds. Its title includes the year and repeats the work name; the weak-title rejection remains. “Más Que Un Anhelo” (849) ranks fifth among several releases. Compare recordings before preferring a specific ID.

Of 230 initially pending requests, 25 reached model inference. Decider proposed seven videos and Kev twelve. Query rewriting recovered names such as “Aunque a Veces” and “Tú Eres Rey - En Vivo,” but keeping the original request still limits selection. User preferences and the music list remain intact. In a control using corrected requests, both models chose all three documented IDs. For “De Gloria en Gloria,” both chose `E_ryat31qT8` in historical search and with Portuguese, remaster, and instrumental options added.

## Method and reproduction

Local Decider 4B v2 and Kev 4B v1.0 ran on CUDA with installed weights. Kev used the same compatible phase 8 setup, with `KEV_FUSED`, `KEV_CUDA_GRAPHS`, and `KEV_PREFIX_CACHE` disabled. Additional searches used public music metadata only. Jev and audio downloads were not used.

The first experiment used the [original manifest](../phase_8/candidates.json.gz) in normal and reverse order without answer reuse. Request IDs, manifest SHA-256, and preselection lists were checked. After discovering that a slash can separate artist and title, rows 912 and 1107 were rerun with Decider in both orders; Kev and heuristic already used the correction. The incremental test retained all candidates and added results from six real query rewrites and the local index: 35 candidates were added and 26 groups changed. Only those 26 were rerun with all three methods; the other 299 requests keep phase 9 results. A fresh search can return a different order or omit previous candidates. Twelve reviewed requests and the four-version Marcos Witt control were rerun separately and excluded from main totals.

Rebuild CSV and metrics offline from saved [local results](results.json.gz):

```powershell
.venv/Scripts/python.exe -m tools.phase9_results song_audit/phase_9
```

For a new run, create an empty output folder and repeat with `heuristic`, `decider`, and `kev`; start the relevant local server on port 8010 for Decider or 8009 for Kev, or pass `--port`.

```powershell
$py = ".venv/Scripts/python.exe"
$provider = "decider"
$out = ".pytest_cache/replay9"
New-Item -ItemType Directory -Path $out -Force | Out-Null
& $py -m tools.phase8_manifest song_audit/phase_8 --adjusted "$out/adjustments.json"
& $py -m tools.benchmark_recordings "$out/phase9-$provider.json" --provider $provider --frozen song_audit/phase_8/candidates.json.gz
& $py -m tools.benchmark_recordings "$out/catalog9-$provider.json" --provider $provider --frozen song_audit/phase_9/expanded_candidates.json.gz
```
