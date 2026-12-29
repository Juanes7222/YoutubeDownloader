# Phase 8: Music Selection Validation

December 14, 2026 · [Browser](../index.html) · [Review of 230 requests](review_230.csv) · [Full comparison](comparison.csv) · [Metrics](metrics.json)

The 230 unresolved requests were searched. Sources supported adding **12 titles and performers** to [song_verified.json](../song_verified.json). The list has 1,325 metadata-verified entries, [218 pending requests](../pending.csv), and 10 copies or grouped sections. The 1,313 earlier entries were retained and `song.json` was left unchanged.

Title verification means evidence supports that the performer has a compatible work. Identifying the original edition requires more evidence. No audio was downloaded or listened to, no third-party video was pinned as original, and human rules were not changed.

## Additions

| Rows | Artist | Search title | Evidence and limit |
| --- | --- | --- | --- |
| 530 | Oscar Ruíz | Aunque a Veces | [Songbook](https://acordes.lacuerda.net/oscar_ruiz/aunque_a_veces) contains the requested phrase; [track from Estoy Agradecido](https://www.youtube.com/watch?v=j8_M-qDkeDI). |
| 642 | Ricardo Quinteros | Sopla en Mí | [Artist release](https://www.ricardoquinteros.com/diosasombroso/tienda/sopla-en-mi.html), [songbook](https://www.cifraclub.com.br/ricardo-quinteros/sopla-en-mi/), and individual publication. Edition still needs review. |
| 740 | Vino Nuevo | Digno Eres | Word order differs on [YouTube](https://www.youtube.com/watch?v=3YjdiwauuQE) and [Amazon](https://music.amazon.com.mx/tracks/B008O4D254); both point to the same album. |
| 908 | Jaime Murrell | Todo Mi Corazón | [Te Pido la Paz](https://open.spotify.com/intl-es/album/5Kiw5VL4srEAQZI87MUbgl) and compilation. |
| 909, 918 | Jaime Murrell | Adorémosle; Déjame Que Te Alabe | [Vida CD 2357 record](https://www.copyrightencyclopedia.com/el-final-de-nuestro-amor-and-3-other-selections-mi-fuerza-y/) and [tracks 9 and 13](https://jmigueba.blogspot.com/2015/08/jaime-murrell-dejame-que-te-alabe-1997.html). |
| 912 | Jaime Murrell | En Tu Presencia | [Compilation](https://www.fullmusicacristiana.net/jaime-murrell/lo-mejor-de-jaime-murrell/en-tu-presencia) and [guest credit](https://music.amazon.com/tracks/B0FJG358PH). Edition needs review. |
| 1135 | Danilo Montero | Tú Eres Rey - En Vivo | “Rey Eres Tú” was interpreted as [track 3](https://www.cifraclub.com.br/danilo-montero/discografia/eres-tu-en-vivo-2005/) from [Eres Tu](https://www.youtube.com/watch?v=Ejmni7Ye3Ns). |
| 1371, 1422, 1426 | Los Clarines del Rey | Rey de Israel; La Novia Celestial; Maestro de Galilea | [Volume 7 opening track](https://www.youtube.com/watch?v=548yl4J2KqI), [volume 25](https://musicacristianavip.net/los-clarines-del-rey/album/vol-25-la-novia-celestial/), and [volume 8 opening track](https://www.youtube.com/watch?v=7FJLPKlRtwc). Individual third-party publications also exist. |
| 1531 | Hermanos Devia | Tan Necesario Eres Tú | [Concert performance](https://www.youtube.com/watch?v=ymEIKYsqdIM) and [another publication](https://www.youtube.com/watch?v=yFh3qh1a9DI); a studio edition remains unverified. |

Rows 530, 740, 1135, and 1371 contain performances of the requested title. Review these four first, along with the four supported by secondary sources. They are labeled “Phase 8” in the browser. Row-level sources are in [the audit CSV](../audit.csv).

## Test on the original requests

The test froze [13,175 candidates](candidates.json.gz) from YouTube and YouTube Music: 9,795 for 230 pending requests and 3,380 for 95 references. Search used the local index. Selection hid expected answers, user rules, and reference album and duration. `previous` is the capture’s first result, not proof of a download.

The set of [636 references](references.json) from 32 artists joins title, credit, and album across the audit and catalogue index and requires unique YouTube and Apple IDs. The [sample](sample.json) uses up to three titles per artist, ordered by SHA-256 of the ID, with the Marcos Witt case explicitly included. This is a catalogue reference; multiple publications may contain one performance.

| Selector on 95 references | Exact ID | Other ID | Review | Exact among selected |
| --- | ---: | ---: | ---: | ---: |
| Earlier heuristic · 9aab019 | 49 | 35 | 11 | 49/84 (58.3%) |
| Current heuristic · fce3b7c | 49 | 35 | 11 | 49/84 (58.3%) |
| Current with Decider | 43 | 22 | 30 | 43/65 (66.2%) |
| Current with Kev | 46 | 22 | 27 | 46/68 (67.6%) |

**The heuristic recovered more exact IDs overall.** Kev had the highest exact-match share among automatic choices. A different publication ID may contain the same audio. The three-case gap between models is small and does not justify changing the default provider. Both code revisions chose the same result for all 325 requests. This isolates selection on fixed results and excludes network, cache, and acoustic-analysis changes.

93 of 95 reference IDs were recovered; filters excluded 14. Nine had weak titles, two lacked titles, two lacked guest confirmation, and one was detected as a full album. 79 were in the top 20 and 77 in the top 4. “Stage” in [comparison.csv](comparison.csv) identifies each case. Eleven of the 93 had published duration differing by more than five seconds from the index. Restricting to the other 82 leaves the same correct counts: 49, 43, and 46. This sensitivity check still does not certify acoustic identity.

| Requests without initial reference | Proposed | Review | Reached model¹ | Questions |
| --- | ---: | ---: | ---: | ---: |
| Current heuristic | 21 | 209 | 0 | 0 |
| Decider | 8 | 222 | 25 | 119 |
| Kev | 12 | 218 | 25 | 115 |

¹ Distinct requests reaching inference in the normal pass. The other 205 failed preselection. For references, 94/95 reached each model. Decider received 817 questions and Kev 801. The 325 requests were also repeated with reversed input order and no answer reuse; no method changed its choice.

The eight proposals shared by both models include “Digno Eres” and “Todo Mi Corazón,” which were added. Six remain pending. Row 848 could be “A Sus Pies” or “Estar a Tus Pies.” Row 1063 selected a third-party “Esperando En Ti,” but the eight-track [album listing](https://www.youtube.com/watch?v=VFacjLP2tTE) has no track by that name. Rows 466, 786, 867, and 1044 have edition, standalone-track, or credit uncertainty. “Alza Tu Voz,” “Cuán Grande,” and “El Shaddai” had no eligible candidate before inference.

## Independent controls

- **[Reviewed titles](adjustments.csv).** The same candidates were rerun for 12 requests. For the three with cross-checkable catalogue IDs, both models improved from 1/3 to 3/3, mainly for Oscar Ruíz and Danilo Montero. This diagnostic was designed after inspecting cases and does not estimate general performance. The other nine titles still lack a unique reference ID.
- **[De Gloria en Gloria](control.csv).** Both models chose [the Spanish version](https://www.youtube.com/watch?v=E_ryat31qT8) in the real capture. Since it did not include [the Portuguese version](https://www.youtube.com/watch?v=0O2XfbxNIPc), the case was repeated with all four options from `tests/selection_cases.json`, including remaster and instrumental. Both orders chose the same ID without using the user’s saved veto.

## Remaining work

The 218 pending requests include 103 unconfirmed, 64 with another credit, 31 possible album names, 7 third-party clues, 6 edition uncertainties, 6 title uncertainties, and one ambiguous collaboration. Lack of supporting evidence does not prove a song does not exist.
