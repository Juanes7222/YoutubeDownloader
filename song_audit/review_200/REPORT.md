# Review of 200 Pending Requests

Sixteen tracks were added to [song.json](../../song.json); all 1,341 earlier entries were kept. Of the original 1,553 requests, 1,357 now have their own list entry, 15 were linked to another row, and [181 remain on hold](pending.csv).

The [200-decision log](review.csv) uses row numbers from the [original audit](../audit.csv). Filter by status and evidence type. Links on held rows may refer to rejected alternatives. Homonym columns show other credits and do not assert the same composition.

## Results

| Decision | Requests |
| --- | ---: |
| Added by credit, published title, or identified edition | 8 |
| Added by interpreting the requested name | 8 |
| Already represented in the list | 3 |
| Held: possible album-versus-track confusion | 27 |
| Held: title matches another artist in the list | 34 |
| Edition identified but search confuses it with another | 1 |
| Held: no conclusive identification | 119 |

YouTube Music metadata was checked for all 200 requests, with catalogue lookups including Spotify, Amazon Music, Apple Music, TIDAL, and Invubu. Deezer cross-check covered 488 releases and 5,141 track entries, including reissues. Additional credits were checked for 161 tracks; lyrics and chord searches were run for 140 requests. Coverage varies by artist. Failure to find a release does not prove the song does not exist.

## Decisions needing context

- On [Muéstrame Tu Gloria](https://www.deezer.com/album/175921), the title track is by [Yvonne Muñoz](https://music.apple.com/us/song/206308830). Danilo Montero sings “Abre Mis Ojos,” already listed. His separate request remains on hold.
- [Instituto CanZion](https://www.institutocanzion.com/musica-y-acordes/marco-barrientos/descansa-en-mi) links “Yo Soy Tu Paz” with “Descansa en Mí.” The album track is credited to [Eddie Coronado](https://music.apple.com/us/song/206610416).
- Rows 777, 784, 785, 786, 788, 848, 1035, and 1071 were interpreted from titles, albums, or phrases. Releases were verified, but the original intent admits other readings. For “Te Amo,” the test preferred *Íntimo* over *Yo Soy Tu Padre*. For “A Tus Pies,” it chose [Estar a Tus Pies](https://www.youtube.com/watch?v=Nh_GodxAnRs) based on the exact phrase; “A Sus Pies” also exists.
- Explicit editions were retained for [Marky’s remix with Marcos Yaroide](https://www.youtube.com/watch?v=0l8tIa-IrQw) and [Ingrid Rosario’s instrumental](https://www.deezer.com/track/10874332).
- “Siguiendo La Nube” and “No Hay Nadie Como Tú” were interpreted as existing tracks by [Vino Nuevo](https://www.musica.com/letras.asp?letra=1403824) and [Generación 12](https://generacion12.net/acordes-y-letras/no-hay-otro-dios/). Miel San Marcos’ [single with Barak](https://music.apple.com/us/album/nadie-como-t%C3%BA-single/1536980045) was already in the list.

## Recovery checks

For 13 additions, YouTube Music search by artist and title with the project heuristic returned a compatible release first. “Tu Amor No Tiene Fin” required adding its album, [Mi Casa Te Servirá](https://www.deezer.com/track/4366731411), to the test. JSON stores only artist and title. For “Espíritu Santo,” YouTube search recovered [Misael Valera with Marcos Brunet](https://www.youtube.com/watch?v=uNB7vZeCpAg).

Generación 12’s [Sea La Luz](https://generacion12.net/seamos-luz/sea-la-luz/) was checked against its [YouTube Music album](https://www.youtube.com/watch?v=7NYok1YkGJg). It lasts 59 seconds; a title search ranked a third-party video first.

Row 950 stayed out. [Marcos Yaroide 25 (La Trayectoria)](https://music.amazon.com/tracks/B0H8P5K4W7) includes a 3:30 “Que se abran los cielos.” Search recovered [15 Años Después](https://www.youtube.com/watch?v=xehL7gIPv3Y), so the general earlier entry was kept.

Follow-up confirmed ISRC `QZ2J21507489`, duration 3:30, and Zarza Music via [Deezer](https://www.deezer.com/track/4150636762), [Apple Music](https://music.apple.com/us/album/que-se-abran-los-cielos/6790351029?i=6790351421), and [SoundCloud](https://soundcloud.com/marcosyaroide/que-se-abran-los-cielos). SoundCloud ID is `2388102651`, with a 30-second preview. Online Radio Box links to the [4:02 music video](https://www.youtube.com/watch?v=irVXapVgYp8). The [2018 acoustic version](https://www.youtube.com/watch?v=jlERRO5H074) and [2024 performance](https://www.youtube.com/watch?v=Z8igDXpJx4Y) are described as separate versions. No confirmed YouTube ID for the *25 años* album track was available for the list.

Public previews were compared with clips from the 2018 acoustic and 2024 live versions; neither was confirmed as the album audio. The 25th-anniversary edition still needs a full-download test. The library already contains a file titled “Que Se Abran Los Cielos (25 años),” with metadata and history pointing to [Iglesia Shekinah’s publication](https://soundcloud.com/iglesia-shekinah/marcos-yaroide-que-se-abran), ID `158814098`, duration 4:05. Its 245.16-second local audio fingerprints did not match the 2024 Apple Music and SoundCloud samples. The file was kept for review.

Two attempts in a temporary folder used a 200–220 second range. The SoundCloud URL was rejected because its preview is 30 seconds; the list-and-album command rejected other versions. Neither attempt created an audio file. Keep the album track on hold until a full file or compatible source is available.

Recovery checks for this 200-request review used metadata, not decision models or manual choices.
