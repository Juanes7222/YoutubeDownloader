# Review of 193 Requests with Title Problems

The terminal can use [song.json](../../song.json) directly. Of the original 1,553 requests, **1,341** have an entry in the list, **12** were grouped with another track, and **200** remain in [pending.csv](pending.csv). Row numbers refer to [audit.csv](../audit.csv), which preserves original names.

## Changes

The 193 failures whose latest attempt was `no_match` with `weak_title` on the first candidate were reviewed. The [per-song detail](review.csv) includes original query, names used, decision reason, references, and search results. CSV files use semicolons.

| Review status | Rows | Treatment |
| --- | ---: | --- |
| New | 16 | Added to the 1,325 entries from phase 8. |
| Adjusted | 8 | Refined credit, edition, or title of a phase 8 track. |
| Corrected | 16 | Moved an earlier correction into the main file. |
| Confirmed | 8 | Kept original name with catalogue support. |
| Grouped | 3 | Rows 315, 670, and 1140 correspond to tracks 314, 197, and 1157. |
| Pending | 142 | No recording had sufficient supporting evidence. |

The other 58 pending entries from the original file were outside these 193 and remain separately in the same pending CSV. The source field distinguishes them. Links on pending rows may point to rejected suggestions or albums.

## Evidence and limits

YouTube Music and Deezer were queried for the 193 original pairs and compared with Apple Music artist catalogues. Additional web searches were made for the 160 requests still open. A playlist mention or title match by another artist was not enough to decide.

Releases support the selected songs and credits. For **11 of the 16 additions**, identifying the request’s intent required interpreting the title or artist; these are marked “Title interpreted” or “Attribution interpreted.” In particular, [Como Dijiste](https://music.apple.com/us/song/1321569045) was attributed to Christine D’Clario; no Marcela Gándara version was confirmed. Medleys are included as full tracks.

- [Jesús Contigo Va](https://music.apple.com/us/album/jes%C3%BAs-contigo-va-single/1589832324) is searched with the joint credit shown in [Jan Michael’s publication](https://www.youtube.com/watch?v=WgjzgYYuBd4).
- [Libre](https://music.amazon.es/tracks/B077989BB7) is a track on René González’s *Libertad*. The album title *Mi Viaje* was not enough to choose a Danilo Montero track.
- Melissa Quiles was searched as Melissa only for three tracks on *Anhelo oír... la voz* whose IDs matched the audit. [Apple Music](https://music.apple.com/us/song/1327126648) lists both names.
- The [Spanish De Gloria en Gloria](https://www.youtube.com/watch?v=E_ryat31qT8) reference was kept. “Alza Tu Voz” remained pending to avoid replacing it with “Alza Tus Ojos.”

## Search test

`search_ytmusic_official` with five results and `rank_results` with default configuration were run on the 48 individual entries from this group that entered the list. A result was eligible if its top-ranked candidate had a positive score and no review reason. None met this criterion with original requests. After changing 40 queries, **40 of 48** had an eligible first result. The eight unchanged queries reused their initial result. The three grouped entries and 142 pending requests are excluded.

Eight documented releases still lacked an eligible first result: rows 323, 324, 336, and 337 for Los Hijos del Rey; row 690 for Vicente Montaño; and rows 1006, 1008, and 1013 for Melissa Quiles. They remain in the list for other downloader sources.

Queries were adjusted against these same results. This test measures candidate recovery for this set only, not general model accuracy and not audio or download correctness. Catalogue results may change. The file passed the terminal reader, and 1,341 normalized artist/song keys were checked for uniqueness.
