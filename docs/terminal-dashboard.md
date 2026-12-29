# Terminal Dashboard

Run **`ytdl`** or `python -m ytdl_core` to open the launcher. Supported operations open in the dashboard by default when stdin and stdout are interactive. If you provide a command, that operation starts directly.

The normal installation (`python -m pip install -e .`) includes the dashboard. Install NVIDIA telemetry with `python -m pip install -e ".[tui]"`. FFmpeg is required for audio processing; `ffplay` is required to listen to clips.

Choose an operation, a JSON list, and a library folder. Leave the list empty to review the whole library. For downloads, choose the heuristic or a local Decider or Kev model. Set the format, audio bitrate or video height, and worker count. **Browse** opens a file or folder picker. The five recent lists appear at the top. **Backspace** moves to the parent folder. In the folder picker, **Ctrl+Enter** selects the open folder. The form shows list size and validates only fields used by the selected operation. **Ctrl+Enter** starts it. The launcher opens in review mode to prevent accidental downloads. You can skip the form with the commands below.

## Prepare a download

In **Download**, the preview shows the list size, prior failures in the selected library, and how many songs will enter the batch. **Already saved** defaults to skipping existing files (`--skip-existing`). Those files are included in the batch for checking. Change this option when starting the session to process them again.

| Previous failures | Songs included in the batch |
| --- | --- |
| Retry (default) | The whole list, including failed songs |
| Skip | List entries without a pending failure |
| Only failures from this list | Failed songs that are present in the JSON file |
| Retry by reason | Songs without a pending failure plus failures for selected reasons |

In **Reasons**, use the arrow keys to move, **Space** to toggle a reason, **Enter** to apply, and **Esc** to cancel. To add songs without repeating earlier failures, set **Already saved** to **Skip valid files** and choose **Skip** under **Previous failures**. Excluded failures keep their attempts and are left out of resume. The standalone retry operation uses the whole library queue.

With Decider or Kev, the startup screen shows the model, startup stage, and elapsed time before opening the dashboard. The first load may take several minutes. The indicator moves while waiting for the local server. It is hidden with `--quiet` or when output is redirected.

The dashboard shows the current list, processing state, and a detail inspector. Candidate results can change as source listings change.

## Choose how to start

Commands use the usual output directory. If your library is elsewhere, add `--output "path"` to each run.

| Goal | Command |
| --- | --- |
| List commands | `ytdl help` |
| See a download example and options | `ytdl download --help` |
| See grouped options and version | `ytdl --help` and `ytdl --version` |
| Review the whole library | `ytdl review` |
| Review alerts and failures from a list | `ytdl review song.json --review-scope partial` |
| Review a whole list, including verified entries | `ytdl review song.json --review-scope full` |
| Prioritize conflicts from a list | `ytdl review song.json --active-review` |
| Search without downloading audio or starting models | `ytdl search song.json` |
| Verify files and create reports | `ytdl verify song.json --report json --report csv` |
| Download with local Decider | `ytdl download song.json --decider --skip-existing` |
| Process prior failures with local Kev | `ytdl retry --kev --skip-existing` |
| Resume an interrupted batch | `ytdl resume --output ./downloads` |
| Audit library state | `ytdl audit --output ./downloads` |
| View historical timings | `ytdl performance --output ./downloads` |
| Compare two local files | `ytdl compare track.mp3 reference.flac` |
| Download a URL in linear mode | `ytdl url "URL" --limit 1` |
| Verify and re-download damaged or missing files | `ytdl repair song.json` |

### Choose a recording in the list

Each artist can have plain-text titles and objects with a `title` field. Other fields are optional.

```json
{
  "Marcos Witt": [
    "Tu Fidelidad",
    {
      "title": "De Gloria En Gloria",
      "album": "Tú y Yo (En Vivo)",
      "edition": "Live in Spanish",
      "youtube_id": "E_ryat31qT8"
    }
  ]
}
```

- `album` requires a matching album name in metadata, ignoring case and accents.
- `edition` requires the edition description to appear in the title or album. For example, `"Live"` also matches `"En vivo"`.
- `youtube_id` pins the 11-character video ID. When present, album and edition describe that video. If it is rejected, unavailable, or fails to download, another video is not selected automatically. Command-line duration limits still apply.

List criteria take precedence over earlier preferences. Saved rejections remain in effect. `--skip-existing` checks recorded metadata before skipping a track with recording criteria. These fields are also saved when resuming a batch or retrying a failure and are kept with `--update-json`.

**Repair may delete files that fail verification.** Run `verify` first to inspect the diagnosis. `--update-json` replaces the input file with per-song state. Use `--report` to create separate reports.

Classic syntax remains available. For example, `ytdl --file song.json --dry-run` is equivalent to `ytdl search song.json`. Put the file after the command or use `--file PATH`. You can also use `--data` with JSON or `--profile NAME`. Timeouts, sources, and worker counts are validated after combining profile values with explicit options.

The batch **starts when the dashboard opens**, except in review mode. Identical requests for the same artist are processed once. A simulation queries sources and may update the cache and local history. A download uses the regular engine. Add `--decider` or `--kev` to use the configured local provider.

## Audit requests

Press **6** or open **Requests** in the top bar to review the 181 requests [on hold](../song_audit/review_200/pending.csv). Filter by reason or status and use the arrow keys to move between rows. The detail view shows the audit explanation and available references.

Press **/** to search by title or artist, **F** to toggle unreviewed rows, and **C** to copy references in terminals that support OSC 52. **Enter** opens the editor. **I**, **L**, **X**, and **S** open it with the identified, listed, rejected, or deferred status. **Ctrl+Enter** saves and moves to the next row. **Ctrl+S** saves and stays on the current row. Notes are retained even for **Unreviewed** entries. The editor warns about duplicates; **E Export** shows how many new entries will be added. A question mark means the base list could not be read.

In the editor, set a resolution to identified, already listed, rejected, or deferred. For the first two, record which track matches the request. To reopen an item, choose **Unreviewed** and save. Decisions are recorded in the selected library’s `.ytdl-history.sqlite3`. Reopening the inbox for that library restores filters and the last selected row.

Before marking a song **Identified**, review the artist and title. Identifications saved before these fields were added use the request’s artist and title until edited. Press **E Export** to preview identified additions from the whole inbox. The **Will be added** and **Duplicates** tabs show each group. For duplicates, the panel indicates whether an entry already exists in the base list or is repeated in the proposal.

Press **Enter** in the preview to save `song.proposal-*.json` in the library folder. Open it like any other list in the dashboard. **Esc** returns to the inbox without exporting; `song.json` is unchanged.

## Parallel jobs

During a download, press **W** to show active songs without scanning the whole list. Press it again for waits, retries, and stalled jobs. The next two presses show failures and the full queue. **Enter** keeps a detail view open after its song leaves the filter. **Esc** returns to the list. These views can be combined with text search.

- **Capacity.** At 110 columns by 31 rows or larger, each bar shows assigned jobs and the current limit. `3/4 of 8` means three jobs in a stage that allows four of the configured eight. A reduction lets already admitted jobs finish. A retry can hold a slot while waiting. The in-progress total excludes these waits. AI uses search slots.
- **Queue.** The first stage includes songs waiting for admission. Other stages count songs waiting to move on or receive resources. The time on the right is the stage’s average processing time. In wider windows, `+` shows average time waiting after the previous stage.
- **Alerts.** A full stage with a queue for five seconds is shown at capacity. A song with no changes for 30 seconds appears in the waits view. Long inference may trigger this alert without being stuck. HTTP 429 retries and capacity reductions caused by CPU, RAM, or VRAM pressure are shown separately.
- **Speed and remaining time.** Speed stops accumulating during a wait or after four seconds without progress. Without a known size, received bytes are shown. Batch estimates use up to 60 seconds of recent activity, exclude admission pauses, and require at least three seconds and two recent results.
- **Small windows.** The panel summarizes groups as Search, Verify, Download, and Post. Press **Enter** to see a song’s detail. **Z** gives the table more room. During event bursts, the visible log prioritizes alerts and recent lines. The detail view retains recent history.

To run a download with eight search and download workers, use `ytdl download song.json --workers 8 --skip-existing`. This starts downloads. To set each stage, use `--stage-workers 8 3 6 2` for search, verification, download, and post-processing. Library verification has its own pool. `--dry-run` remains sequential. The [offline load test](evaluations/phase-11.md) runs all four stages in a temporary directory.

## When the model is unsure

If two finalists pass individual checks and the model abstains, the downloader compares credits, album, edition, and duration. It can also resolve an edition conflict when that is the only blocker. The inspector shows the tie-break reason and warns if search ran out of candidates before asking the model.

The same audio may appear on multiple channels or albums. A channel identifies who published the track; performer credits are evaluated separately. If the catalogue supports two releases of the same edition, either can be selected. When evidence points to both the artist’s album and a later compilation, prefer the artist’s album. Conflicting evidence about performer, language, or performance leaves the song pending.

If `song_audit/audit.csv` exists, the program checks confirmed entries with the same artist and title, a YouTube ID, and another catalogue source. If search finds no eligible candidates, it can look up that ID’s metadata and reapply filters. Use `--catalogue-references file.csv` to choose another report or `--no-catalogue-references` to ignore it. Manual choices remain the highest priority.

To apply the new selection to saved failures without processing the whole list again, run `ytdl retry --decider --skip-existing`.

## Choose a recording without stopping the batch

From **Downloads**, correct a failed search or selection as soon as its song appears as failed. Other songs keep moving while you listen to options and download the one you prefer.

1. Press **E** to show failures and select a song. Use **[** and **]** to browse candidates in the inspector and **A** to select the visible candidate. Press **C**, or **R** while the batch is running, to compare first.
2. The table shows title, performer or channel, duration, source, and score. **Up** and **Down** change recording A. **1** plays A, **2** plays B, and **Space** stops playback. Press **D** to view available evaluation details. Warnings help distinguish versions and covers.
3. If candidates are missing, press **S**. The search field opens automatically after an empty search. Enter a query or leave it empty to broaden the search across configured sources. The requested name in your list is kept.
4. Check the channel and ID. **Enter** selects the row; **A** or **B** selects a detail card. **R** or a second **Enter** opens confirmation. Press **Enter** to confirm or **Esc** to cancel. In Downloads, **Ctrl+D** directly downloads a failed song without a file using the selected candidate or active row.
5. A row leaves **Failed** when it enters the manual queue. Press **E** to return to all songs. You can keep choosing while earlier selections process. A saved recording appears as **Verified**. If it fails, it returns to **Failed**.

Each choice reserves the next available slot for its source. The panel processes one manual choice at a time and respects the batch’s download limit. It tries only the recording you selected and keeps applicable file, duration, and fingerprint checks. If a destination file already exists, the active selection keeps it. Deliberate replacement remains available from review with a backup.

Approved selections are saved in the song rules. YouTube selections pin the ID; other sources need an ID or public track page. If the batch ends while you compare, the panel can finish the choice from the same screen.

## Understand failures

In **Downloads**, press **/** and type `403` to find access denials. At 110 columns or wider, the summary also shows how many batch songs have that error. Open the inspector with **Enter** to check the selected ID.

| Status | Meaning |
| --- | --- |
| No results | No valid candidates. Open **C** and try another query. |
| HTTP 403 | The server denied access. If an ID is already selected, selection finished and download failed. |
| No selection | Candidates did not pass verification. Review the detail reasons. |
| AI error | Model evaluation failed. |
| DRM | The source reported protected content. |

**Search at capacity** means workers are busy and songs are waiting. It does not explain an HTTP error by itself.

In PowerShell, run `.\.venv\Scripts\ytdl.exe` to use the project environment instead of another system installation. To diagnose an interrupted batch with two simultaneous downloads, use `.\.venv\Scripts\ytdl.exe resume --decider --stage-workers 4 2 2 2`. Lower concurrency is a diagnostic; a 403 may persist. `resume` continues pending work; `retry` processes all failures in the queue.

## Network controls and recovery

Network adaptation is enabled by default for list downloads. In `ytdl download song.json --stage-workers 8 3 8 2 --skip-existing`, the third value sets a maximum of eight simultaneous downloads. CPU and memory pressure can reduce pool capacity. Each source is regulated within that pool. `--fixed-workers` disables concurrency changes but keeps protective pauses and retries.

In **Downloads**, the **Network** line shows source, active transfers, current and maximum limits, and attempt results. One song can have multiple attempts. The header failure count includes only final results. Total speed remains in the header. The full line appears at 110 columns and 31 rows; a two-row view summarizes the limit or pause under **Activity**. A one-row view and simple mode hide these details. **Activity** records limit changes, pauses, and recovery.

- **Network wait** means waiting for a slot or recovery probe. Two network failures among the last five attempts halve the limit. Every four consecutive successes increase it by one. Existing transfers can finish when active work exceeds the new limit.
- **Pause** follows three consecutive failures or HTTP 429. One probe is allowed after 15 seconds. A network failure doubles the wait up to two minutes. An isolated HTTP 403 is saved for the end.
- **At the end** keeps the selected video. Connection resets, timeouts, and 5xx errors allow a retry with random backoff and, if needed, one final attempt after the batch. Search and model selection are not repeated. The retry queue receives the song’s final result.
- **Resumed** means a partial transfer continued. Incomplete downloads live under `.ytdl-parts` in the output folder. The key includes artist, song, URL, quality, and format. If the server rejects the range, yt-dlp may start over.

See the [comparison with 49 recordings](http-403-test/adaptive/README.md).

## Review before accepting a song

1. In **Downloads**, select the song and press Enter. Compare the requested title with the published title, channel, duration, album, and ID. Visible signals depend on metadata returned by each source.
2. Press `[` and `]` to compare candidates. The chosen recording may differ from the first row. Browsing suggestions changes only the view. Model score ranks candidates; acceptance probability appears separately when calibration is available.
3. After the batch, open **Review**. Press **L** to play or stop a local file clip. The default is 12 seconds and can be changed with `--review-clip-seconds`.
4. Press **A** to accept or **X** to reject. **Enter** confirms and **Esc** cancels. The correction applies to the local recording and is saved in selection rules. Rejection keeps the file and records the decision. On a row without a file, **C** lets you choose a recording. Corrections are enabled after a batch, outside simulation and verification.

### Continuous review

Choose **Review library** in the launcher and optionally select a JSON list. If the list is blank, the whole library is used. Change scope with **B** in **2 Review**.

| Scope | Included songs |
| --- | --- |
| **Partial** | Recordings with alerts, missing files, and failed downloads, including entries present only in the retry queue |
| **Full** | All of the above, previously verified or user-selected recordings, other downloads, and list titles without a record yet |

The form and the review tab after a download start in **Partial**. The `ytdl review` command opens **Full** in the dashboard. Limit it with `--review-scope partial` or `--review-only-suspects`.

The detail view shows a reason and recommended action. **Enter** retries a confirmed version after a temporary failure, searches alternatives after a source failure, or opens comparison when a decision is needed. If you already confirmed the local file, **Enter** marks the detail as seen and advances. **I** opens full detail; **C** opens comparison on any editable item.

Comparison prioritizes edition, album, and duration differences. **1** and **2** switch clips. **D** opens full evidence and model details. Press **A** or **B** to choose, then **Enter** to confirm. If a failed song has no file, **Ctrl+D** also opens that dialog. **S** lets you adjust the query when suggestions are insufficient. The panel prepares candidates for the next song while you review the current one.

After choosing another version, you can keep reviewing while it downloads in the background. Changes run one at a time in the order confirmed. A song counts as reviewed when its new version is verified and saved.

- **J** shows active downloads, waits, and failed changes. Press **J** again to restore your filter and position.
- **Ctrl+E** retries eligible failures in the current scope when a version is already confirmed. Songs that still need a version choice remain under review.
- **Ctrl+X** discards the whole song from Review or comparison. Choose **No satisfactory version** or **I no longer want this song**. Both decisions are saved in the library, keep any local file, and exclude the song from TUI downloads. Under **D Reviewed**, press **S** or **Enter** to reopen it. **X** rejects a local recording or opens the discard dialog if no file exists.
- If a replacement fails, the previous file is kept and the song returns to the list. Press **C** to choose another version.
- Press **Q**, then **P** to save the queue and close. Press **Q** and **Enter** to wait for jobs to finish before closing. If one fails during the wait, the panel stays open. **Esc** returns to review.

Each confirmation is saved to `.ytdl-history.sqlite3` before advancing. If the program is interrupted, pending versions are restored when Review opens the same output folder, even with a different list. Order, format, and quality are retained. An interrupted transfer restarts from the beginning.

If you open **Downloads**, those songs are reserved for review and changes resume after other downloads finish. **Simulation** and **Verification** leave the queue waiting. If the original file or its record changed, the panel keeps the file and shows the conflict under **J**.

Review organization shortcuts:

- **N** marks a detail as seen without accepting or rejecting its recording.
- **S** defers a detail and moves it to the end of the queue. On a deferred or reviewed item, **S** returns it to the queue.
- **E** shows failures; **D** shows reviewed items. **F** changes the filter. **Reason** groups unresolved cases.
- **Ctrl+R** asks for confirmation before resetting progress for the selected group. Files, history, and selection decisions are kept.

The library stores progress by list in `.ytdl-history.sqlite3`. Both scopes share marks. Reopening a list restores the available position and deferred items. If the file, recording, or result changed, the detail returns to the queue when applicable.

**V** enables quick review. In this mode, **A** and **X** save without confirmation. **U** undoes the last seen, accepted, or rejected mark from this session if the detail, file, and rules are unchanged. The history records the correction. File replacements keep their own confirmation and backup. **O** enables automatic playback when advancing or moving with the arrow keys. Only local files play. Both modes are off by default.

## Compare and correct a recording

The comparison panel shows the selected recording beside an alternative, with source metadata and matching signals. A dash means the source did not provide that value.

1. Select a song and press **C**. A local file appears in A. Comparison is available from Downloads, Review, Library, and History. If the song is currently **Failed**, you can choose from these views while a batch is running. Active rows, Verification, and Simulation allow read-only inspection.
2. **≠** highlights differing values; fields missing from both cards are hidden. **F** pins A while browsing alternatives in B. Change A with `[` and `]`, and B with the left and right arrows. If there are too few candidates, the search field opens. Press **S** to open it at any time. Enter with an empty field broadens search across configured sources. You can also enter a YouTube query. Comparison keeps the originally requested artist and song.
3. Press **1** or **2** to play an A or B clip. Space stops playback. You can switch cards while the other is playing. If the player closes at startup, the panel retries once. Changing clip or stopping cancels a pending retry. Local files play from disk. Listening to YouTube obtains a temporary audio link; availability depends on the source and video restrictions.
4. Press **D** to view available questions and answers, including model votes when finalists were compared. Vote letters show the order presented to the model. Original questions are available only for evaluations saved with this version. Manual searches use the heuristic. Press **D** to return.
5. Choose a card with **A** or **B**, press **R**, and confirm with **Enter**. Confirming the local file accepts it without another download. **N** returns without choosing or adding rejections.

After confirming a YouTube video, the panel downloads only the chosen ID to a temporary folder. If it fails, the previous file is kept. If it passes checks, the old audio and its record are saved in `.ytdl-backups/original-…/` inside the library. The new recording is marked manually verified and its ID is pinned for future searches for that song. When ranking signals are available, the correction preserves them for later training.

## Resume a batch

When closing with **Q**, let active songs finish. Run `ytdl` again, choose the same library, and select **Resume pending**. The pending list from the last interrupted batch and its format are restored. Choose the model and quality again. Resume skips recorded existing downloads. Handle failures with **Retry failed**. Resume applies to dashboard download batches; it does not restore advanced CLI options, credentials, or byte-level transfer state.

## Controls

Download, replacement, review, retry, and exit dialogs open with their primary action selected. **Enter** confirms and **Esc** cancels. Use **Left** and **Right** to change the button before pressing **Enter**.

| Key | Action |
| --- | --- |
| `1` to `6` | Downloads, Review recordings, Library, History, Settings, and Pending requests |
| `V`, `O` | Toggle quick review and automatic playback |
| `B`, `D` | Change review scope or view reviewed details |
| `J` | View review downloads and errors or return to the previous detail |
| `N`, `Ctrl+R` | Mark as seen without approval or reset progress |
| `S`, `U` | Defer or resume a recording and undo the last decision |
| `G` | Toggle the activity log in advanced view |
| `C` | Open A/B comparison for the selected song |
| `E` | Show failures in Downloads or Review |
| `/`, Enter, Esc | Search, return to the table, and clear the filter |
| `W` | Cycle through active, waiting, failed, and all jobs |
| `F` | Cycle through all, active, alerts, failed, complete, waiting, and skipped |
| `P` | Pause or resume admitting songs; started jobs continue |
| `R` | During a batch, choose a failed recording; after it, retry automatic search |
| `A` | Select visible failed candidate or accept local file in Review |
| `Q` | Exit; active batches ask for confirmation and wait for current jobs |
| `Q`, then `P` | Close with pending review changes and resume them next time |
| `F5` | Reload state and history after the batch finishes |
| Enter, I, Esc | Run recommended Review action, expand inspector, and return to table |
| `Ctrl+E` | Retry Review failures with a confirmed version |
| `Ctrl+X` | Discard the whole song and record the reason |
| `Z`, `<`, `>` | Expand the table or change inspector width |
| `M`, `T` | Toggle simple/advanced detail and change session theme |
| `?`, `Ctrl+P` | Show help and open the command palette |

Each tab remembers search, filters, selection, and scroll position during the session. **Esc** closes detail, clears search, exits expansion, removes a filter, or returns to the previous tab, in that order. The log appears when alerts arrive. **G** opens or closes it.

At widths under 94 columns, **I** opens a full-screen inspector. Below 25 rows, the lower log is hidden. The header shows system usage and, when space allows, download transfer and average inference time for completed songs. GPU and VRAM data refer to the first NVIDIA GPU when NVML is available.

## Data and limits

In **Downloads**, **Library** shows saved state for each song and **Run** shows the current batch result. A song may show **Downloaded ⚠** and **Skipped** at the same time. **Saved** counts files completed in the batch.

**Your choice** means you selected or accepted that recording. The panel checks the song record, rules, and local history. To restore an earlier choice, artist, song, platform, and recording ID must match. A/B comparison marks it **Your previous choice**. An earlier automatic uncertainty no longer requests review, even with `--skip-existing`. Current conflicts, such as a different ID, rejection, or duplicate file, still appear in detail.

**Downloaded ⚠** means the file was saved and there is a signal about the recording to check. The inspector shows that signal and fingerprint status. A disabled or non-matching fingerprint is informational unless another selection or audit signal exists. **Failed** filters failures from this run. **Skipped** includes both existing files and failures excluded at startup. Progress shows how many were left out. To find an earlier skipped failure, search `failed` or its reason with **/** and press **Enter** for detail.

Review shows alerts first. **Unconfirmed** files are offered for optional checking. **No file** means a recorded download is no longer present on disk. **Checked** means the file was reviewed. **Verified** means there is also recording confirmation by fingerprint or manual review.

**Library** reads the output folder state. **Review** is limited to the selected list. **History** stores panel decisions, including simulations, in `.ytdl-history.sqlite3` under the output folder. The view reads the latest 2,000 entries and stores up to 20 candidates per attempt. Human corrections are also kept in the configured rules file. Theme, simple/advanced view, and inspector width are saved per library on exit. The launcher saves list, folder, format, bitrate, and worker count in `.ytdl-terminal.json` in the directory from which the program was opened.

Use `--cli` or `--no-tui` for linear output and `--quiet` to suppress routine messages. Redirected input or output prevents automatic dashboard startup. `--tui` requires an interactive terminal. Local queries, URLs, repair, and `--interactive` or `--select` dialogs use linear output. Resume requires the dashboard.

## Review a decision

In a song detail view, **Decision** summarizes what favored the candidate, how many alternatives were checked, and the most common rejection reasons. When a second search ran, the view shows why and how many new candidates it found. Advanced view includes queries. In a simulation, **Proposed ID** identifies the first option. **Review** means identity or edition still needs confirmation.

To check a library, provide the folder containing `.download_state.json`:

```powershell
ytdl --audit-library --output ./downloads
ytdl --file song.json --output ./downloads --tui --review --active-review
```

The first command creates `selection_audit.json` for the whole folder. The second opens the selected list’s queue and recalculates reasons from current state. Pass the same `--selection-rules` to both commands when using custom rules. One ID can appear in two valid requests. Compare cards with **C** before deciding. See [phase 6 details and tests](evaluations/phase-6.md).

## Acoustic comparison and performance

In the A/B screen, press **H** to compare fingerprints. A remote option is fetched as a temporary sample. The alert shows the result, matching sections, and bit error. A match includes offset. You decide whether to save or reject.

Under **Timings**, distinguish resource waits, transfers, retries, and processing. To see recent batches and the acceptance rate among reviewed recordings, run this in another project terminal:

```powershell
ytdl --performance --output ./downloads
```

See the [phase 7 guide and comparison limits](evaluations/phase-7.md).
