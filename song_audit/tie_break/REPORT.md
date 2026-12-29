# Automatic Selection When Several Recordings Compete

The December 17 history contains 1,264 distinct requests when the latest attempt per artist/song pair is used: 810 downloads or existing files and 454 failures. Retry duplicates are counted once.

| Last failure reason | Songs | New proposals |
| --- | ---: | ---: |
| Model could not distinguish finalists | 88 | 45 |
| Comparison changed when order was reversed | 40 | 17 |
| Different editions competed | 70 | 23 |
| First result title mismatch and no saved candidate passed filters | 193 | 0 |
| Other identification problems | 59 | 0 |
| DRM protection | 4 | 0 |
| **Total** | **454** | **85** |

Replaying historical decisions produced [85 proposals with their rationale](proposals.csv). 64 matched the audit’s ID and album. Others used catalogue-track credits rather than a repost, agreement between sources on the same album, edition evidence, or album-versus-compilation distinction. Older history omitted some IDs; the local index and same-video cache were used to recover them. Results can differ if cache contents change.

Of 193 requests without a compatible title, only 14 appear under the same artist and title in `song_verified.json`. The earlier audit classified 42 as possible attribution to another performer and 21 as possible album titles. The program keeps the original request when a replacement cannot be justified.

## Local test with the same candidates

Eight cases spaced through each tie group were selected in appearance order. Both models received the same 24 reconstructed candidate groups plus four controls, ran locally on the GPU one at a time, and used the available CUDA setup. Kev’s final run used reduced-memory mode.

| Model | Selections before tie-break | After tie-break | Additional |
| --- | ---: | ---: | ---: |
| Decider 4B v2 | 4/24 | 14/24 | 10 |
| Kev 4B v1.0 | 10/24 | 11/24 | 1 |

Each comparison reuses the same inference responses with and without the tie-break. No previous choice changed ID. Decider and Kev chose different IDs for “Mi Proveedor” and “Detente.” In controls, both chose `E_ryat31qT8` for “De Gloria en Gloria” with multiple options, and both abstained when offered only a Japanese edition, an instrumental, or an unrelated performer.

This sample focuses on failures and measures how many decisions were resolved, not accuracy. Independent labels are needed for accuracy. The local audit also informs the algorithm and is not independent validation. No audio was transferred and the library was unchanged.

## Reproduce

From the repository root, the first command reads [saved answers](answers.json.gz) and reproduces the [per-song comparison](comparison.csv). The second uses local history and available caches. Neither queries models or external services.

```powershell
python -m tools.replay_abstentions --paired song_audit/tie_break/answers.json.gz
python -m tools.replay_abstentions downloads --details
```
