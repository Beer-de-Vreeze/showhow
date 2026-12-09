# Video accessibility beyond captions, for showhow

Date read: 2026-12-08 (every URL below was read on that date unless noted).
Scope: what WCAG 2.2, W3C guidance, caption and description guidelines, COGA and the law ask of a pre-recorded narrated explainer video and its files, and what showhow can check by itself.
Nothing was downloaded, installed or run.
Claims marked (secondary) come from search summaries or third-party pages, not the owner's page.
Claims marked (unverified) I could not confirm.
Note on method: the fetch tool returns summaries with short quotes, so quotes below are fragments of the W3C text, not full passages.

## Summary

- showhow already meets the hard core: captions (1.2.2), narration that carries the visuals (the 1.2.3 / 1.2.5 "all important information is already in the audio" route), no flashing by rule (2.3.1), contrast gated by `check` (1.4.3), colour never alone (1.4.1).
- The weak spot is evidence, not design: "no flashing" and "scenario actions are spoken" are rules a human has to trust, and nothing measures them on the rendered file.
- Two cheap wins: generate a descriptive transcript from the plan's Narration, Action, Result and On screen lines (1.2.3 at A, 1.2.8 at AAA), and extend P-described from numbers and labels to scenario actions.
- 1.4.7 (the 20 dB rule showhow cites) is Level AAA and its text is scoped to audio-only content, so for a video it is good practice, not a requirement; the AA items that matter are 1.2.2, 1.2.5, 1.4.3, 1.4.5 (open question for video), 3.1.2.
- Cognitive accessibility is mostly guidance (COGA, a W3C Note) plus thin or indirect research; showhow's existing laws (short sentences, music off by default, chunking, calm motion) already match it.

## Ranked changes for showhow (F)

Ranked by effect for effort.
"Auto" = a script can decide pass or fail; "manual" = a person has to look or listen.

1. **Descriptive transcript as a deliverable (`transcript.md`).**
   Generate it from the plan: per scene, a row with the spoken Narration (audio column) and the Action, Result and On screen lines (visual column), plus `[no sound]` for silent holds.
   Format is the one W3C shows: a table with audio and visual columns, placed with or linked right under the video [16].
   Satisfies 1.2.3 Audio Description or Media Alternative at A (the media alternative route) and 1.2.8 Media Alternative at AAA; it is also the text alternative that 1.1.1 asks for a video to have a descriptive identification [14].
   Auto: generation, and a check that every scene appears with its narration verbatim.
   Manual: reading it once to see that the visual column makes sense without the picture.
   Effort: low (the fields exist in the plan and `showhow.md` already reuses them).

2. **Extend P-described to scenario actions and beat labels.**
   Today P-described checks numbers and bold labels in `On screen:`.
   Add: every scenario scene must list its beat label (the text-and-icon "wrong" or "right") in `On screen:` so the existing gate forces it to be spoken, and must have a `Seen:` line (one sentence of what the people do that carries the meaning, for example "a passer-by reads the note") whose content words (actor, verb, prop) must appear in that scene's narration, or the scene is flagged "needs description".
   Satisfies 1.2.5 Audio Description at AA through the integrated-description route, and 1.2.3 at A [2][3].
   Auto: the keyword match (a heuristic: it proves the words are present, not that the sentence describes the action).
   Manual: whether the narration actually conveys the action in order, checked from the transcript in change 1.
   Effort: low to medium (a new plan field and a gate).

3. **G-flash: a flash gate on the rendered frames.**
   Compute relative luminance per frame on a downscaled copy, count pairs of opposing changes of 10% or more of the maximum luminance where the darker frame is below 0.80, and fail when more than three occur in any 1-second window over an area of at least 25% of a 10-degree field (341 x 256 px at 1024 x 768, scaled to the render size) [5].
   Satisfies 2.3.1 Three Flashes or Below Threshold at A; a stricter whole-frame variant that ignores the area exception satisfies 2.3.2 at AAA.
   Auto: the general flash test.
   Manual: red flash (the definition is "any pair of opposing transitions involving a saturated red") and fine patterns; run PEAT or the Harding FPA for a final check if the video has strobe-like effects [5].
   Effort: medium (a new script next to `video_gates.py`; G-blank already reads frames).

4. **Caption accuracy and delivery checks.**
   Add to `video_gates.py` or a new script: (a) the SRT text equals the plan narration word for word; (b) a words-per-minute ceiling per cue; (c) a WebVTT copy with the language set, shipped as `captions.vtt` next to `captions.srt`.
   Satisfies 1.2.2 Captions (Prerecorded) at A, and the quality of failure F8 "captions omit some dialogue or important sound effects" [9].
   Auto: (a), (b), (c).
   Manual: sound labels, because showhow's SFX are confirmation clicks that captions should not label (see C).
   Effort: low.
   Note on (b): the current floor of 0.3 s per word equals a ceiling of 200 wpm, above the DCMP targets of 130, 140 and 160 wpm [20]; at the planned 2.5 words per second (150 wpm) the narration itself sets the rate, so this only guards against drift.

5. **Language and reading-level lint on the script and on-screen text.**
   Check: sentences within the existing 8-16 words; first use of an abbreviation (two or more capitals) is expanded in the narration; the plan's `## Source` / language line is written into the files (`lang` on the transcript and `showhow.md`, language tag on the captions and the mp4 audio stream metadata).
   Satisfies 3.1.2 Language of Parts at AA (for any passage in another language) and, as a lint only, 3.1.4 Abbreviations and 3.1.5 Reading Level at AAA ("more advanced than the lower secondary education level") [8][13].
   Auto: abbreviation and tag checks; sentence length.
   Manual: reading level in languages other than English (the W3C page names no formula and leaves it to qualified educators [13]).
   Effort: low.

6. **Alt text and identification for the poster and video.**
   Add an `Alt:` line to `share-copy.md` for the poster jpg (what the frame shows) and make the Title plus Description the "descriptive identification" of the video, with the transcript link as the first line of the description.
   Satisfies 1.1.1 Non-text Content at A [14].
   Auto: the line exists and is non-empty.
   Manual: that it is a description, not a filename.
   Effort: very low.

7. **A pace and load gate that is stricter than the law needs.**
   Measure, from the narration clips and the plan: speech rate (words per second), the longest run of on-screen text that stays under a reading allowance, the number of simultaneous moving elements, a pause of at least 2 s at subtask boundaries (already planned), and a hard cap of 6 minutes per video (already 180 s).
   Backs COGA "Break Media into Chunks" (segments of 6 minutes or less) and the 2.2.2 intent about distraction [28][10].
   Auto: all numbers; the thresholds are showhow's own choices, not WCAG.
   Manual: whether the video feels calm.
   Effort: medium; do it after 1 to 6, and call it advisory, because the evidence is weak (D).

8. **Say what stays manual in the delivery report.**
   Print a fixed "Not machine-checked" list under the gate lines: audio description quality, red flash, contrast over images and gradients, translation accuracy, and (for a person-led scenario) whether the actions are understandable to someone who cannot see them.
   Satisfies nothing by itself; stops a green report being read as "accessible".
   Effort: very low.

## A. WCAG 2.2 criteria for pre-recorded video with audio, and its files

WCAG 2.2 is a W3C Recommendation dated 12 December 2024 [1].
2.2 removed one criterion (4.1.1 Parsing) and added nine: 2.4.11 (AA), 2.4.12 (AAA), 2.4.13 (AAA), 2.5.7 (AA), 2.5.8 (AA), 3.2.6 (A), 3.3.7 (A), 3.3.8 (AA), 3.3.9 (AAA) [1].
None of them concerns media, so for a video nothing changed between 2.1 and 2.2.
The EU standard EN 301 549 still cites 2.1 in its current version (E).

Scope caveat: WCAG's conformance model is about web pages; an mp4 handed over as a file, or hosted in Stream or SharePoint, is judged through the page or player that shows it (unverified; I did not read the WCAG conformance or WCAG2ICT text).

Terms from the WCAG glossary [1]:
- Audio description is "narration added to the soundtrack to describe important visual details" that "cannot be understood from the main soundtrack alone".
- Extended audio description is "audio description that is added to an audiovisual presentation by pausing the video".
- Captions are a "synchronized visual and/or text alternative for both speech and non-speech audio information needed to understand the media content".
- An alternative for time-based media is a "document including correctly sequenced text descriptions of time-based visual and auditory information".

Table: what each criterion requires of this kind of video.

| SC | Level | What it requires, in the W3C's words | For a showhow video |
|---|---|---|---|
| 1.2.1 Audio-only and Video-only (Prerecorded) [1] | A | An "alternative for time-based media" for audio-only; "either an alternative for time-based media or an audio track" for video-only | Applies to a silent or music-only clip, such as a hook with no voice; a voiced video is synchronized media |
| 1.2.2 Captions (Prerecorded) [1][9] | A | "Captions are provided for all prerecorded audio content in synchronized media" | Met by burned-in captions: G93 "providing open (always visible) captions" is a sufficient technique [9] |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) [1][3] | A | "An alternative for time-based media or audio description of the prerecorded video content is provided" | A descriptive transcript meets it; also not needed when "all of the important information in the video track is already conveyed in the audio track" [3] |
| 1.2.4 Captions (Live) [1] | AA | Captions for live audio | Not applicable (pre-recorded) |
| 1.2.5 Audio Description (Prerecorded) [1][2] | AA | "Audio description is provided for all prerecorded video content in synchronized media" | Same note as 1.2.3: no separate description when the soundtrack already conveys all important visual information [2] |
| 1.2.6 Sign Language (Prerecorded) [1] | AAA | Sign language interpretation for all prerecorded audio in synchronized media | Not planned; out of reach for a generated video |
| 1.2.7 Extended Audio Description (Prerecorded) [1][11] | AAA | Required "where pauses in foreground audio are insufficient to allow audio descriptions to convey the sense of the video" | Not needed if all important information is in the audio [11]; showhow's narration sets the scene length, so there are no "insufficient pauses" by construction |
| 1.2.8 Media Alternative (Prerecorded) [1] | AAA | "An alternative for time-based media is provided for all prerecorded synchronized media" | The descriptive transcript (change 1) |
| 1.2.9 Audio-only (Live) [1] | AAA | Live audio-only alternative | Not applicable |
| 1.1.1 Non-text Content [14] | A | For time-based media, "text alternatives at least provide descriptive identification" | Title and description of the video; alt text for the poster |
| 1.4.1 Use of Color [1][12] | A | "Color is not used as the only visual means of conveying information, indicating an action, prompting a response, or distinguishing a visual element" | Scenario beats use text plus icon, which is the "visible alternative to color" the page asks for [12]; the page does not discuss video |
| 1.4.2 Audio Control [1] | A | Audio that plays automatically for more than 3 seconds needs a pause, stop or volume mechanism | Applies to the page that autoplays the video, not to the file |
| 1.4.3 Contrast (Minimum) [1][6] | AA | "At least 4.5:1", large-scale text "at least 3:1" (18 point, or 14 point bold) | Whether this applies to text inside video frames is not stated on the Understanding page, which does not mention video; showhow applies it anyway (`check`); values are not rounded (4.499:1 fails) [6] |
| 1.4.5 Images of Text [1][7] | AA | Text, not images of text, "except" customizable or essential presentation | The Understanding page does not address video or burned-in captions; it excludes text "part of a picture that contains significant other visual content" [7]; treat burned-in captions as acceptable because of G93, and ship the SRT so the text exists as text |
| 1.4.6 Contrast (Enhanced) [1] | AAA | "At least 7:1", large text 4.5:1 | Optional upgrade of `design-floor.md` |
| 1.4.7 Low or No Background Audio [1][4] | AAA | For "prerecorded audio-only content" with speech in the foreground: no background, background can be turned off, or "at least 20 decibels lower" than the speech (occasional sounds of one or two seconds excepted) | Text is scoped to audio-only; for a video it is best practice only; showhow's `DUCK_DB` of 20 dB follows it correctly (20 dB is a factor of 10 in amplitude, which the repo formula uses; the W3C page says "approximately four times quieter", which does not match the decibel definition, so do not copy that sentence) [4] |
| 1.4.9 Images of Text (No Exception) [1] | AAA | Images of text only for pure decoration or essential presentation | Same open question as 1.4.5 |
| 2.2.2 Pause, Stop, Hide [1][10] | A | Moving content that "starts automatically", "lasts more than five seconds" and is "presented in parallel with other content" needs a pause, stop or hide mechanism | The Understanding page says content that is the only thing on the page is not covered; a player with pause controls satisfies it; the intent names "attention deficit disorders" [10] |
| 2.3.1 Three Flashes or Below Threshold [1][5] | A | "Anything that flashes more than three times in any one second period, or the flash is below the general flash and red flash thresholds" | Applies to video; analyse full screen, loops included [5] |
| 2.3.2 Three Flashes [1] | AAA | No flashing more than three times in any one second, with no threshold exception | Whole-frame version of the gate |
| 2.3.3 Animation from Interactions [1] | AAA | Motion animation triggered by interaction can be disabled | Not applicable (no interaction in an mp4) |
| 3.1.1 Language of Page [1] | A | "The default human language of each web page can be programmatically determined" | The page, transcript and `showhow.md` carry a language |
| 3.1.2 Language of Parts [1][8] | AA | "The human language of each passage or phrase in the content can be programmatically determined", excluding proper names, technical terms, words of indeterminate language and vernacular | Applies to a transcript with a foreign phrase; the page notes the benefit for people who "rely on captions to recognize language changes", and gives no technique for caption tracks [8] |
| 3.1.3 Unusual Words, 3.1.4 Abbreviations, 3.1.6 Pronunciation [1] | AAA | A mechanism for definitions of idioms and jargon; for expanded forms of abbreviations; for pronunciation where meaning is ambiguous | Lint only (change 5) |
| 3.1.5 Reading Level [1][13] | AAA | Text "more advanced than the lower secondary education level" needs supplemental content or a simpler version | Supplemental content includes "an illustration of a complex process" and "an audio version"; a video is itself such content; threshold is roughly 7 to 9 years of school [13] |

Sources for WCAG 3: the current draft is a Working Draft dated 10 September 2026 that "does not replace WCAG 2" and "does not deprecate WCAG 2" [27].
It names outcomes for captions (2.1.5), audio descriptions including extended (2.1.6), transcripts (2.1.4), sign language (2.1.7), "No flashing over threshold" (2.6.1) and "Clear language" (2.2.3), most still at "Developing" status [27].
Usable for planning vocabulary only; nothing in it can be cited as a requirement.

## B. Audio description in practice

W3C WAI position [15]:
- Description gives information to people who "cannot see the video adequately", including text shown in the video.
- It is not needed for audio-only content, or for a video with no needed visual information (the example is a person only talking).
- "Integrated description" is where "description is naturally woven into the script for the main speaker(s)" and "no separate description is needed".
- The page says integrated description is "usually best for most training videos".
- "When writing the script, make sure all relevant visual information is included."
- Accessibility considered early "significantly cuts down on cost and effort".
- "Description or a descriptive transcript is required in WCAG at Level A", and a descriptive transcript is the text alternative that can meet it without an audio track.
- Extended description is not recommended in general, because pausing "requires extra coding and gives a less optimal user experience"; the page notes that SMIL 3.0 is the only markup-based method and has very limited support.
- The WAI planning page says: "Develop a described version of the video at the same time as the main video, if needed" [18].

Understanding 1.2.5 [2]:
- The note applies to 1.2.3, 1.2.5 and 1.2.7: when "all of the important information in the video track is already conveyed in the audio track", no additional description is necessary.
- Sufficient techniques: G78 (a second, user-selectable audio track with description), G173 (a version with description), G8 (extended description), G203 (a static text alternative for a talking-head video).
- Failure F113: "not using available pauses in dialogue to describe important visual content".
- The page does not use the word "script" for integrated description.

What the description guidelines add (DCMP is the guideline publisher; the NYC page is secondary):
- Describe actions and details "that would confuse or mislead the audience if omitted" and focus on what is "most significant and least obvious" given the dialogue [23].
- Be objective: "do not describe what is inferred by them, such as emotional states" [23].
- "Consistently identify people/characters by name", otherwise by an obvious attribute [23].
- "If text on the screen is central to understanding, establish a pattern of on-screen words being read" [24].
- Use present tense and active voice, and "avoid describing over audio that is essential to comprehension" [24].
- NYC's guide (secondary, search snippet only) says charts and statistics shown on screen should be described fully unless the narrator already does so [37].

What this means for scenario scenes:
- In "a passer-by reads the note", the meaning lives in an action by a character, so the narration must state the action as a fact in the same scene: who does what to which object, then the consequence.
- DCMP's objectivity rule warns against narrating the inferred feeling ("she is embarrassed"); say what is seen (she reads the note, then puts it back).
- COGA asks the opposite for cognitive access: "explanations of implied or ambiguous information, like body gestures" [28].
- The two agree if the narration states the consequence the script means ("the note shows the password, so anyone can read it") rather than the character's inner state.
- The wrong and right label is on screen text, so by P-described it is already required to be spoken once it is listed in `On screen:`.
- When the narration does not cover a visual fact, the options are, in order of effort: rewrite the narration (integrated description), add the fact to the descriptive transcript only (meets 1.2.3 at A, not 1.2.5 at AA), or add a described audio track (G78/G173, the only route that meets 1.2.5 when narration cannot be changed).
- A described audio track needs gaps; showhow's 2 s holds at subtask boundaries are usable gaps, and the voice-led timing means a described version could be a re-render with extra narration clips.

## C. Captions and transcripts beyond presence

Published caption quality guidance:
- WCAG Understanding: captions include dialogue, speaker identification, non-speech information "conveyed through sound", and should "not obscure or obstruct relevant information" [9].
- F8 is a failure when captions omit "some dialogue or important sound effects" [9].
- WAI: automatic captions "do not meet user needs or accessibility requirements, unless they are confirmed to be fully accurate"; if audio is only background music, captions are not needed [17].
- FCC rule (US broadcast and, by reference, other contexts; text read from Cornell's copy of 47 CFR 79.1(j)): accuracy ("match the spoken words ... in their original language"), synchronicity ("begin to appear at the time that the corresponding speech or sounds begin"), completeness ("from the beginning to the end of the program") and placement ("shall not block other important visual content") [26].
- DCMP Captioning Key: presentation rate not to exceed 130 wpm (lower level), 140 (middle) and 160 (upper); the rate counts every word including speaker labels and sound effects [20].
- DCMP sound effects: bracketed, naming the source, "only when they are essential to the plot"; background music is described only when essential, and is not captioned if under 5 seconds [21].
- DCMP says mixed case is preferred and speaker identification is "vital for clarity" [19].
- Netflix Timed Text Style Guide (English): 42 characters per line, at most two lines, up to 20 characters per second for adults and 17 for children; speaker IDs in lowercase square brackets; sound effects "describe the sounds and audio as opposed to visual elements" and only if plot-pertinent [25].
- BBC Subtitle Guidelines: I could not reach the BBC page (the fetch tool refuses bbc.co.uk and bbc.github.io returned 404).
  Search results (secondary) give 160 to 180 wpm and say the 37-character figure is a teletext number that appears only on a third-party blog [39].
  The 37-character line in `SKILL.md`, `video_gates.py` and the earlier note is therefore (unverified) as a BBC rule; it is still a safe stricter limit than Netflix's 42.

showhow today: 37 characters, 2 lines, 0.3 s per word (200 wpm ceiling), verbatim narration, never over the highlight.
- Line length and lines: stricter than Netflix, fine.
- Reading speed: looser than DCMP's 130 to 160 wpm; the narration rate of about 150 wpm means it rarely matters, but a gate on wpm would turn that into a measured fact.
- Speaker identification: not needed for a single narrator; a scenario scene with cast speech (if added) needs it, with the character name in brackets.
- Non-speech sounds: showhow's SFX are confirmation clicks and music beds, which the guidelines say to omit unless essential; the rule to add is "label a sound only when the plan says the scene depends on it".
- Placement: the "never over the highlight" rule matches the FCC placement standard and the Understanding text.

Descriptive transcript (WAI) [16]:
- A basic transcript is "a text version of the speech and non-speech audio information needed to understand the content".
- A descriptive transcript "also include[s] text description of the visual information needed to understand the content", and is needed for people who are both Deaf and blind.
- Put it on the same page as the video, or link it right under the video.
- It may be a table with audio and visual columns so a reader can read only the audio column; mark silence as `[no sound]`.
- When made from captions, add the visual information, text in the video and speaker identification.
- WCAG's definition of the alternative for time-based media adds that it has "correctly sequenced text descriptions" and, in Understanding 1.2.3, a running description with "actions and expressions", non-speech sounds, and the dialogue in the same order [3].

## D. Cognitive accessibility

Guidance (W3C Working Group Note "Making Content Usable for People with Cognitive and Learning Disabilities", 29 April 2021; the W3C says it is supplemental and not required for WCAG conformance) [28].
Eight objectives: understand what things are, find what is needed, clear content, avoid mistakes, help users focus, no reliance on memory, help and support, adaptation.
Patterns that bear on a narrated video:
- 4.3.5 Break Media into Chunks: "typically be divided into segments that are 6 minutes or less"; "particularly important for people with an attention impairment"; a transcript should be easy to find and navigate.
- 4.4.11 Ensure Foreground Content is not Obscured by Background: "Provide an option to remove background noise behind auditory content", "avoid fast changing background content behind foreground auditory content", because background noise "can make it harder to process and understand the main content".
- 4.4.12 Explain Implied Content: explain gestures, emotions, jokes, sarcasm and facial expressions "in another way".
- 4.4.4 Use Literal Language: in non-text media, explain non-literal content.
- 4.4.8 Provide Summary of Long Documents and Media: "All media files should have a summary description."
- 4.5.1 Ensure Controls and Content Do Not Move Unexpectedly.
- 4.4.1 Use Clear Words and 4.4.5 Keep Text Succinct (titles only; the body was beyond what the fetch returned).
- I did not read patterns 4.9.1 (control motion) and the interruption patterns in full (unverified).
- The Note is explicitly guidance, and I saw no evidence grading in the sections I read.

How showhow lines up:
- Chunking: 180 s hard limit, 45 to 120 s target, one job per video: inside the 6-minute guideline.
- Background audio: music off by default for `clean`, `friendly` and `quick-tip`; ducked 20 dB when on; but there is no "option to remove background noise" because the mix is baked into one mp4.
  A music-free second file or a separate voice-only stem would meet the COGA pattern exactly; an on-by-default music style (`release`, `explainer`, `promo`) is where the gap sits.
- Summary: `showhow.md` and the Outcome-first scene are the summary.
- Implied content: scenario scenes carry exactly the gestures and consequences this pattern wants spoken.

Research (evidence, with the limits):
- WCAG 2.2.2's own Understanding page names "attention deficit disorders" as the reason moving content can be "a severe distraction" [10]; that is rationale, not a study.
- Noise and ADHD: Soderlund, Sikstrom and Smart (2007), an experiment where noise helped the ADHD group and hurt controls, explained by the Moderate Brain Arousal model [33] (secondary: abstract summary from search).
  It tested white noise on cognitive tasks, not music under narration, and I found no meta-analysis; it is a reason not to claim "any sound hurts ADHD viewers", not a reason to add noise.
- Music and learning in general: coherence-principle work (Moreno and Mayer 2000), a seductive-details meta-analysis (58 studies, over 7,500 students, lower learning with seductive details) and a 2023 systematic review of background music [35] (secondary; I did not read the 2023 effect sizes); the repo's `instructional-video-evidence.md` already treats the music evidence as mixed.
- Segmenting for ADHD: an arXiv pilot with 13 participants found 6-second pauses reduced engagement and increased mind wandering, and settled on shorter intervals; a qualitative study of ADHD video learners exists [36] (secondary, search summaries, small sample, peer review not confirmed); treat as hypothesis.
- Autism: the NCAEP 2020 review (Steinbrenner et al.) lists video modeling as an evidence-based practice, based on 95 single-case and 2 group design studies, most effective with prompting and reinforcement [34] (secondary: AFIRM and ASHA summaries via search; the NCAEP report PDF was found but not opened).
  It concerns children, youth and young adults and skills such as social and communication; whether it transfers to adult workplace explainers is not established.
  It is the only direct evidence that showing a person doing a behaviour helps, which is what `scenario` scenes do; it favours keeping the wrong-then-right order explicit and the person's action narrated.
- DCMP states that narrated description "enhances comprehension and retention" and lists children on the autism spectrum among beneficiaries [22]; this is a publisher claim with no study cited on the page.
- Sensory sensitivities of autistic viewers (sudden loud effects, flicker): not researched (see Not checked).

Evidence versus guidance:
- Evidence-backed enough to act on: chunk length, no flashing (medical basis, WCAG 2.3.1), one steady voice, clear structure (Plaisant and Shneiderman, in the earlier note).
- Guidance only: music removal option, plain-language targets, pace numbers.
- Weak or indirect: ADHD segmenting intervals, noise benefits, autism video modeling for adults.

## E. Legal context (facts, no advice)

- **European Accessibility Act (Directive (EU) 2019/882)**: Member States apply the measures "from 28 June 2025" (Art. 31(2)); scope in Art. 2(2) includes services providing access to audiovisual media services and e-commerce services; microenterprises (fewer than 10 employees, turnover or balance sheet at most EUR 2 million) providing services are exempt from the service requirements (Art. 4(5), 3(23)); the accessibility requirements apply only where they do not impose a "disproportionate burden" (Art. 14(1)(b)); a transitional period for products lawfully in use runs to 28 June 2030 (Art. 32(1)) [29].
  Annex I, Section IV(b) covers access services of audiovisual media services; e-commerce services must give accessibility information and accessible identification and payment [29].
  The text I read names no technical standard; Recital 74 points to voluntary harmonised standards for a presumption of conformity [29].
  Whether a marketing or training video on a company's own site is in scope depends on whether the site is an e-commerce service or an audiovisual media service; I did not find a source that settles it (unverified).
- **Web Accessibility Directive (Directive (EU) 2016/2102)**: public sector bodies' websites and mobile apps must be "perceivable, operable, understandable and robust"; pre-recorded time-based media published before 23 September 2020 is exempt, live media is exempt (Art. 1(4)); content meeting a harmonised standard is presumed to conform, and where none is cited, EN 301 549 V1.1.2 for website content (Art. 6) [30].
- **EN 301 549**: the cited version is V3.2.1, based on WCAG 2.1, harmonised on 18 August 2021 (secondary, Commission page via search) [38].
  V4.1.1 was published online on 2 September 2026 and moves the web baseline to WCAG 2.2 AA; the NDA (secondary) says it is not binding until cited in the Official Journal, expected 16 December 2026 [31].
  This means a showhow video made for EU public or EAA-covered use is measured against WCAG 2.1 AA now, and WCAG 2.2 AA once V4.1.1 is cited; for media the two are the same (A).
- **United States, ADA Title II web rule**: requires WCAG 2.1 Level AA for state and local government web content and apps; the April 2026 interim final rule moved the dates to 26 April 2027 (population of 50,000 or more) and 26 April 2028 (smaller entities and special districts) [32].
  The ada.gov page I read does not mention pre-recorded video specifically [32].
- I did not read Section 508, the UK public sector regulations, the Accessible Canada Act or national transpositions of the EAA (not checked).

## Not checked

- BBC Subtitle Guidelines (primary): unreachable, so the 37-character attribution stays (unverified) and BBC reading speed rests on search summaries.
- The full DCMP Description Key pages ("Preparation", "Technical issues"), the ACB/ADC standards PDFs and the ITC and Ofcom description guidance: not read; the NYC guide appears only as a search snippet.
- WCAG's own conformance and scope text and WCAG2ICT, so how WCAG treats a video file delivered outside a web page is not confirmed.
- The WCAG red flash formula for saturated red (the glossary was truncated after the general flash text and the fine-pattern exception); the gate in change 3 covers the general flash only.
- Whether 1.4.3 and 1.4.5 apply to text inside video frames: the Understanding pages are silent on video; no W3C statement found.
- EN 301 549 clause text for media (clauses on captioning and audio description playback) and the harmonised-standard decision for the EAA; EAA Annex I Section IV text beyond points (i) and (ii).
- COGA patterns 4.9.1 and the interruption patterns, and the rest of the Note beyond the first third.
- Full text of the NCAEP 2020 report, the 2023 background-music meta-analysis, the Soderlund paper beyond its abstract, and the arXiv ADHD preprints (secondary only).
- Autistic sensory sensitivity to audio and flicker, ADHD pace and speech-rate studies, and research on speech rate for non-native listeners.
- Tooling: I did not test PEAT, Harding FPA, or any ffmpeg luminance script against showhow output.

## Sources (all read 2026-12-08)

[1] WCAG 2.2, W3C Recommendation 12 December 2024: https://www.w3.org/TR/WCAG22/ (first 200,000 of 269,706 characters; success criterion texts and glossary)
[2] Understanding 1.2.5: https://www.w3.org/WAI/WCAG22/Understanding/audio-description-prerecorded.html
[3] Understanding 1.2.3: https://www.w3.org/WAI/WCAG22/Understanding/audio-description-or-media-alternative-prerecorded.html
[4] Understanding 1.4.7: https://www.w3.org/WAI/WCAG22/Understanding/low-or-no-background-audio.html
[5] Understanding 2.3.1: https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
[6] Understanding 1.4.3: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
[7] Understanding 1.4.5: https://www.w3.org/WAI/WCAG22/Understanding/images-of-text.html
[8] Understanding 3.1.2: https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts.html
[9] Understanding 1.2.2: https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html
[10] Understanding 2.2.2: https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
[11] Understanding 1.2.7: https://www.w3.org/WAI/WCAG22/Understanding/extended-audio-description-prerecorded.html
[12] Understanding 1.4.1: https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
[13] Understanding 3.1.5: https://www.w3.org/WAI/WCAG22/Understanding/reading-level.html
[14] Understanding 1.1.1: https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html
[15] WAI, Description: https://www.w3.org/WAI/media/av/description/
[16] WAI, Transcripts: https://www.w3.org/WAI/media/av/transcripts/
[17] WAI, Captions: https://www.w3.org/WAI/media/av/captions/
[18] WAI, Planning: https://www.w3.org/WAI/media/av/planning/
[19] DCMP Captioning Key: https://dcmp.org/learn/captioningkey
[20] DCMP, Presentation Rate: https://dcmp.org/learn/601
[21] DCMP, Sound Effects and Music: https://dcmp.org/learn/602
[22] DCMP Description Key: https://dcmp.org/learn/descriptionkey
[23] DCMP, What to Describe: https://dcmp.org/learn/618
[24] DCMP, How to Describe: https://dcmp.org/learn/617
[25] Netflix English Timed Text Style Guide: https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-Timed-Text-Style-Guide
[26] 47 CFR 79.1 (Cornell LII copy; eCFR redirected): https://www.law.cornell.edu/cfr/text/47/79.1
[27] WCAG 3.0 Working Draft, 10 September 2026: https://www.w3.org/TR/wcag-3.0/ (first 100,000 of 373,399 characters)
[28] COGA Note, 29 April 2021: https://www.w3.org/TR/coga-usable/ (first 200,000 of 469,830 characters)
[29] Directive (EU) 2019/882: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32019L0882
[30] Directive (EU) 2016/2102: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32016L2102
[31] NDA on EN 301 549 V4.1.1 (secondary): https://nda.ie/news/en301549-published
[32] ADA.gov web rule first steps: https://www.ada.gov/resources/web-rule-first-steps/
[33] Soderlund et al. 2007, via PubMed (search summary only): https://pubmed.ncbi.nlm.nih.gov/17683456/
[34] NCAEP 2020 and AFIRM video modeling brief (search summary only): https://ncaep.fpg.unc.edu/wp-content/uploads/EBP-Report-2020.pdf
[35] Background music review and seductive-details meta-analysis (search summary only): https://journals.sagepub.com/doi/full/10.1177/03057356231153070
[36] ADHD video segmentation preprint (search summary only): https://arxiv.org/pdf/2607.24612
[37] NYC MOPD Audio Description and Captioning Guide (search snippet only): https://www.nyc.gov/site/mopd/publications/guides/audio-description-and-captioning-guide.page
[38] European Commission, Web Accessibility Directive standards (search summary only): https://digital-strategy.ec.europa.eu/en/policies/web-accessibility-directive-standards-and-harmonisation
[39] BBC subtitle line-length and rate summaries (search only; BBC unreachable): https://clevercast.com/bbc-subtitling-guidelines
