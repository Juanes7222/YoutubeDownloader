# Phase 4: Per-Request Ranking, Audio, and Active Review

December 13, 2026 · [Results and metrics](results/phase-4-results.json) · [Trained model](models/ranker.lambdamart.experimental.json) · [Tests](../../tests/test_phase4.py)

The three features are enabled separately. Normal search keeps its rules and vetoes. This phase used a saved catalogue, local audio inference, and generated test samples. The library and lists were left unchanged.

## LambdaMART

LightGBM learned to rank alternatives for the **same request** using 50 trees. Training used 765 groups with at least one valid and one invalid edition. Scores were calibrated with 92 groups from other artists. The calibration test had 943 competitive groups and 2,135 candidates, with Brier score 0.14027. This calibration identifies editions in this catalogue; it does not measure human acceptance probability.

The top-result test used the same 951 recoverable requests from phase 3, including eight with only one eligible alternative. The model can add up to 40 points to candidates that pass filters. Its JSON export was compared with LightGBM output during training and loads in the downloader without installing LightGBM.

| Reference duration | Heuristic | LambdaMART | Difference |
| --- | ---: | ---: | ---: |
| Exact, from the same catalogue | 676 | 738 | +62 |
| Simulated deviation up to 3 s | 703 | 739 | +36 |
| Simulated deviation up to 10 s | 627 | 619 | −8 |
| No duration | 447 | 447 | 0 |

With up to three seconds of deviation, accuracy rose from 73.92% to 77.71% and NDCG@4 from 0.9022 to 0.9164. Phase 3 tree classifiers reached 749 correct in that comparison. LambdaMART remains **experimental**. These tests share an evaluation set and depend on duration quality.

Across 11 historical captures, the experimental classifier with the heuristic made the same choices after reversing candidate order. It selected [Marcos Witt’s “De Gloria en Gloria”](https://www.youtube.com/watch?v=E_ryat31qT8), “Majestuoso Poderoso,” and “Oh Fuego Ven.” The latter two had no reference ID. The last came from a channel without sufficient credits and remained under review with decision models in the prior phase. This phase isolated classifier behavior without Decider, Kev, or Jev.

To try ranking without downloading songs, run from the project root in PowerShell:

```powershell
.venv\Scripts\ytdl.exe --file song.json --dry-run --selection-ranker docs/evaluations/models/ranker.lambdamart.experimental.json
```

## Local acoustic verification

HDemucs and Whisper Small were installed in a separate local folder. PyTorch in the main environment failed to load a DLL; an isolated Python 3.12 interpreter worked with the GPU. Model weights and environment live in the user cache outside the repository. External analysis starts a process per sample and can add considerable latency to large batches.

For verification **during download**, these options require Spanish vocals unless an instrumental track is requested or a song rule specifies another language. The example skips external AcoustID lookup. Search and download still need network access.

```powershell
$models = "$HOME\.cache\ytdl\audio-models"
.venv\Scripts\ytdl.exe --file song.json --audio-models $models --audio-python "$models\venv\Scripts\python.exe" --audio-language es --skip-fingerprint
```

- Analysis reuses the verification clip when available and uses up to 90 seconds. HDemucs separates vocals. Relative energy is measured in six-second blocks. Four valid blocks and two at −16 dB or louder indicate vocals. At least six blocks all at or below −27 dB indicate a likely instrumental. These thresholds are provisional.
- Whisper votes on vocal audio from two different halves. Both must agree with confidence of at least 0.75 to confirm a language. If a language is required and evidence is missing, the candidate is rejected. The model does not generate or save a transcript.
- An optional `reference_audio` rule in `selection-rules.json` points to a trusted local file. Chromaprint compares the first 90 seconds, allowing offsets of up to 40 frames in either direction. It requires at least 200 comparable frames and enough variation. Bit distance above 0.15 or an inconclusive result blocks automatic download. Both recordings need similar starting points.
- AcoustID vetoes still apply when enabled. A positive fingerprint does not override a language or voice conflict. Each fallback is checked using its own audio. If no option is valid, review is requested. Measurements are saved in `audio_evidence`.

**Local test.** Eight checks passed using synthetic Spanish and English speech mixed with music tones, a no-vocal track, a multilingual mix, and an MP3 re-encode. The MP3 copy’s distance from the original was 0.00047; its distance from the English sample was 0.41145. The multilingual mix did not produce a confirmed language. The instrumental was too repetitive for fingerprint confirmation and was identified through vocal separation. The historical Marcos Witt MP3 was not found in available folders. Real singing, choirs, and long intros remain to be measured. Detecting voice and language does not identify a singer.

## Active review

The queue prioritizes playable files, fingerprint or audio conflicts, close finalists, classifier disagreements, and uncertain cases. It considers the number of prior corrections per artist and avoids concentrating all early reviews on one artist. Earlier decisions remain accessible. Queue order creates no labels and changes no songs.

```powershell
.venv\Scripts\ytdl.exe --file song.json --review --active-review
```

In a simulation of 951 requests with LambdaMART, the first 25 reviews covered ten artists instead of two. Among the first 100 items there were 55 edition errors in the active queue and 57 in the old queue; among the first 200, there were 101 and 100. Diversity improved, but a sustained reduction in review work was not demonstrated.

Keys `a` and `x` save acceptance and rejection. Relative-preference training needs at least one accepted and one rejected recording for the same song with their attributes. The current file has no complete pairs. Manual training keeps the latest vote for each recording and separates artists into train, calibration, and test. It runs explicitly and does not replace active weights.

## Reproduction

Training tools use the optional `comparison` extra. Audio commands use local weights, FFmpeg, and Chromaprint. Voice controls use Windows voices Sabina and Zira.

```powershell
python -m tools.train_lambdamart .pytest_cache/library docs/evaluations/models/ranker.lambdamart.experimental.json
python -m tools.evaluate_review .pytest_cache/library docs/evaluations/models/ranker.lambdamart.experimental.json review.json
$models = "$HOME\.cache\ytdl\audio-models"
.\tools\audio_controls.ps1 -Directory .pytest_cache/audio-controls
.venv\Scripts\python.exe -m tools.evaluate_acoustic .pytest_cache/audio-controls $models audio.json --audio-python "$models\venv\Scripts\python.exe"
.venv\Scripts\python.exe -m pytest -q
```

When enough human pairs exist, training will use `python -m tools.train_lambdamart selection-rules.json human-ranker.json --feedback`.

The report recorded 904 passing automated tests, including 19 new ones. Ruff and mypy completed without errors in the reviewed modules.
