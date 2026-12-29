# `song.json` Audit

The download list is [song.json](../song.json), with **1,357 songs** across 74 artist or collaboration groups. The [review of 200 pending requests](review_200/REPORT.md) added 16 songs, linked 3 to existing tracks, and left [181 on hold](review_200/pending.csv). The [review of 193 requests](titles_193/REPORT.md) documents an earlier phase. Earlier lists, indexes, and counts are historical; row numbers refer to [audit.csv](audit.csv).

## December 14, 2026 update

[Phase 8](phase_8/REPORT.md) reviewed 230 pending requests with local Decider and Kev and added **12 songs**. [song_verified.json](song_verified.json) has 1,325 metadata-verified entries, [218 pending requests](pending.csv), and 10 copies or grouped sections. Use “Phase 8” in the [browser](index.html) to inspect decisions and sources.

## Second review

December 12, 2026 · [Browse songs](index.html) · [378 decisions](review_378.csv) · [Pending requests](pending.csv) · [All rows](audit.csv) · [Duplicates and groups](duplicates.csv)

The [verified list](song_verified.json) grew from **1,168 to 1,313 songs**, retaining earlier entries and adding 145. The source had 1,553 requests from 38 artists. The selected list has 62 artist keys because releases may be credited to a collaborator or another group name.

| Outcome for 378 requests | Rows |
| --- | ---: |
| Added under requested name | 84 |
| Added with corrected title or credit | 61 |
| Integrated into other selected tracks | 3 |
| Pending identification | 230 |

The [expanded list](song_no_duplicates.json) has 1,543 entries, including 230 pending requests. It excludes seven copies from the first review and three sections of grouped tracks. Both lists keep the initial correction from Paola to [Pahola Marino](https://music.apple.com/us/song/313138657) across 40 songs.

## Evidence and interpretation

In the [browser](index.html), **New** shows 145 additions and **Second review** shows 378 requests. Row numbers refer to the original list. [review_378.csv](review_378.csv) retains initial status, requested text, result, selected artist/title, row relationships, and up to three links. Pending rows have empty selection fields; links may point to rejected alternatives. Each addition has at least two references, though some platforms share distributor data.

| Main evidence | Additions | Notes |
| --- | ---: | --- |
| Catalogue or release | 73 | Titles, guests, typos, and tracks identified in releases or credits. |
| Album indexes | 24 | Los Clarines del Rey track lists; checked against Invubu in 23 cases and a video for row 1398. |
| Shared credit | 23 | Requested artist credited on a joint release. |
| Title interpretation | 17 | Intended track inferred from an abbreviation, typo, or album name. |
| Secondary sources | 8 | Discographies, reviews, and third-party videos (rows 593, 594, 596, 599, 1369, 1370, 1372, 1375). |

Listen first to the title interpretations and secondary-source additions. A release’s existence does not prove it is the intended edition. JSON stores search names; report links help verify when the downloader returns another version.

Artist keys changed in 28 rows: 26 reflect shared credits and two clarify Dúo Hermanos Devia. The lead artist is searched and `feat.` retains a requested collaborator. Los Clarines del Rey has 52 of 63 requests recovered; 48 titles match volume indexes and 11 remain pending. Two tracks on René González’s [Entraré a Jerusalén](https://open.spotify.com/album/67ItS2EViCT6fYNCAO7Fdw) share part of a title but have different durations (3:22 and 4:18), so both were kept. Marcos Witt’s row 386 remains in the earlier selection. No audio files were changed.

## Grouped tracks

| Kept row | Integrated rows | Evidence |
| ---: | --- | --- |
| 314 | 315 and 316 | Three sections map to Los Hijos del Rey’s [Cumbia Celestial](https://www.youtube.com/watch?v=5hgNHyecNvA); the [Simplemente Éxitos index](https://www.youtube.com/watch?v=p77m1rHSpi4&t=897s) gives their times. |
| 501 | 502 | Two titles are sections of Miguel Cassina’s [Él Vive](https://musicbase.net/el-vive), track 2; both searches returned recording ID `USV291436902`. |

## Pending reasons

| Reason | Rows |
| --- | ---: |
| Insufficient confirmation | 107 |
| Same title under another credit | 65 |
| Possible album title | 32 |
| Third-party clues or unidentified profiles | 13 |
| Title uncertainty | 6 |
| Version uncertainty | 6 |
| Ambiguous collaboration identity | 1 |

A performer was not replaced based only on a shared title. No match does not prove a song does not exist. The full report also records seven reversible duplicate decisions; see the CSV and interactive browser for row-level evidence.

## Method and limits

The first review examined 1,196 YouTube Music releases, 61 iTunes artist-profile responses, song and video searches, artist pages, and secondary sources. The second added one Deezer query for each of 378 pending requests, up to 30 results per query; 132 had none. The CSV records result counts, including unrelated candidates. Evidence was checked across Spotify, Apple Music, artist channels, discographies, credits, titles, durations, albums, and editions. This metadata review does not identify voices or establish a composition’s historical first recording. Availability can vary by region.

The browser works offline except for external links. CSV files use UTF-8 and semicolons. `song.json` was not changed. Its SHA-256 is `24bb67a71560b4a2a852b1280867836d129136943d494e2dff8e2f59fa0773aa`.
