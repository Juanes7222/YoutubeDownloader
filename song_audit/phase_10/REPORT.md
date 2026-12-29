# Phase 10: Finalist Comparison and Acoustic Fingerprints

December 14, 2026 · [59 new songs](comparison.csv) · [325 historical cases](historical_cases.csv) · [Metrics](metrics.json)

Decider recovered more exact IDs and selected more alternative publications. Kev retained a higher exact-match share among automatic choices on historical cases. The heuristic had the most exact matches on the new sample. Differences are small; configured providers remain unchanged.

## New songs

The [59 requests from 30 artists](new_requests.json) were fixed before changing decisions. Original-list titles and reviewed historical candidate titles/IDs were excluded. Up to two tracks per artist were selected, with unique title in repertoire and unique index ID, from albums represented in the reference set. Titles are new to the evaluation, performers are known. Ordering used SHA-256 of `F10:` plus ID, without observing model results first.

The capture contains [2,097 candidates](new_requests.json.gz), without answer cache, specified album, or expected IDs sent to models. All 59 references appeared in search and 55 ranked in the top four. These are catalogue references, not human certification of original editions.

| Selector | Exact ID | Other ID | Review | Exact among selected |
| --- | ---: | ---: | ---: | ---: |
| Heuristic · both phases | 54 | 5 | 0 | 91.5% |
| Decider · phase 9 | 51 | 4 | 4 | 92.7% |
| Decider · phase 10 | 53 | 5 | 1 | 91.4% |
| Kev · phase 9 | 52 | 4 | 3 | 92.9% |
| Kev · phase 10 | 51 | 4 | 4 | 92.7% |

Decider recovered Marco Barrientos’ “Un Corazón Limpio” and Jesús Adrián Romero’s “En La Azotea,” and changed “Cierro Mis Ojos” from review to another ID. Kev sent “Un Corazón Limpio” to review because it did not receive two compatible votes. Original labels were retained; the sample was not used to train classifiers.

## Historical references

The same 95 reference cases and 230 requests without initial labels were used, adding 26 phase 9 catalogue expansions. The main comparison uses only the 95 references. Tie-break rules were developed with these examples.

| Selector | Exact ID | Other ID | Review | Exact among selected |
| --- | ---: | ---: | ---: | ---: |
| Heuristic · both phases | 52 | 33 | 10 | 61.2% |
| Decider · phase 9 | 50 | 11 | 34 | 82.0% |
| Decider · phase 10 | 60 | 23 | 12 | 72.3% |
| Kev · phase 9 | 51 | 11 | 33 | 82.3% |
| Kev · phase 10 | 52 | 10 | 33 | 83.9% |

Decider gained 12 reference IDs and lost two (“Alguien” and “Amanece”). Kev gained three and lost two (“El Viejo y el Enano” and “Dios Proveerá”). More selections with another ID do not prove every avoided abstention was unnecessary: another publication may contain the same audio, a different mix, or another version. Metadata tests cannot certify equivalence.

Among 230 initially unlabelled requests, Decider proposed 12 videos and Kev 15. These remain proposals without an accuracy rate. The verified list, correction history, and library were not changed.

## Changes

- Question set v7 distinguishes lead vocalist from guests, authors, and distributor channel. It asks about performance changes, remixes, and remasters. A release conflict alone no longer triggers a language question.
- A/B comparison in both orders now shows edition labels and relevant credit notes for each option. It retains “neither” and “insufficient evidence,” question limits, and individual vetoes.
- A publication uncertainty can be resolved when both finalists independently pass and exactly match main title, performer credits and IDs, guests, album, duration, and edition labels. Reject year, language, album-ID, and recording-ID conflicts. If both answers are uncertain, or the only directional vote favors the album record while the other is uncertain, prefer the documented album publication. Opposing votes or “neither” block this exception. It was used in eight Decider and six Kev cases and is traced separately from acoustic matching.
- Attribution and version controls scored **14/14** with each model. Both chose `E_ryat31qT8` for “De Gloria en Gloria” in historical search and both orders of a test with Portuguese, remastered, and instrumental alternatives. Reversing input did not change either sample.

## Optional acoustic comparison

With a decision model, enable `--compare-finalists`. It is off by default because it can request up to two temporary YouTube clips per song. FFmpeg and Chromaprint (`fpcalc`) are required. Configure local model servers as usual.

```powershell
ytdl --file song_audit/song_verified.json --decider --compare-finalists
ytdl --file song_audit/song_verified.json --kev --compare-finalists
```

Comparison is limited to close compatible candidates or an isolated conflict between two publications. Reject version, recording, language, and performer contradictions. User audio-reference rules take priority. Strong positive evidence requires at least 55 seconds of overlap, 80% coverage, four or more windows, 90% of windows matching, and good endpoints. A shared intro alone is insufficient. If clips are unavailable, keep the metadata decision and record the limitation. Acoustic disagreement or a weak match does not settle a tie. Temporary files are deleted even on error; models receive text only.

Two YouTube attempts in [youtube_attempts.json](youtube_attempts.json) returned HTTP 403, so those videos’ audio was not checked. Selection tables use metadata and do not attribute improvements to audio.

Seven local tests in [audio_controls.json](audio_controls.json) used SoundHelix files and FFmpeg variants. Re-encode, 19-second crop, and 12-second intro matched; a different song and two clips sharing only the opening were distinguished. Silence and a short clip had insufficient evidence. Replaying these measurements as metadata ties for [Decider](audio_decider.json) and [Kev](audio_kev.json), both accepted three matches and abstained on the other four.

[Public Apple Music samples](public_previews.json) covered three real pairs. Live and remastered “De Gloria en Gloria” matched for 27.36 seconds. “La Plática” segments differed, possibly because samples covered different passages. “Una Nueva Melodía” versus its backing track was inconclusive. None met the required 55 seconds.

## Reproduction

Local Decider 4B v2 and Kev 4B v1.0 ran on CUDA with cached weights. `KEV_FUSED`, `KEV_CUDA_GRAPHS`, and `KEV_PREFIX_CACHE` stayed disabled for compatibility. New songs used phase 9 from a pre-`bbac927` code copy; historical cases used archived phase 9 answers. Candidate lists, preselection order, and SHA-256 are checked on replay. The budget was four candidates and inference reuse was disabled between passes.

After observing historical ties, the uncertain-vote rule was adjusted. Kev reran 20 requests with one preference and one uncertain response in any pass, including two new requests. The catalogue rule did not apply to those two. Decider used the adjustment across historical cases and did not show this pattern in the new sample. Initial and repeated answers are in [results.json.gz](results.json.gz).

Rebuild metrics and CSVs offline from the project root using saved results:

```powershell
.venv/Scripts/python.exe -m tools.phase10_results song_audit/phase_10
```
