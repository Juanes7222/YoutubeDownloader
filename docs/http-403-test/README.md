# Downloads of 49 Recordings That Returned HTTP 403

On December 16, 2026, between 19:16 and 21:49 in Bogotá, **147 attempts** were completed. Each of the 49 recordings produced a valid MP3 at least once. Only one HTTP 403 occurred, with 8 workers. These data cannot attribute the original batch failure to the worker count.

## Results by download worker count

| Workers | Complete MP3s | HTTP 403 | Connection reset 10054 | Timeout | Time for three blocks | Completions per hour |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 40 of 49 (81.6%) | 0 | 8 | 1 | 1 h 35 min 10 s | 25.2 |
| 4 | 38 of 49 (77.6%) | 0 | 11 | 0 | 33 min 41 s | 67.7 |
| 8 | 39 of 49 (79.6%) | 1 | 9 | 0 | 24 min 27 s | 95.7 |

Of the 49 recordings, 26 completed in all three attempts, 16 in two, and 7 in one. The 117 complete copies totaled 727.46 MB. All decoded with FFmpeg and differed from the reference duration by less than one second. Files were deleted after each measurement. The library and retry queue were left intact.

## Test order and variation

The table shows the actual execution order. Each cell lists workers, completed downloads, and wall time for the block.

| Group | First pass | Second pass | Third pass |
| --- | --- | --- | --- |
| A · 17 songs | 2 · 14/17 · 27 min 08 s | 4 · 13/17 · 17 min 23 s | 8 · 14/17 · 10 min 13 s |
| B · 16 songs | 4 · 9/16 · 15 min 17 s | 8 · 13/16 · 7 min 39 s | 2 · 14/16 · 40 min 14 s |
| C · 16 songs | 8 · 12/16 · 6 min 35 s | 2 · 12/16 · 27 min 49 s | 4 · 16/16 · 1 min 01 s |

Time varied even with the same worker count. With 4 workers, median attempt time changed from 221.6 s in group B to 14.6 s in group C. Each group had different songs and the passes ran at different times. Network and service conditions may have changed. These timings describe this session and cannot predict a stable speed.

| Recording | 2 workers | 4 workers | 8 workers |
| --- | --- | --- | --- |
| Ríndete a Él · Abraham Zelada | Complete | Reset 10054 | HTTP 403 |
| El Gozo del Señor · Abel Zavala | Complete | Complete | Reset 10054 |
| Unánimes · Abel Zavala | Reset 10054 | Complete | Reset 10054 |

Error 10054 means the TCP connection was reset abruptly. The test does not identify where on the network the reset originated. All 28 cases were checked against yt-dlp messages. The only timeout was “Alabemos al Creador” with 2 workers.

## Method and scope

- The 49 HTTP 403 failures in `retry_queue.json` were matched with the final URLs and IDs in `.download_state.json`. The same YouTube URLs were used in all three passes, without repeating search or model evaluation. The original batch ran those stages in parallel.
- The project’s `execute_download` function was used with yt-dlp 2026.12.12, yt-dlp-ejs 0.9.0, and MP3 at 192 kb/s. There was one attempt per combination, no automatic retries, no cookies, no video substitutions, and a new temporary directory per file. Worker count means the maximum number of simultaneous tasks, including conversion and validation.
- The 403 seed determined group assignment. Each group ran all three configurations in a rotating order. FFmpeg fully decoded each complete MP3 with a three-second tolerance against the stored duration. The test checks transfer and file integrity, not musical attribution.
- Block time includes failures and validation. Rates divide total successes by the hours across the three blocks. With one observation per combination, one isolated 403 cannot prove or rule out a concurrency effect.

## Files

- [Per-song comparison](songs.csv), semicolon-delimited.
- [Measurements for all 147 attempts and 9 blocks](attempts.jsonl), with UTC timestamps, times in seconds, and `timings` subtasks in milliseconds.
- [Measurement tool](../../tools/benchmark_403.py). The input list depends on failures still in the queue when it is run.

From the project root, this command checks the list without downloading. Add `--run` to start transfers and create a new report.

```powershell
.\.venv\Scripts\python.exe -m tools.benchmark_403 --workers 2 4 8 --report new-test.jsonl
```
