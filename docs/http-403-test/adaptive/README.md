# Network Concurrency for 49 Recordings

**Both modes completed all 49 recordings.** On December 17, 2026, each of the 49 videos from the [previous test](../README.md) was downloaded again with a maximum of eight workers per mode. YouTube returned one 403 in the new session. The retry at the end of the batch recovered the file.

| Configuration | First attempt | Final result | HTTP 403 | Resets 10054 | Wall time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed 8, previous session without retries | 39/49 | 39/49 | 1 | 9 | 24 min 27 s |
| Fixed 8, new session | 49/49 | 49/49 | 0 | 0 | 1 min 36.25 s |
| Adaptive, max 8, new session | 48/49 | 49/49 | 1 | 0 | 1 min 51.29 s |

The difference between sessions does not attribute a speed increase to the algorithm. The network was much more stable on the second day. The fixed control also completed the entire set. In this session, adaptive mode took 15.04 seconds longer, 13.97 of which came from the second pass. **The live test confirmed recovery from one isolated 403. The threshold for reducing concurrency on YouTube was not reached.**

## What was measured

The 49 previous IDs were matched with library URLs, and the same videos were used in both modes. The order was adaptive then fixed for 25 songs, and fixed then adaptive for the remaining 24. Both used the same retries, per-source pause, MP3 at 192 kb/s, yt-dlp 2026.12.12, and EJS 0.9.0. The transfer controller called the project download function without search, models, or candidate changes. Each mode used its own temporary folder.

The session covered 99 attempts between 17:23 and 17:26 in Bogotá. FFmpeg fully decoded 98 files. All 49 pairs matched in size and each duration differed from its reference by less than one second. Test files were deleted. This comparison measures transfer only; it does not evaluate the musical performance or verify attribution.

The first adaptive attempt for Abel Zavala’s “Palabras de Verdad” (`ET5gdvVDji8`) returned a 403 after 6.26 s. The second pass used the same ID and produced a 528.92 s MP3 against the expected 529 s.

## Independent checks of the adjustment

1. **Local HTTP server.** Eight simultaneous requests were started and two 503 responses were injected. All 49 tasks completed in 51 requests. The limit followed 8 → 4 → 5 → 6 → 7 → 8. Each new admission respected the current limit. In another test, the server interrupted an audio transfer and the HTTP range request against the partial file was checked.
2. **Offline replay.** The previous 147 results were fed to the controller in completion order using a simulated clock. With max 8, the first reduction followed attempt 8 and the limit returned to 8 after attempt 27. With max 4, there were three pauses and three reopenings. This shows controller decisions for known results; it does not predict how many downloads would succeed with different timings.
3. **Application.** Batch tests for sequential and parallel runs check that the decision is preserved and each song publishes exactly one result. The panel is tested with 10 and 2,000 rows.

## Data and reproduction

- [Per-song comparison](comparison.csv)
- [Events from the real downloads](attempts.jsonl)
- [Limit changes during history replay](replay.json)
- [Measurement tool](../../../tools/benchmark_adaptive.py)
- [Controller and local HTTP tests](../../../tests/test_transfer.py)

From the project root, these commands run the local checks:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_transfer.py tests/test_tui_workers.py -q
.\.venv\Scripts\python.exe -m tools.benchmark_adaptive --replay docs/http-403-test/attempts.jsonl --workers 8
```

The following command performs real downloads in both modes for HTTP 403 entries in the queue at that time. It requires a new output file.

```powershell
.\.venv\Scripts\python.exe -m tools.benchmark_adaptive --run --workers 8 --report new-comparison.jsonl
```
