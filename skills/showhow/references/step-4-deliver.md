# Step 4: Validate, render, and deliver

## Validate

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py check composition   # from <output-dir>; the single pre-render gate - fix every error it reports
```

Fix all errors, including contrast failures (WCAG 1.4.3 Contrast (Minimum), Level AA; they gate as errors).
Each contrast finding carries a suggested compliant color; apply it or adjust within the palette and re-run `check`.
The only bypass is `check --no-contrast`, which skips the whole WCAG 1.4.3 Contrast (Minimum) (Level AA) pass; don't use it for real text.
For thresholds, follow the current hyperframes-cli `check` guidance.
Contrast warnings on a caption at the exact moment it fades in are expected; errors are not.
A vertical video ships with no `outside_safe_zone` warning: `check` only warns, so run it on the vertical copy (`work/formats/vertical`, written by `render.py --stills`) and move every text it names inside the safe zone (`design-floor.md`), including text on its way in.

### Intentional overlaps (dialogs, sheets, menus, callouts)

`check` reports `content_overlap` when a dialog or sheet sits over text, even though that's the point.
The `data-layout-allow-overlap` and `data-layout-allow-occlusion` attributes on an overlay or wrapper do **not** clear `content_overlap`.
`data-layout-allow-overlap` does work on the exact text element `check` names, e.g. the `<span>` under an open menu.
What works, in this order:

1. **Don't cover the control that opened it.** Place the dialog below or beside the button the viewer just clicked; it also keeps the click target readable.
2. **Hide what's under an opaque overlay.** While a sheet is fully open, set the covered cells to `opacity: 0` just after it slides in and back to 1 just before it leaves; the viewer can't see them anyway.
   Set opacity on the parent (`.badge`, `.switch`) so the children's own states survive.
3. **`data-layout-ignore`** on small floating annotations (callouts, "not this one" marks) that deliberately overlap the dimmed page.

Other escape hatches that exist: `data-layout-allow-overflow` (intentional ellipsis or clipping), `data-layout-allow-caption-zone`, `data-layout-bleed`.

Then capture key frames and look at them:

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py snapshot composition   # PNG key frames
```

Snapshot every ring moment and every result, in one call, into `work/snap/`:

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py snapshot composition --no-end -o work/snap --at 4.5,16.5,21.5,24
```

Read the contact sheets it writes and **describe every frame in one sentence** (what is on screen, what the viewer should look at) before you judge any of them; a frame you can't describe, or that reads as an empty slide, is a finding.
This stops you from approving a render you didn't look at (from [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing)'s review step).
Then check every frame:
- **The ring sits on the control the narration names**, fully around it, not offset or half off. Crop and zoom any ring you can't judge at contact-sheet size (`ffmpeg -i frame.png -vf crop=w:h:x:y,scale=iw*2:-1 tile.png`).
- The cursor tip is on the target at each click.
- Its label is legible at this zoom.
- Captions, the cursor and any dragged item don't cover it.
- The step counter is visible and correct; no dialog or sheet covers it.
- **No clipped text** in fixed-width pills, callouts, badges or inputs: `check` does not catch text clipped inside a box with `overflow: hidden` or a fixed width. Let labels size to their text (`padding` instead of `width`) where you can.
- **Nothing shows ahead of its content**: `::before` bullets, list dots, icons or borders of a line whose words are still hidden. Hide the whole line, not only its words.
- **A typing caret follows the typed text.** Per-character spans hidden with `opacity` still take up width, so move the caret to the last shown character instead of leaving it inline after the full text.
- **What a step creates stays visible later**: an attached file appears in the sent message, a chosen model in the reply header, a picked workspace in the header.
- **No muddy crossfades.** A plain crossfade between two busy layouts makes a double exposure; stagger it (old content out, then new content in) or dip through the background for 3 frames at most.

Fix, re-run `check`, and re-snapshot only the frames you changed.

## Preview

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py preview composition
```

Tell the user the preview is running and give them the localhost URL.
Ask them to watch it once for accuracy: wrong labels or wrong order are the most expensive mistakes to ship in a how-to.

Don't wait for an answer: render now, and re-render if they find a wrong label or order.

## Render

Render with the wrapper, never `hyperframes render` directly: with `--quiet` a failed render can exit non-zero with no error message and no file.
The wrapper never passes `--quiet`, logs everything to `work/render.log`, succeeds only when this run wrote a non-empty mp4, retries once, and prints the log tail when it fails twice.

Write `captions.srt` first (below): the wrapper takes each scene's settled moment from it.

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/render.py <output-dir>/composition <output-dir>/<video-name>.mp4 --work <output-dir>/work --plan <output-dir>/showhow-plan.md
```

With one format, the wrapper renders the composition as is to `<video-name>.mp4` and logs to `work/render.log`.
With several, it renders each from a resized copy in `work/formats/<format>/`, with its own `work/<format>/render.log`, to `<video-name>-landscape.mp4`, `-vertical.mp4`, `-square.mp4` and `-feed.mp4`.
A promo's teaser, or an update's with a `## Teaser` (`<output-dir>/composition-teaser`), renders the same way, to `<video-name>-teaser-<format>.mp4` (`<video-name>-teaser.mp4` for one format), unless you pass `--no-teaser`; see `references/promo.md`.
`--plan` is optional for a one-format render, but without it (and without `--poster-at`) there is no poster; the wrapper says so.
Each file is loudness-normalised and gets its poster (below) as soon as it renders.
A failing format is named in the error and exits non-zero; the formats that rendered stay on disk, finished, so re-run only the failed one with `--format <name>` (it always writes `<video-name>-<name>.mp4`, next to the others).
**Languages.** With `--lang en,nl`, add the flag: `render.py <output-dir>/composition <output-dir>/<video-name>.mp4 --work <output-dir>/work --plan <output-dir>/showhow-plan.md --lang en,nl`.
The language of `--plan` renders `composition` as given; every other language L renders `composition-L` (and `composition-L-teaser`) from `showhow-plan.L.md`, with `captions.L.srt` next to it, and a missing file stops the run naming it.
Outputs are `<video-name>-<lang>-<format>.mp4` (`<video-name>-<lang>.mp4` for one format) and `<video-name>-<lang>-teaser-<format>.mp4`, each language's logs in `work/<lang>/`.
Run the video gates once per file the wrapper wrote; `captions.srt` and `chapters.txt` are the same for all.

Flags after `--` go to `hyperframes render` unchanged.
When `docker info` succeeds, prefer `-- --docker` for the final render: the same pinned Chrome and ffmpeg every time, so a re-render matches the one that was checked.
The first Docker render builds the image (a few minutes); if it fails, render locally and say so.
After a successful render the wrapper normalises the soundtrack in place to -16 LUFS integrated and -1 dBTP true peak (two-pass ffmpeg `loudnorm`, AES TD1004), copying the video stream, and prints the measured input loudness; put that line in the delivery report.
If normalisation fails it exits non-zero and leaves the rendered mp4 as it was: report the log tail rather than shipping it un-normalised.
`--no-loudnorm` skips it, only when the user asks.
A video without an audio stream, or with a silent one (`--no-voice --no-music --no-sfx`), is skipped with a note.
If the wrapper fails twice, check free disk space (`df -h .`; a render needs a few GB of scratch) and report its log tail to the user instead of retrying further.

Add `-- --quality draft` for faster iteration, `-- --quality high` for final delivery.

**Layout changes need screenshot capture.** Fast `drawelement` capture (the render log's summary says which capture ran) drops tweens of layout properties such as `height` and `width`: a row that grows to show an attached file stays closed, a slider fill stays put.
Snapshots use screenshot capture, so they look right while the mp4 is wrong.
When the composition tweens `height`, `width`, `top`/`left` or padding, add `--no-fast-capture` to the wrapper (it passes `--experimental-fast-capture=false`).

**Check the mp4, not only the snapshots.** Pull frames from the rendered file at every ring and result moment into one sheet and look at it:

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/frame_sheet.py <video-name>.mp4 --overlays work/rings.overlays.json --at 5.5,88 -o work/check.jpg
```

Add `--crop x,y,w,h` (video pixels) to zoom every frame on one region when a ring is small.
A ring that shows in snapshots but not in the mp4 is a renderer problem: bake it into the still (step-3-compose.md, "Screenshot videos") rather than trying render flags.
`HF_STATIC_DEDUP=0` disables static-frame dedup if you suspect frozen frames.

### Listen to the mp4 (optional, earshot)

Skip this section without comment when `earshot` is not on `PATH` or the video has neither music nor SFX.
Loudness is already normalised by the wrapper; earshot is for timing and masking.
[earshot](https://github.com/Leonxlnx/earshot) measures the rendered soundtrack; it does not judge taste.
Pass every SFX `data-start` from `index.html` as cues, so it reports where each one actually sounds:

```bash
earshot measure <video-name>.mp4
earshot timeline <video-name>.mp4 --cues "2.6,2.8,9.4" --out work/timeline.json
```

For a 45 s video, `measure` takes about 20 s and `timeline` about 50 s (most of it model loading), so run both once per render, not per fix.
Trust its measurements (loudness, true peak, onsets, offsets, gaps); treat its event tags (`VOICE?`, `WHOOSH?`) as hints.
Read the summary line `Sync to N cues: X% have an onset within 40 ms` and every row marked `<- CHECK`, then fix and re-render when:
- **The voice sits under the music or an accent** after normalisation (the wrapper pins the total at -16 LUFS, so a loud accent pulls the voice down): lower that accent or the outro music.
- **A click or accent cue reads `near` at +40 ms or later**: the file has leading silence; trim it (`ffmpeg -af silenceremove=start_periods=1`) or move the clip earlier.
  Typing ticks overlap each other and the voice, so ignore `near` inside a typing run.
- **A click or accent cue reads `no onset ... <- CHECK`**: the clip is missing, muted or masked; check its `src` and volume.
- **A `GAP` mid-video that the plan didn't ask for**, or the loudest section sitting under narration (ducking didn't apply).

Skip `earshot critique`: it scores against launch films, which a voice-led how-to is not meant to match.
Add the share of cues within 40 ms to the delivery report, next to the wrapper's loudness line.

## Pick the poster frame

The poster is the still shown before the video plays.
For instructional videos the best poster is the **title card** over or beside its subject (how-to: the goal line on the product's screen; update: "What's new in [version]"; explainer: the split opening), or the finished result with the title over it.
Pick a settled moment: text fully in, not mid-transition, and no caption on screen (half a sentence under the title looks broken as a thumbnail).
A poster that is only a line of text on a plain ground is a composition fault, not a poster-time fault: the first scene shows the subject beside its line (`step-3-compose.md`, "First frame and first second"), in every format's own layout.

The render wrapper makes it: for each mp4 it writes `<same name>.jpg` from that file's own frame, so a vertical or square file gets its own layout.
The moment is the settled moment (0.1 s after the last caption cue ends) of the first scene that holds without voice and has no caption from any scene on screen; usually scene 1, the title.
Then it bakes the jpg in as frame 0, after the loudness pass (the bake copies the audio), replacing only the first frame's pixels; duration, frame count and audio stay the same.
For another moment (the finished result with the title), run the same render command with `--poster-at <seconds>`: when the composition has not changed since the render, it only re-takes and re-bakes the poster, with no new render.
Look at each jpg.

When every scene is voiced to its end, the wrapper prints a WARNING and falls back to scene 1 just before its first caption (frame 0 when that caption starts at once), which may catch the title mid-entrance.
Look at it; if it is weak, make a caption-free poster from a copy with the captions hidden, and bake it over frame 0 (from `<output-dir>`):

```bash
cp -r composition work/poster
# add `.cap { display: none !important; }` (your caption selector) to work/poster/index.html's <style>
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py snapshot work/poster --at <seconds> --no-end -o work/poster-snap
ffmpeg -y -i work/poster-snap/frame-00-at-<seconds>s.png -q:v 2 <video-name>.jpg
ffmpeg -y -i <video-name>.mp4 -i <video-name>.jpg \
  -filter_complex "[0:v][1:v]overlay=0:0:enable='eq(n,0)'[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p \
  -c:a copy -movflags +faststart work/poster.mp4 \
  && mv -f work/poster.mp4 <video-name>.mp4
```

With several formats, snapshot `work/formats/<format>` instead of `composition`, once per format, and name the files `<video-name>-<format>`.

Players that show the first frame before playback (Teams, SharePoint, Slack, a plain `<video>` tag) use frame 0 as the idle thumbnail.
YouTube doesn't: it offers its own auto-picked frames or a custom upload, so upload the jpg there as the thumbnail.

## Write captions.srt

Write the caption phrases and timings from Step 3 to `<output-dir>/captions.srt`, even though captions are burned in: players that support subtitles (Stream, SharePoint, YouTube) use it for search and accessibility.
Times are absolute in the final video (scene start + phrase offset).
Write it before the render: the render wrapper reads it, next to the plan, for the preview stills and the poster moment.

```
1
00:00:00,300 --> 00:00:02,100
After this video you can add knowledge

2
00:00:02,100 --> 00:00:03,900
to any project in AI Workbench.
```

With `--no-captions`, still write `captions.srt` (it only skips the burned-in version).

## Run the video gates

Measure every mp4 the wrapper wrote, one run per file (from `<output-dir>`):

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/video_gates.py <mp4> --srt captions.srt --plan showhow-plan.md
```

- **G-blank:** no run of more than 3 blank frames (one flat colour: an empty ground between scenes, a black or white flash).
  A dip through the background lasts 3 frames at most; a longer empty gap reads as a broken video.
  A designed cut to black at the very end may run 15 frames.
- **G-still:** no stretch where the picture above the caption band stops changing for more than 3s (a dead stretch; film grain and a slow camera drift count as change).
  The end hold after the last caption is exempt, and so is a scene whose plan block says `Hold: yes`; the gate reads the plan for that.
  A FAIL names the times: add motion (a camera drift, a count-up, a reveal) or cut the stretch, and mark a deliberate hold in the plan.
- **G-flash:** no general flashes above the WCAG 2.3.1 Three Flashes or Below Threshold (Level A) limit; a FAIL names the time: slow or remove the luminance changes there.
  It follows the W3C note "A flash consists of two opposing transitions": only complete pairs count, and only where a region of the frame changes at the same moment over more than a quarter of a 10 degree field ("the contiguous area that is flashing simultaneously").
  A whip-pan that slides content past once is no flash; a strobe or a run of flash frames is.
  Red flashes are not measured.
- **G-captions:** every cue in `captions.srt` keeps the "Captions match the voice" law in SKILL.md (line length, line count, reading time).
  A cue faster than the DCMP Captioning Key's upper reading rate passes with a warning; slow that narration, never shorten the caption.
- **G-first:** in vertical, square and feed the first cue, the voice, starts within the limit; landscape passes.
- **G-end:** the video ends at most 1.4s after the last caption, or 3.5s when `credits.txt` exists (the outro credit line needs 2.5s).
  Under 0.5s is a note: the result may be cut off.

A FAIL is fixed and re-rendered, never argued; quote every gate line in the delivery report.
Adapted from motionmaxxing's G2 and G3 (Apache-2.0); a mid-video hold is gated by G-still only past the limit, unless the plan marks it.

**Per language.** With `--lang`, write `captions.<lang>.srt` for every non-source language (the wrapper reads it next to `showhow-plan.<lang>.md`), and translate `chapters.txt`, `showhow.md` and `share-copy.md` into `chapters.<lang>.txt`, `showhow.<lang>.md` and `share-copy.<lang>.md` from that language's plan; keep product names and UI labels as the plan's localized labels.

## Write chapters.txt

One line per scene group, starting at `00:00`, in the YouTube chapter format (also works as a table of contents in a description):

```
00:00 What you'll learn
00:06 Step 1 - Open the project
00:18 Step 2 - Add a file
00:34 Step 3 - Check the knowledge list
00:47 Now try it
```

Use the measured scene start times from the render.
An update names its changes `Change N - <what changed>` (`00:12 Change 1 - Search by invoice number`), and a howto its steps `Step N`; `plan_gates.py --chapters` counts those titles.

## Write credits.txt

Write it only when a bundled or Incompetech music track is used (a Suno track needs no line), an image or sound license asks for attribution, or a third-party app's screens are rebuilt (its trademark line).
One line per source (title, author, license, URL); `audio.md` and `general.md` give the exact lines.
The same credits appear on the outro credit line (step-3-compose.md, "Credit line").

## Write showhow.md

The written companion: the same content as the video, for people who prefer to read or need to copy a value.
Paste-ready for a help page, release note, Teams post or wiki.

### howto

```markdown
# How to [task]

[One sentence: what you'll be able to do.]

**Before you start:** [prerequisites, or omit]

1. Open **[Label]**.
2. Click **[Label]**.
3. [...]

**Result:** [what you see when it worked, and where to find it later.]

**Tip:** [the one mistake or limit, if any]
```

### update

```markdown
# What's new in [product] [version]

## [Change 1 title]
[What it is, one or two sentences.]
Where: **[Screen]** > **[Label]**.

## [Change 2 title]
[...]

**How to get it:** [update / restart / nothing to do]
```

Use the product's own labels in bold, the same as the narration.
No marketing language, no "excited to announce".

## Write transcript.md

The descriptive transcript: per scene, what is heard and what is seen, for a viewer who cannot hear or cannot play the video.
It serves as the media alternative of WCAG 1.2.3 Audio Description or Media Alternative (Prerecorded), Level A; how well it does depends on the `Seen:` lines, which a person judges.
Generate it from the plan, never by hand (from `<output-dir>`):

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/transcript.py showhow-plan.md
```

Heard is the narration verbatim, `[no speech]` for an unvoiced scene; seen is the scene's `Seen:` line (required in a `scenario` scene, used wherever one is written), else its result and on-screen text, never the `Screen:` and `Action:` production notes; a placeholder never prints.
With `--lang`, run it on each `showhow-plan.<lang>.md` with `-o transcript.<lang>.md`; it uses the plan's own words and translates nothing.
Read it once without the video: a row that makes no sense without the picture is a plan to fix.

## Write share-copy.md

The message that goes out with the video: what a colleague or customer reads in Teams, email or on the intranet before deciding to watch.
Write it for business readers: what it helps them do in their own work, not how it's built.

**Voice.** If `~/VOICE.md` exists, read it and write as its owner, following its business sections (Teams, customer, announcements) and its language rules.
Otherwise: direct, plain, the point first, no corporate warmth.
Either way: plain hyphens, no em dashes, no "excited to announce", none of the P-words (`BANNED_WORDS` in `scripts/plan_gates.py`, the one list), no invented claims; only say what the video shows.
Write in the audience's language (ask if unclear); labels stay as they appear on screen.

Four parts, in this order: two messages to send, then the title and description for where the video is uploaded (Stream, SharePoint, YouTube, an intranet page).

```markdown
## Post

[What it is, in one line: the task this video teaches, or the release it covers.]
[What it helps the reader do, with a familiar task or example.]

[howto: prerequisites or the one limit worth knowing. update: 2-4 changes, one line each, each with its work benefit.]

[One concrete action: watch the video, try it on a real task, reply here when you get stuck.]

## One-liner

[One sentence for a caption, a chat or an email subject.]

## Title

[howto: "How to [task] in [product]". update: "What's new in [product] [version]". Under 70 characters.]

## Description

[What the viewer can do after watching, in one or two lines.]

[howto: prerequisites. update: nothing.]

Chapters
[chapters.txt, copied as is]

[The one limit worth knowing, if any.]

[The credits.txt lines, when it exists.]
```

Keep the post to 3-8 short lines.
The description uses no emojis and no `[link]`; it sits next to the video.
When the post is going to LinkedIn, add a note under it for the user (not part of the post): the captions are burned in, so turn off LinkedIn's auto-captions when uploading, or the video shows two caption tracks.
Emojis only in a channel or client announcement: at most one by the opening line and one per list item; none in colleague chat or email.
Leave out dates, links and names you don't have; write `[link]` for the user to fill in.

## Final output structure

After this step, `<output-dir>/` should contain:

```
~/Downloads/<skill-name>-<video-name>/
  showhow-plan.md
  composition-brief.md
  composition/
  work/
  <video-name>.mp4
  <video-name>.jpg     (with --lang: <video-name>-<lang>-<format>.mp4 and .jpg per language, plus for every non-source language showhow-plan.<lang>.md, composition-<lang>/, captions.<lang>.srt, chapters.<lang>.txt, showhow.<lang>.md, share-copy.<lang>.md)
  captions.srt
  chapters.txt
  showhow.md
  transcript.md
  share-copy.md
  credits.txt          (only when a bundled or Incompetech music track is used, an image or sound license asks for attribution, or a third-party app's screens are rebuilt)
```

## Tell the user

- Where the video and files are, and the share post itself, ready to paste.
- The loudness line from the render wrapper (measured input -> -16 LUFS, -1 dBTP), and the `video_gates.py` lines.
- **Accessibility checks**, each as run and passed, run and warned, or left to a person; claim nothing beyond this list:
  - run: P-described (spoken facts, and in `scenario` scenes the `Seen:` line, labels and focus), G-flash (general flashes), G-captions (with its reading-rate warning), G-first (narrow formats), the kit's safe-zone check (vertical and feed, at `hyperframes check`) and the contrast check of `hyperframes check`;
  - written: `transcript.md`;
  - left to a person: red flashes, whether `transcript.md` and the `Seen:` lines read well and are true to the picture without the video, and whether the voice describes enough for a viewer who cannot see it.
- For YouTube: upload `<video-name>.jpg` as the thumbnail. For LinkedIn: turn off auto-captions, since the captions are burned in.
- The goal line and the step (or change) list, so they can spot a wrong step without watching.
- Any fictional data substitutions, any label you could not verify, and the sources used for outside steps.
- Offer to re-record one scene, change the voice, or make the `vertical` or `quick-tip` cut.
- A `custom` scene3d module that passed its gates and the seek check: offer once to save it as a draft recipe in `~/.showhow/scene3d/<name>.js` (Windows: `%USERPROFILE%\.showhow\scene3d\<name>.js`), named after its `Params.module`; one question, a no is final for that run, and an existing file of that name is never overwritten without a yes.

When they ask for changes, sort and record them per [house-style.md](house-style.md), "Learn after every round of feedback".
