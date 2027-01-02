---
name: Andrew-Aparche__browser-file-upload
description: Upload a local file to a web page through Chrome browser automation WITHOUT opening the OS file picker — locate the page's hidden <input type="file"> element and inject the file straight into it. Use this whenever a browser task involves attaching, uploading, or posting a file, image, or video to a website (Instagram, Notion, Google Drive, Gmail, admin panels, job boards, any "Choose file" / "컴퓨터에서 선택" button or drag-and-drop dropzone), and especially the moment a click on an upload button leaves the session stuck behind a native dialog.
---

# Browser file upload without the native picker

## Why this technique exists

A page's visible upload button opens the operating system's file picker. That
dialog lives outside the browser, so `computer` clicks and `read_page` cannot
see it, and every browser tool call hangs until a human dismisses it by hand.

Almost every upload control on the web is a styled `<label>` or `<button>`
layered over a hidden `<input type="file">`. Writing a file straight into that
input fires the same `change` event a real selection would, so the page advances
normally and no dialog is ever created.

**Never click the upload button. Find the input and inject into it.**

## Procedure

### 1. Resolve the file's real path

`file_upload` accepts only paths this session is permitted to read. The path
that reliably works is the **original attachment path**, not a copy you made.

```bash
find /root/.claude/uploads /mnt/user-data/uploads -type f -newermt "-1 day" 2>/dev/null
```

Copies placed elsewhere (for example a working directory) are commonly rejected
with *"only files this session is allowed to read can be uploaded"*. If that
error appears, do not debug permissions — go back to the original path, or drop
to Fallback A below.

### 2. Open the upload UI, but not the picker

Click whatever reveals the dropzone (a "+ Create" menu, an "Attach" icon, a
"New post" entry). Stop there. Do **not** click "Choose file" / "컴퓨터에서 선택"
/ "Browse" — that is the button that spawns the dialog.

### 3. Find the input

```
find  query: "file input in the <name of the dialog you just opened>"
```

Pages usually expose several file inputs at once — profile photo, story upload,
banner, post composer. `find` describes each one's location; pick the one whose
description names the dialog currently on screen. Choosing the wrong ref uploads
to the wrong place silently, which is much harder to notice than an error.

### 4. Inject

```
file_upload  ref: "<ref from step 3>"  paths: ["<absolute path>"]
```

Multiple files go in one array (carousels, batch attachments). Combined size
must stay under ~10 MB.

### 5. Verify before moving on

Wait 2–3 seconds, then screenshot. Sites validate dimensions, format, and
duration after the `change` event and can reject a file while leaving the UI
looking untouched. Confirm the preview actually rendered before clicking Next.

## Fallback ladder

Work down this list only when the step above fails.

**A — `upload_image` by id.** Same injection path, different source. Takes an
`imageId` (a prior `computer` screenshot, or an image the user attached) plus
the same `ref`. Use it when a disk path is rejected but the image is already in
the conversation.

**B — `upload_image` by coordinate.** Synthetic drag-and-drop onto a visible
dropzone. Use for editors that accept drops but expose no file input at all
(Google Docs, some WYSIWYG editors, canvas apps).

**C — Screen control of the native dialog.** Last resort, and it carries a trap:
the dialog runs on the *user's computer* and can only see that computer's
filesystem. Files in this cloud container do not exist there. Write the file to
a connected folder with `device_commit_files` first, then drive the dialog
(`cmd+shift+G` → type the path → Enter). If the file cannot be placed on the
user's machine, this fallback cannot work — say so rather than looping.

## Worked example — Instagram post

Verified end to end on instagram.com, twice:

1. `resize_window` to about 1100×800. Narrower windows render Instagram's mobile
   layout, which has no sidebar create menu. (Very large sizes are refused when
   they exceed the physical display — 1100×800 is a safe floor on a 13" laptop.)
2. Sidebar **만들기 → 게시물**. The "새 게시물 만들기" dropzone appears.
3. `find` → "file input in the create new post dialog" → one ref.
4. `file_upload` with the original attachment path.
5. Crop step: the default is a 1:1 crop, which silently cuts the top and bottom
   off a 4:5 image. Open the aspect menu (bottom-left expand icon) and choose
   **원본** unless a square was intended.
6. Filter step → **다음**. Caption: click the field, then alternate `type` and
   `key: Enter` for line breaks. A hashtag autocomplete dropdown will open; it is
   harmless — click 공유하기 directly rather than pressing Escape, which closes
   the whole composer.
7. Confirm "게시물이 공유되었습니다", then reload the profile and open the post to
   verify the caption rendered as intended.

## Pitfalls worth remembering

- **A rejected path is not a permissions bug.** Use the original attachment path.
- **Several file inputs per page is the norm.** Read `find`'s descriptions.
- **Injection succeeding ≠ upload succeeding.** Always screenshot after.
- **Tab ids die between turns.** If a call returns "Tab … no longer exists", call
  `tabs_context_mcp`, take the new id, and re-apply the window size.
- **Publishing is a side effect.** Injecting a file is reversible; clicking the
  final Post/Send/Share button is not. Have the user's explicit go-ahead for that
  last click, and read back the caption or message you are about to publish.
