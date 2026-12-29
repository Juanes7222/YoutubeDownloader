# Phase 7: Acoustic Comparison and Performance

December 13, 2026 · [Measurements](results/phase-7-results.json) · [Audio tests](results/phase-7-audio-results.json) · [Regressions](../../tests/test_phase7.py)

## Compare recordings

In the terminal dashboard, open **C** for a song, choose A and B, and press **H**. The panel uses a local file if available. For other YouTube options it fetches temporary clips and deletes them when analysis ends, including on failure. Remote options need an internet connection. H does not accept, reject, or replace files.

For two local files, Chromaprint (`fpcalc`) is enough:

```powershell
ytdl --compare-audio "candidate.mp3" "reference.flac"
```

Comparison uses up to the first 180 seconds of each file. Downloader samples are 90 seconds by default. A positive offset means the shared passage starts later in the first file.

To require a reference during download, add a trusted local recording to your rules. Use an absolute path; relative paths resolve from the current working directory.

```json
{
  "Marcos Witt::De Gloria En Gloria": {
    "reference_audio": "C:/Music/References/De Gloria en Gloria.flac"
  }
}
```

```powershell
ytdl --file song.json --selection-rules selection-rules.json --tui
```

Reference checking works without HDemucs or Whisper. If `--audio-models` is also configured, the fingerprint is checked first; voice and language models run only when needed. `--skip-fingerprint` skips AcoustID but keeps the local-reference requirement. When two close editions block a choice, up to three finalists are compared with the reference before asking the decision model. Identity vetoes, required recording IDs, manual preferences, and explicit AcoustID requirements still apply.

### Interpretation

The algorithm tries offsets up to 45 seconds and requires at least 200 usable frames for alignment and two thirds of the shorter sequence to overlap. It divides the overlap into 3–12 segments and discards segments with little variation. Confirmation requires bit error at or below 15% overall and in at least three quarters of valid segments, with no valid segment above 24%. These are working thresholds; the percentage is fingerprint distance.

| Result | Meaning |
| --- | --- |
| Acoustic match | The analyzed section is compatible with the same performance. |
| Different audio | The pattern differs broadly and consistently. |
| Partial match | Sections conflict or distance falls in an uncertain range. |
| Insufficient evidence | Duration, signal variation, or usable sections are missing. |

A remaster may match an earlier mix. A fingerprint alone cannot identify the singer or which edition came first. A wrong reference may block the wanted version. Differences after the analyzed clip may go unnoticed.

## Performance and historical accuracy

```powershell
ytdl --performance --output ./downloads
ytdl --file song.json --tui --kev --kev-low-memory
```

- History stores the latest 500 batches per folder in `.ytdl-performance.sqlite3`; the report shows the latest 20. It records queue and work times, p50/p95, statuses, reviews, reused queries, questions, concurrency limits, and observed resource peaks. `--no-performance-history` disables writes for a batch.
- The slowest stage is identified by total work time. p95 is the time covering 95% of measured jobs in that stage. Transfer and conversion are part of download. Parallel stages overlap, so their durations should not be summed to estimate wall time.
- Accuracy is calculated at report time using the latest human vote for the same decision and publication. Pass the same `--selection-rules` when using custom rules. A dash means labels are missing. Reviewed cases may overrepresent errors, so results cannot be generalized to the rest of the library. Stored identifiers are SHA-256 combinations; titles, audio, URLs, and model responses are not stored.
- In parallel batches, each stage’s limit decreases under sustained CPU, RAM, or GPU-memory pressure and recovers gradually. Configured maxima are respected and started jobs are allowed to finish. VRAM uses NVML when available for local models. `--fixed-workers` keeps fixed limits. Inference has a separate limit.
- Identical searches can share an in-flight request. Individual queries are cached in memory for five minutes; validated local answers for ten minutes. Candidate keys, request state, and model are retained. `--no-cache` disables download-time reuse. Stability repeats always query the model.
- `--kev-low-memory` disables CUDA graphs and prefix cache when starting a new server. It does not change an already-running Kev server and may increase latency on systems with enough memory.

## Measurements

The phase 6 manifest was repeated with answer caching disabled and local models. Identical questions were grouped within each request and answers mapped back to their candidates.

| Measure | Decider | Kev, reduced memory |
| --- | ---: | ---: |
| Correct controls | 194/194 | 194/194 |
| Control questions, before → after | 254 → 246 | 254 → 246 |
| Questions across 11 captures, before → after | 34 → 32 | 34 → 32 |
| Changed choices from phase 6, including 15 order reversals | 0 | 0 |
| Physical requests including reversals | 117 | 117 |
| Questions avoided including reversals | 20 | 20 |

Only one of the 11 historical captures had labeled acceptable recordings. The models retained `E_ryat31qT8` for Marcos Witt. Repeating the same 32 candidates took Decider from 2,131.49 to 3.05 ms and Kev from 1,848.17 to 2.53 ms because the second run reused a local answer. These measurements include a first use and do not predict latency for a new song.

Kev’s first test stopped after observing 15,944 MiB used out of 16,311 MiB GPU memory and heavy slowdown. Reduced-memory mode showed 11,668 MiB and completed. These are snapshots of total card usage, not process-only peaks.

### Downloads and audio

For Marcos Witt, YouTube did not offer the requested format to the pinned clients. Of 44.66 s, 42.98 s were spent downloading. Repeated retries for a permanently unavailable format were removed and yt-dlp was allowed to choose its default clients. The next test received formats but the transfer returned HTTP 403. No Marcos Witt audio was obtained.

Complete transfers used [SoundHelix Song 1 and Song 2 by T. Schürger](https://www.soundhelix.com/audio-examples), passed as direct URLs instead of title searches. Classification, transfer, processing, and save ran into test folders. Three parallel two-file batches took 9.38 s, 11.32 s, and 8.73 s. Download dominated all three; network and load variation prevent attributing a general speed-up to the algorithm.

Seven audio controls were checked with those two tracks. The system recognized a lower-volume, lower-bitrate re-encode, a 19-second crop, and a 12-second intro. It distinguished another song despite sharing the first 30 seconds. Silence and a 12-second sample remained unconfirmed.

The downloader tie-break was also tested with the two real MP3s. Two publications were simulated with the same title, artist, and album but different durations, using local tracks as samples. Both reference choices and both arrival orders selected the reference file. This is a controlled test of two different recordings, not two performances of the same work.

Repeat with two distinct recordings longer than two minutes using FFmpeg and Chromaprint:

```powershell
python -m tools.benchmark_audio "first.mp3" "second.mp3" audio.json
python -m tools.benchmark_recordings decider.json --frozen cases.json --provider decider
python -m tools.benchmark_recordings kev.json --frozen cases.json --provider kev
python -m pytest -q
```

Audio controls cover transformations of two tracks. Validation against labeled originals, concerts, covers, and remasters from the real repertoire is part of phase 8.
