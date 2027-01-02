---
name: safari-plaud-upload
description: "Upload audio files to Plaud via Safari. Use when the user asks to upload a recording to Plaud or add tracks to a Plaud folder. Upload only: it does not start transcription."
allowed-tools:
  - Bash(safari-browser documents *)
  - Bash(safari-browser get *)
  - Bash(safari-browser snapshot *)
  - Bash(safari-browser click *)
  - Bash(safari-browser upload *)
  - Bash(safari-browser wait *)
---

# safari-plaud-upload

Upload an audio file to Plaud via the user's already-logged-in Safari session.

This skill stops when the upload is complete. It does not start transcription: the uploaded file waits at 準備生成 / Ready to generate until somebody presses 產生 / Generate and then 立即產生 / Generate now in the Plaud web app. While it waits, tell the user that this step is still theirs.

## When to use

Trigger phrases:
- "upload this recording to Plaud"
- "add this audio to Plaud folder X"
- "send this file to Plaud for transcription" (upload only; say that transcription still has to be started in the web app)

Do NOT trigger for:
- Starting transcription of a file that is already in Plaud → not covered here; the user presses 產生 / Generate and then 立即產生 / Generate now in the web app.
- Querying Plaud transcription status → no skill does this at present; the Plaud web app shows it.
- Downloading transcripts → `plaud-mcp-connector:plaud-download` does this, for the recordings or the range of dates that the user names.
- Chrome / non-Safari browser automation → use a Chrome-based tool.

## Preconditions

The user MUST satisfy all of these before the playbook runs:

1. **Logged in**: A Safari tab is open on `app.plaud.ai` (or the current Plaud web app origin) and the user is signed into their own Plaud account. If you see a login/SSO page, STOP and ask the user to sign in manually; do not type credentials.
2. **Target folder known**: The user has either (a) already navigated to the destination folder in that tab, or (b) told you the exact folder name to use.
3. **File on disk**: The audio file exists at a known absolute path. Supported formats follow Plaud's current restrictions (commonly `.mp3`, `.m4a`, `.wav`; confirm via Plaud's UI if unsure).
4. **No modal sheet blocking the tab**: Close any Plaud first-run tour, banner, or subscription prompt before uploading.
5. **Profile known**: Safari can have windows of another person open, and `--url plaud` finds their Plaud tab as well. "Before the First Command" of the main skill says how to find out which profile is the user's. When no profile is set for safari-browser and Safari has several, give `--profile "<profile>"` with every command below.

## Steps

Run each step and check the expected result before moving on. Target the Plaud tab explicitly with `--url plaud` so nothing depends on which Safari window is frontmost.

1. **Verify the Plaud tab is reachable**
   ```bash
   safari-browser get url --url plaud
   ```
   Expected: a URL on the Plaud origin. If multiple Plaud tabs exist, safari-browser fails with `ambiguousWindowMatch`; ask the user which one, read its `window_id` and `tab_in_window` from `safari-browser documents --json` (with `--profile "<profile>"` when Safari has several), and give `--window-id W --tab-in-window N` in every step in place of `--url plaud`. The two cannot be combined.

2. **Snapshot the page to find the upload control**
   ```bash
   safari-browser snapshot -i --url plaud
   ```
   Expected: a list of `@eN` refs including a clearly labelled upload button (text such as "Upload", "+", or a plus-icon affordance near the folder content area). Note the ref of the upload trigger. Before you click or upload anything, check that the account or the folder on the page is the user's; when you cannot tell, ask.

3. **Click the upload trigger**, only when the page has no file field yet
   ```bash
   safari-browser get count "input[type=file]" --url plaud
   ```
   Above 0, go on with step 4. With 0 the click is needed, and it can open a file dialog in front of the user's work: say so, and wait for the user's agreement. Then:
   ```bash
   safari-browser click @eN --url plaud
   ```
   Expected: an in-page drop zone becomes visible. When a file dialog opens instead, let the user choose the file there and go on with step 5, or close it and count again. Do not attach a file that the page has taken already.

4. **Attach the file**

   `FILE` is the absolute path, set in single quotes (`FILE='/path/a b.m4a'`; a `'` in it is written `'\''`). A file of up to 10 MB goes in without a file dialog, and Safari stays where it is:
   ```bash
   safari-browser upload --js "input[type=file]" "$FILE" --url plaud
   ```

   Only for a larger file, or when the page does not take that one, use the native file dialog. It needs the Accessibility permission and brings Safari to the front, and nobody may type or copy until it is done, so say why it is needed; a hook of the plugin asks the user before it runs:
   ```bash
   safari-browser upload --native "input[type=file]" "$FILE" --url plaud
   ```
   Expected: the filename appears in Plaud's upload progress list or in the current folder's item list.

5. **Wait for upload to complete**
   ```bash
   safari-browser wait --js "document.body.innerText.includes('<the status>')" --timeout 120000 --url plaud
   ```
   `<the status>` is the one that Verification expects after an upload, in the language of the page. `--timeout` is in milliseconds, 30000 without it; give more for a large file. Expected: exit 0. Another file in the list can have that status already, so a fresh snapshot has to show it at this one.

## Error handling

- **`ambiguousWindowMatch`**: The user has multiple Plaud tabs. Ask which one, and name it as in step 1.
- **The page stays empty, with the warning `the page is hidden`**: its tab is not the one that the window shows. The main skill says what to do.
- **File picker opens but upload is silent**: The element targeted by `input[type=file]` was wrong. Re-run `safari-browser snapshot -i --url plaud`, find the `<input>` with `data-testid` or `accept="audio/*"`, and retry.
- **Upload progress stalls at <100%**: Plaud's backend is slow or the file exceeds the current plan's limit. Surface the exact error message from `snapshot` — do NOT retry silently.
- **Quota exceeded banner**: STOP and tell the user; retrying will not fix it.
- **Login redirect mid-upload**: The session expired. STOP and ask the user to re-authenticate in Safari; do NOT attempt to type credentials.

## Verification

Success criteria — ALL must hold:

1. The filename appears in the target folder's item list (visible via a fresh `safari-browser snapshot -i --url plaud`).
2. The upload has finished, and the item's status is not "Failed". An upload that still shows progress has not finished: wait for it, and take a fresh snapshot before you report. Right after an upload the expected status is 準備生成 / Ready to generate: nobody has asked for a transcript yet.
3. No error banner is visible anywhere on the page.

If any criterion fails, report it with the snapshot output rather than claiming success.

Report the result as "uploaded", and quote the status the page shows. Do not report "transcribing" or "transcribed" unless that is the status shown: Ready to generate, or any other status that merely contains the word "Ready", is not a finished transcript. When the status is Ready to generate, say that transcription has not started and name the two presses the user still has to make.

## Gotchas

- **Upload does not transcribe**: Plaud starts no transcript on upload, and nothing on the page reports that as an error. A user who is not told will wait for a transcript that never comes. When the status is Ready to generate, say that Generate has not been pressed.
- **Plan-specific limits**: Free-tier Plaud has lower file-size and duration limits than Pro. A failure on Free may "just work" on Pro without any UI change — check plan tier in Preconditions if uploads keep failing.
- **Folder vs library root**: Plaud treats the library root differently from folders (some uploads to root re-appear only after a manual refresh). Prefer uploading into a named folder.
- **Reactive title resets**: Plaud may reset `document.title` on navigation; a `🟢` ownership marker you set earlier will disappear. This is harmless; do not interpret it as the tab being "lost".
- **Large file memory**: The JS upload path (`--js`) loads the file into a JavaScript `DataTransfer` object and is constrained by the plugin's internal ~10MB cap. Use `--native` for anything larger; if AX is not granted, split the file or grant AX.
- **Two-tab race**: If the user has a second Plaud tab open in another window, a snapshot on the "wrong" one looks valid but clicks go nowhere because the target folder is on the other tab. When in doubt, name the tab with `--window-id W --tab-in-window N` in place of `--url plaud`.
