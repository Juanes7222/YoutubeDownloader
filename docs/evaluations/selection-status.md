# Recording Selection: Current Behavior

Updated December 29, 2026. This page describes the implementation in the current source tree. It summarizes behavior; it does not claim a measured accuracy rate.

## Search and ranking

Search gathers candidates from configured video and music sources, expands some queries, merges duplicate listings, and can supplement results with catalogue tracks. The ranker uses title, artist, credit, album, duration, source, and user-rule evidence. Optional catalogue recovery and learned rankers are available for supported workflows. The default remains the heuristic ranker.

See [search and fusion](../../ytdl_core/search.py), [matching signals](../../ytdl_core/matching.py), and the [selection options](../../README.md#recording-preferences-and-review).

## Decision models and review

Kev and Decider can run locally. Jev uses Vercel AI Gateway. A model decision is one input to selection; user rules and program checks still apply. When evidence is weak or conflicting, the selector can abstain and send the item to review. The terminal supports inspecting candidates, comparing recordings, and saving a manual choice.

See the [recording contract](../../ytdl_core/recording.py), [active review prioritization](../../ytdl_core/active_review.py), and [manual review](../../ytdl_core/cli/review.py).

## Audio verification

Metadata and audio fingerprints answer different questions. AcoustID can verify a fingerprint against catalogue recordings; local audio models can check properties such as vocals and language when installed and enabled. A matching title or fingerprint does not by itself establish that a performer’s voice or a historical first release has been confirmed.

See [fingerprint verification](../../ytdl_core/fingerprint.py) and the [audio options](../../README.md#recording-preferences-and-review).

## Evidence and limitations

The evaluation reports in this directory record results for specific saved candidate sets, labels, model versions, and hardware. They are useful as reproducible evidence for those runs. They do not measure accuracy across the full library, and experimental rankers remain opt-in. Consult the current code and run the relevant evaluation again before using an old measurement as a current performance claim.
