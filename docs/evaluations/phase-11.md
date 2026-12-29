# Phase 11: Concurrent Terminal Activity

The measurements below are a reproducible synthetic UI baseline, not current download-speed measurements. They describe the code and Textual version used for that run.

[Keyboard controls](../terminal-dashboard.md#parallel-jobs) · [Benchmark tool](../../tools/benchmark_tui.py)

**W** shows what is progressing, waiting, or failing. **Enter** keeps the selected song in focus even after it finishes. Search, verification, download, and post-processing have separate counters. Inference is included in search. A retry may hold a slot without transferring data.

## W-key response time

Milliseconds from scheduling the test keypress to Textual’s first refresh after changing views. Each row represents two batches of 2,000 requests.

| Workers per stage | 128×38 median | 128×38 max | 80×24 median | 80×24 max |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 38.4 | 72.7 | 31.1 | 69.9 |
| 4 | 30.3 | 86.3 | 27.7 | 86.3 |
| 8 | 38.5 | 127.3 | 28.8 | 93.8 |
| 16 | 40.4 | 91.6 | 33.6 | 70.6 |
| 32 | 60.2 | 127.1 | 29.9 | 79.5 |

All 126 submitted keypresses were processed. Every batch ended with 1,962 successes and 38 injected failures, which were recorded in history. There were 49 retries per batch and 42,000 transfer notifications. Individual results were checked for all requests, and active-job and speed records were verified to clear. The 95th percentile event-application time ranged from 16.5 to 27.3 ms by batch; this excludes the subsequent redraw.

[128×38 data](../terminal-128x38.json) · [80×24 data](../terminal-80x24.json)

## Method and scope

Textual ran in test mode with its event loop, widgets, and keyboard. The downloader used four real thread pools with equal capacity per stage, up to 128 slots total. In regular use, `--workers` sets the base value and each stage can have its own limit.

Waits, searches, inference, transfers, and audio were simulated. Each run used a temporary directory. Adaptive slot reduction was disabled to isolate the interface; visual response to memory-based capacity reductions, admission waits, saturation, and stalled work was checked separately.

Simulated stage durations increase with concurrency so the dashboard remains interactive at up to 32 workers. Total duration does not compare download performance. Each configuration ran once. Visible latency in a terminal emulator also depends on hardware, load, and the cost of drawing characters.

## Reproduce offline

From the project root, with terminal dependencies installed:

```powershell
.venv/Scripts/python.exe -m tools.benchmark_tui --size 128 38 --output .pytest_cache/large-measurement.json
.venv/Scripts/python.exe -m tools.benchmark_tui --size 80 24 --output .pytest_cache/compact-measurement.json
.venv/Scripts/python.exe -m pytest -q tests/test_tui_workers.py tests/test_tui.py
```
