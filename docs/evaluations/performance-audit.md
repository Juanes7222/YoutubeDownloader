# Hardware-Specific Performance Baseline

**Measurement baseline:** the timings below were recorded on the listed system in December 2026. They describe that hardware and those model versions; they are not current package-wide performance claims. The original test and lint counts are omitted because they do not describe the current checkout.

## Reference hardware

| Component | Configuration |
| --- | --- |
| CPU | Ryzen 5 7600X, 6 cores / 12 threads |
| RAM | 32 GB |
| GPU | RTX 5060 Ti, 16 GB VRAM, compute capability 12.0 (Blackwell) |
| Driver and runtime | Driver 617.14; torch 2.8.0+cu128 with `sm_120` |

Measurements below were made on this machine unless stated otherwise. First-pass figures made while the GPU was shared with Wallpaper Engine and 22 other GPU contexts were discarded. Corrected results were collected with the GPU free.

## Kev and GPU

One real request using `kev-4b@v1.0`, CUDA graphs, and the RTX 5060 Ti:

| Candidates | Questions | Latency |
| ---: | ---: | ---: |
| 1 | 6 | 1.3 s |
| 2 | 13 | 2.2 s |
| 3 | 19 | 3.1 s |
| 4 | 25 | 10.1 s |
| 5 | 31 | 29.8 s |
| 6 | 37 | 82.4 s |
| 12 | 73 | 221.7 s |

Question cost scales superlinearly. The curve bends between 31 and 37 questions, so `DECISION_MAX_QUESTIONS = 32` leaves room for five candidates and 31 questions. Budget trimming already worked; the startup probe was optimistic because it measured 19 questions. It now uses the same question budget as the pipeline.

| Real 31-question request | CUDA graphs on | CUDA graphs off |
| --- | ---: | ---: |
| One request in flight | 3.0 s | 124.1 s |

CUDA graphs are required for a typical request to fit within `DECISION_TIMEOUT_SECONDS`. An earlier “26% improvement” was based on a narrow batch shape and was misleading.

| Requests in flight | Result | Throughput |
| ---: | --- | ---: |
| 1 | 3.0 s | 0.33 req/s |
| 2 | 5.8 s, both succeeded | 0.34 req/s |
| 4 | 4/4 timed out after 150 s | — |
| 6 | 6/6 timed out after 150 s | — |

The limit was reduced from 6 to 1. Two in flight did not improve throughput and doubled resident state. At four or more, new CUDA-graph shapes caused queued requests to miss client deadlines while the GPU stayed busy finishing work nobody awaited. `--decision-in-flight` remains configurable.

`flash-linear-attention` works on this machine. Its module imports as `fla`, not `flash_linear_attention`; Kev uses `fla` directly in `fused_qwen35`. Transformer fallback warnings were not evidence that Kev’s fused kernels failed. The hard-timeout latency probe remains as a safeguard; the current real payload completed in 1.8 s with the fused kernels.

Decision payload size fell 21.4%, from 31,389 to 24,674 characters. Fields not used by each dimension were removed, and description limit changed from 1,200 to 500 characters. The number of questions remains the real cost driver. Reducing `--decision-questions` from 32 to 20 removes about 35% of questions, but the default remains a quality/speed trade-off.

## Downloads, CPU, and memory

| Area | Audit result |
| --- | --- |
| DASH fragments | Default changed from 1 to 4. |
| aria2c | Now detected and optional through `--use-aria2c`. |
| Audio transcode | FFmpeg limited to `-threads 1` instead of using all cores per job. |
| Fragment concurrency | The live download path now passes its configuration. |
| Silence detection | Mono 8 kHz reduced measured time from 0.34 s to 0.28 s (16%) with identical result on a synthetic silent MP3. The earlier 5× estimate was wrong. |
| Application environment | Reduced from 750 MB to 240 MB by removing unused 509 MB CPU torch. `ytdl_core` does not import torch; Kev uses a separate environment. |

## Kev server changes

- `KEV_CUDA_GRAPHS=0` disabled graphs and changed a real 31-question request from 3.0 s to 124.1 s. Startup now measures latency and can be overridden with `--kev-fused` / `--no-kev-fused`.
- Fused kernels and their status are verified with a hard-timeout probe. `flash-linear-attention==0.5.2` imports as `fla`; compatible Triton is installed idempotently and non-fatally.
- `DECISION_MAX_IN_FLIGHT` was reduced from 6 to 1 based on measured throughput and timeout behavior.
- HTTP now uses a keep-alive `requests.Session` sized to in-flight work. Kev telemetry (`latency_ms`, token usage, and request ID) is reported. Startup checks actual server CUDA-graph, fused-kernel, batching, and state-cache behavior.
- `runs > 1` repeats work for a deterministic model. Provider-specific flags were consolidated as `--decision-runs`, `--decision-threshold`, and `--decision-timeout`; old names remain warning aliases.
- Model is pinned to `jaredpalmer/kev-4b@v1.0` rather than floating `main`.
- Jev now receives the same question budget, timeout, in-flight, failure, and evaluation-headroom limits as other providers.

## Decider server changes

Decider uses the same `POST /v1/systemone` endpoint and TypeSafe `noul` dialect as Kev. Shared transport, pooling, gating, retries, and telemetry live in `ytdl_core/systemone.py`; `DeciderClassifier` is a thin subclass. Decider can select CUDA, Apple MPS, or CPU and supports GGUF weights for llama.cpp, covering systems without NVIDIA hardware.

## aria2c and fragment concurrency measurements

Real downloads used four configurations, two songs, and three interleaved repetitions of the same 5.97 MB song:

| Configuration | Median | Difference from baseline |
| --- | ---: | ---: |
| Baseline, 1 fragment | 12.7 s | — |
| aria2c, 1 fragment | 22.3 s | +75% |
| No aria2c, 8 fragments | 12.6 s | −1% |
| aria2c, 8 fragments | 22.5 s | +77% |

On this approximately 450 KB/s link, aria2c was slower because process startup and eight connection setups cost more than they recovered. It remains opt-in for environments where a single connection is limited or round-trip time is high. `--fragment-concurrency` had no effect with configured YouTube clients: yt-dlp received format 251 (webm/opus), a single progressive HTTPS file with no fragments. It may matter if a segmented format becomes available.

## AcoustID pipeline issue

End-to-end checks returned “no AcoustID match” for all four songs even though partial download and `fpcalc` succeeded. The pipeline passed a 90-second excerpt, so `acoustid.match` declared the recording duration as 90 seconds. AcoustID needs the true song duration to find a match.

Using the same 90 seconds of audio from a track recognized at 0.95 confidence as a full file:

| Declared duration | Result |
| ---: | --- |
| 90, 120, 180, 240, or 300 s | No match |
| 340 s, the true duration | Match, 0.951 |
| 400 or 600 s | No match |

The lookup now fingerprints the clip while declaring the known full-song duration. Each fallback candidate supplies its own duration. The real pipeline then returned verified confidence 0.95 for “Dios háblame,” and cached the result. Re-encoding, minimum clip length, and non-ASCII paths were ruled out.

## aria2c and partial-transfer notes

`--use-aria2c` was measured slower for this network; fragment concurrency was inert with the current progressive format. Neither should be described as a speed-up under those conditions. Partial transfers are retained for resume where the source supports range requests.

## Reproduction

The audit’s measurements were taken with local models and test fixtures. The full test suite at that point contained 547 tests. Avoid comparing GPU latency from runs made while the card is shared with other processes. For network measurements, interleave configurations and repeat each one because source and link conditions can dominate small differences.
