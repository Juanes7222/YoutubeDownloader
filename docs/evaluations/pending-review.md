# Review of the Seven Pending Songs

December 12, 2026 · [Original list](../../song.json) · [Seven requests](../../tests/pending_songs.json) · [Five alternate queries](../../tests/alternate_titles.json)

None of the seven requests has an independently confirmed track matching both the title and performer in the list. **Two possible duplicates already have recordings by other artists in the same list.** A third request has an alternative by two artists who also appear there. Song titles and audio files were not changed.

## Request-by-request findings

| Request | Evidence and recommendation |
| --- | --- |
| Juan Carlos Alvarado · El Shaddai | The history ID matches [the official “El Shaddai, Mi capitán (Medley)” video](https://www.youtube.com/watch?v=kEh5zoy6I-k) from *Esencia*. It is by the requested artist. Keep it and use the full title if the medley was intended. Danny Berríos’ [standalone track](https://music.apple.com/us/song/1776845299) is already in the list. [Marcos Yaroide](https://www.youtube.com/watch?v=CAi_H8Mc6zc) also has an identical title. |
| Juan Carlos Alvarado · Fuego | [Fuego (En Vivo)](https://music.apple.com/us/album/fuego-en-vivo/1580194815) is an album; none of the 25 checked tracks has that title alone. [René González’s Fuego](https://www.youtube.com/watch?v=ua4Q3kg40d8) is already listed, as is Alvarado’s “Aviva El Fuego.” Another possibility by Alvarado is [El Fuego En El Altar](https://music.apple.com/us/song/6799264368). Mark as a possible duplicate. |
| José Luis Reyes · Cuán Grande | The exact-title match by two artists on the list is [Ingrid Rosario with Danilo Montero](https://music.apple.com/us/song/1744036961). [A third-party video](https://www.youtube.com/watch?v=Ps_xT5oVUFs) mentions Reyes and Rafael Montalvo on “Cuán grande es Él.” Reyes also has [Eres Grande](https://music.apple.com/us/album/eres-grande/522955396?i=522956072). Listen before reassignment. |
| José Luis Reyes · Alza Tu Voz | [Alza Tus Ojos](https://music.apple.com/us/album/alza-tus-ojos/619381470?i=619381580) is already listed separately. [Forgiven](https://www.youtube.com/watch?v=IBbGBNKCoWQ) has “Alza Tu Voz,” but title match alone is not enough. |
| José Luis Reyes · Solo Dios | The request could not be attributed to Reyes. “El Dios de lo Imposible” already has its own entry. Several artists share this title, including [Liberty Worship Collective and LWC Español](https://music.apple.com/us/album/solo-dios-single/1839685780). Leave pending. |
| José Luis Reyes · Mi Esperanza | The historical video [credits José Luis Destine](https://www.youtube.com/watch?v=9p0u5N7mtEU). No equivalent Reyes release or convincing attribution among listed artists was found. Leave pending. |
| Juan Carlos Alvarado · Mi Todo Eres Tú | The historical download had a different title. [Dariana De León with Ander Bock](https://www.darianadeleon.com/canciones/mi-todo-eres-tu/) has a song by this name. Evidence is insufficient to select it. Leave pending. |

## Checks performed

- Reviewed 130 tracks across 25 José Luis Reyes releases and 234 tracks across 23 Juan Carlos Alvarado releases on YouTube Music. Of Alvarado’s 234, only 155 listed him first with his artist ID. Also checked 215 tracks by Palabra en Acción, including shared releases. Counts include reissues.
- Compared with iTunes, which returned 125 entries for [Reyes](https://music.apple.com/us/artist/jos%C3%A9-luis-reyes/263611312) and 200 for [Alvarado](https://music.apple.com/us/artist/juan-carlos-alvarado/15621947). These catalogues may omit regional, older, and live releases.
- Simulation of all seven requests with expanded search found one album, one medley, and five titles without a matching track. Five alternate queries returned matches for the suggested artist and title. Two were already in the list. These were metadata-recovery checks, not listening validation.
- 825 automated tests passed, including 16 new ones. Recovery tests covered empty regular searches, ambiguous credits, instrumentals, simultaneous queries, cache, partial failures, and titles shared by multiple artists.

## Reproduce without downloading

From the project root in PowerShell, with the project environment active:

```powershell
ytdl --dry-run --sources youtube --deep-search --file tests/pending_songs.json
python -X utf8 -m tools.review_titles tests/pending_songs.json --playlist song.json --hint "Christian music" --hint "worship" --hint "praise"
ytdl --dry-run --sources youtube --file tests/alternate_titles.json
```

The first command checks up to 40 releases per artist when regular matching fails and caches complete discographies for 30 days. The second checks whether the same title appears under another artist in the list and looks up credited artists without requiring the original performer. It only suggests artists already present in the list. Suggestions do not enter automatic selection. The third tests alternate searches without editing `song.json`.
