# Short-form retention for showhow vertical and square cuts

Scope: what vertical short-form platforms and independent studies say a short video needs to hold viewers, and what showhow should change for the vertical, square and feed renders of the same video.
Read date for every source: 2026-12-08 unless a line says otherwise.
"Read" means the page was fetched and summarised by the fetch tool on that date; I did not see raw HTML.
"(secondary)" means I saw it only in a search-engine summary or a third-party write-up, not on the primary page.
"(unverified)" means I could not trace it to a source I could read.
Existing laws referred to: `skills/showhow/SKILL.md` (Teaching laws), `references/design-floor.md`, `references/step-3-compose.md` ("Several formats").

## Summary

- The platforms publish little that is numeric and organic-specific: the hard numbers are for ads (TikTok, Meta, LinkedIn), and YouTube publishes only the Shorts length and aspect rule.
- Every platform that says anything about the opening says the same thing: put the point in the first 3 to 6 seconds (TikTok 3 and 6, Meta 5, Instagram creators 3 (secondary), LinkedIn 10), which matches "outcome first" and tightens it.
- Sound-off is a design assumption, not a measured fact: LinkedIn and Meta tell advertisers to make the video work muted, but no number I could trace is independent; the "85%" and "79%" figures have no clean primary source.
- Independent evidence on short-form retention is thin: short vertical video raises engagement and satisfaction, but I found no peer-reviewed study showing vertical format itself improves learning, and the one with a big quiz gain (62 students) confounds format with content.
- The sourced, cheap wins are structural (hook at frame 0, safe-zone gate for captions and chrome, a 3-minute cap for Shorts eligibility); pace and cut-list changes rest on judgment and need testing.

## E. Ranked changes for showhow

Ranked by effect for effort.
Each is written so it can become a rule or a gate.
"Conflict" names the existing law it touches.

### 1. Vertical and square: the result is on screen and in text at frame 0 (hook gate)

- Rule: in `vertical`, `square` and `feed` renders, the first scene shows the outcome as on-screen text from frame 0 (poster = frame 0 carries it), and the first spoken sentence starts within 1.0s and says what the viewer will be able to do.
- Gate idea (G-hook): the hook scene has a text element visible at t <= 0.5s, and the narration clip for scene 1 starts at t <= 1.0s; fail otherwise.
- Numbers and sources:
  - TikTok: "Introduce your content proposition in the first 3 seconds" and "Prioritize your hook in the first 6 seconds" (TikTok for Business, "Creative best practices for performance ads", last updated June 2025; https://ads.tiktok.com/resources/help/article/creative-best-practices; read).
  - Meta: showing brand and main message "within the first 5 seconds" made a creative 1.7x more likely to rank in the top 20% for purchase intent (Meta for Business, "Deconstructing the Power of Reels", 2025-12-02; https://business.meta.com/news/reels-creative-strategies/; read; Toluna survey, observational, ads).
  - Meta: people spend on average 1.7 seconds with a piece of mobile feed content (Facebook IQ, 2016-04-20; https://www.facebook.com/business/news/insights/capturing-attention-feed-video-creative; read; old, feed not Reels).
- Conflict: none with "Outcome first" (it tightens 5s to about 3s for these formats) or "Works muted"; it conflicts with a title card or "Before you start" scene before the outcome in the vertical cut, and with the hook rule "not on a hook or title before the first step" only in that the counter stays off (it does).
- Effort: low (a per-format hook scene plus a gate in `video_gates.py` or `plan_gates.py`).

### 2. Safe-zone gate: every caption box and every `data-keep-clear` element inside 14% / 35% / 6%

- Rule: in `vertical` (9:16) nothing readable sits in the top 14%, bottom 35% or outer 6% of the width; check every caption box and chrome element against that rectangle and fail on overlap.
- Source: Meta Ads Guide for Instagram Reels, "ongeveer 14% van de bovenkant, 35% van de onderkant en 6% aan de zijkanten" free of text, logos and key elements (https://www.facebook.com/business/ads-guide/update/image/instagram-reels; read, Dutch locale; no date on page).
- Meta developer docs say "Keep the bottom 35% of your 9:16 creative free of text, logos, and other key elements" (https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative/reels-ads; search snippet only, secondary).
- Meta also states that Reels ads with 9:16 video, audio and key elements in the safe zone had 34.5% lower cost per result than image ads (15 A/B tests, Meta analysis; https://www.facebook.com/business/ads/facebook-instagram-reels-ads; read); this is a bundle, not a safe-zone-only effect.
- Gap: TikTok publishes its safe zone as a downloadable file per ad format and caption length, with no number on the page I read (https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads; read; page says last updated June 2026).
  Third-party margins for TikTok disagree (bottom 320 to 660 px at 1080x1920, secondary), so treat the 35% bottom as the strictest figure, not TikTok's own.
  YouTube Shorts and LinkedIn publish no safe zone on the pages I read.
- State: the existing floor is already 14/35/6 in `design-floor.md`, and the kit's karaoke plate (promo, update) already puts its bottom edge 35% up (`assets/kit/showhow-kit.js`, around line 394).
  What is missing is a gate: how-to and explainer captions are "built per the composition brief" and `step-3-compose.md` names only the right-hand rail, and `check` only warns `outside_safe_zone` for some cases.
- Conflict: none with a law; it competes with "never over the highlight" on tall screenshots, which needs a rule for which wins (highlight wins, then move the caption up, still inside the zone).
- Effort: low to medium (a bounding-box check in `snapshot` or `video_gates.py`).

### 3. Shorts eligibility: cap square, feed and vertical renders under 3:00, and say so

- Rule: a `vertical`, `square` or `feed` render longer than 180s is not a YouTube Short; fail the plan gate (P-time) at 179s for those formats and tell the user the video will upload as a normal video above that.
- Source: YouTube Blog, 2024-10-03: "you can upload Shorts up to 3 minutes long", and the change "applies to videos that are square or taller in aspect ratio" (https://blog.youtube/news-and-events/tall-updates-coming-to-shorts/; read).
  YouTube Help also says "up to 3 minutes" (https://support.google.com/youtube/answer/10059070; read); the help page gives no aspect ratio.
- Useful side finding: `square` (1:1) and `feed` (4:5) both count as "square or taller", so they qualify as Shorts, not only 9:16.
- Existing limits already sit at 180s for howto and explainer; the change is making 180 a strict ceiling with a one-second margin and naming the reason.
- Conflict: none.
- Effort: low (one constant in `plan_gates.py`).

### 4. A vertical cut list: the same steps, fewer scenes, shorter target (needs per-format captions)

- Rule: the plan marks scenes `Cut: vertical` (for example "Before you start", the recap, a second example, a hold longer than needed); the vertical and square renders drop them and aim at 60s or less for a howto and explainer, 30s or less for a promo cut.
- Evidence (weak, judgment):
  - LinkedIn recommends 15 to 30 seconds for video ads and says videos under 30s loop (https://www.linkedin.com/help/lms/answer/85306; read; page says "4 months ago", no calendar date).
  - LinkedIn data, 2025: 7 to 15 second videos saw "up to a 300% lift in completion rates" (https://business.linkedin.com/advertise/ads/sponsored-content/video-ads/tips; read; first-party, no method published, ads).
  - Guo, Kim and Rubin 2014 (6.9 million edX sessions): "shorter videos are much more engaging" (https://pg.ucsd.edu/publications/edX-MOOC-video-production-and-engagement_LAS-2014.txt; read abstract only; MOOC lectures, not short-form; the 6-minute figure often attached to it I could not confirm from the text I read).
  - No platform publishes a recommended length for organic Shorts or Reels that I could read.
- Conflict, real: the composition has one timeline and `captions.srt` and chapters are shared across formats (`step-3-compose.md`, "Several formats").
  A cut vertical needs its own caption file, its own chapters (or none) and its own timing, or the "Captions match the voice" law fails.
  Dropping procedural steps breaks "Every frame accurate" and "Step N of M"; cut only scenes with no action, never an action step, or renumber.
- Effort: high.
  Do it last, and only after 1 to 3 are in.

### 5. Text size by frame width, not by pixels

- Rule: on 1080-wide frames (vertical, square, feed), chrome text the voice names is at least 32px; captions keep about 38px (already in `step-3-compose.md`).
- Source: derived, not published.
  `design-floor.md` says about 28px minimum at 1920x1080, which is 1.5% of frame width; the same 28px on a 1080-wide frame is 2.6% of width and about 10pt on a 390pt-wide phone, below Apple's 11pt floor (I did not read Apple's guideline this session; unverified).
  I found no platform page that publishes a minimum on-screen text size.
- A landscape master viewed on a phone held upright has the opposite problem (text is 1.5% of the width); that is a reason to ship a real vertical, not a rule for it.
- Conflict: none.
- Effort: low (a font-size floor in the check).

### 6. Trim silent holds in the vertical cut (test, do not hard-code)

- Idea: in vertical and square keep the readable-hold law (1.5s settled labels, narration end plus 0.5s) but cut the 2s silent hold at subtask boundaries to 1s.
- Evidence: weak.
  Plaisant and Shneiderman 2005 found long pauses the biggest content flaw in software demos (12-person usability test; cited in `instructional-video-evidence.md`).
  Murphy and colleagues 2022 found speeding lecture video to 1.5x and 2x cost little in comprehension at 1 week, with a drop at 2.5x (UCLA undergraduates; reported as 231 students; secondary via news summaries; talking lecture, not screen demos).
- Conflict: "Readable" and "hold the result until the narration ends plus 0.5-1.0s" stay; only the subtask hold shortens.
- Effort: low, but unproven; run it as an A/B on one video before it becomes a rule.

### 7. End on the result, not on an outro card, in the short formats

- Rule: for howto and explainer in vertical and square, the last scene is the result plus the spoken and captioned "Now try it" line, kept above the bottom 35%; no separate outro card.
  Promo keeps its one CTA (`promo.md`), placed above the bottom 35%.
- Evidence: TikTok says "end with a clear call-to-action" (creative best practices, June 2025; read).
  Meta: a CTA "visually and/or through audio" went with a 1.9x higher chance of a top-20% purchase-intent rank (Dec 2025; read; ads, observational).
  YouTube counts a Short view each time it starts or replays, with no minimum watch time, since 2025-03-31 (https://support.google.com/youtube/answer/10059070; read), which makes a seamless end-to-start loop cheap, but I found no study showing loops help retention.
- Conflict: the outro credit line and trademark text from `general.md` still need a place; put them in the caption description and the share post, not on a card, unless the license requires on-video credit (then keep it, above the zone).
- Effort: medium.

### 8. Keep captions burned in on every short format, ship the SRT too, and do not adopt TikTok's 5-10 words per second

- Rule: burned-in captions on vertical, square and feed always; `captions.srt` for platforms that take a sidecar (LinkedIn requires SRT with plain text only).
- Sources: LinkedIn "Consider burning in video subtitles" (video ad tips, 2026 page; read); Facebook IQ: make video "understandable regardless of sound by using captions or other visual techniques" (2016; read); LinkedIn caption files "must be in SRT format", text only, no colours (help 85306; read).
- Do not adopt: TikTok says "We recommend displaying 5-10 words per second when using text" (June 2025; read).
  That is 3 to 8 times faster than "each cue on screen at least 0.3s per word" (3.3 words per second at most) and would break the captions law; the number is for overlay text, is not tied to a study, and I could not explain it.
- Conflict: the TikTok number conflicts with "Captions match the voice" reading time; keep the law.
- Effort: none (already the behaviour); the change is writing it down.

## A. Platform guidance

Everything below is the platform's own page unless marked.
Where a platform publishes no number, the line says so.

### YouTube Shorts

- Length: up to 3 minutes since 2024-10-15, for square or taller videos (https://blog.youtube/news-and-events/tall-updates-coming-to-shorts/, 2024-10-03; read).
- Help page: "up to 3 minutes", maximum resolution 1080p, vertical upload; no aspect ratio stated there (https://support.google.com/youtube/answer/10059070; read).
- Views: since 2025-03-31 a Short view counts every start or replay with no minimum watch time; the old metric is now "Engaged views" (same page; read).
- Retention metrics: "Stayed to watch" is "the percentage of times that viewers viewed your Shorts versus swiped away"; "Engaged views" count viewers who stayed "past the initial seconds, not including any loops"; the page does not say how many seconds (https://support.google.com/youtubecreatorstudio/answer/12220281; read).
- Opening, captions, safe zones, sound: no official number or rule on the pages I read.
- Community-forum claims about a 60 to 70% "viewed" threshold or a 1 to 3 second hook window are user posts, not YouTube guidance (secondary, unverified).

### Instagram Reels

- Length: Reels up to 3 minutes since January 2025, announced by Adam Mosseri (secondary: news coverage, about 2025-01-21; I did not read an Instagram page for it).
- Creator guidance: hook in the first 3 seconds and watch view rate (creators.instagram.com blog, search snippet only, secondary; the best-practices page I fetched had no Reels detail).
- Ads, Meta business pages:
  - 9:16 with audio and key messages in the safe zone: 34.5% lower cost per result than image ads (15 A/B tests; https://www.facebook.com/business/ads/facebook-instagram-reels-ads; read, Dutch locale).
  - Sound is on by default in Reels (same page; read).
  - Safe zone about 14% top, 35% bottom, 6% sides (Ads Guide, see change 2).
  - Brand and message in the first 5 seconds: 1.7x (Dec 2025 article, change 1).
  - Speech plus music together: 2.0x brand interest, 2.1x purchase intent top-20% likelihood (same article; read; Toluna, observational).
- No official caption-size or caption-placement number found; Instagram has an auto-caption tool and a help page on caption management (not read).

### TikTok

- Ads help, "Creative best practices for performance ads", last updated June 2025: proposition in the first 3 seconds, hook in the first 6, sound/music required as a basic, 9:16 at 720p or more, text 5 to 10 words per second, a DIY, not overly polished look, end with a clear CTA (read; no statistics on the page).
- Specs, last updated June 2026: vertical 9:16 at 540x960 or more is recommended; 16:9 and 1:1 accepted; non-Spark video up to 10 minutes; the safe zone depends on aspect ratio and caption length and is a downloadable file; non-Spark captions are fixed white text, four lines maximum (https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads; read, truncated).
- A recommended in-feed length of 21 to 34 seconds (range 5 to 60) appears in a search summary of the reservation in-feed page (secondary; not read).
- Organic TikTok creator guidance: not checked.

### LinkedIn

- Specs: recommended 15 to 30 seconds, minimum 3 seconds, loop under 30 seconds, in-stream up to 90 seconds; sizes: 16:9 1920x1080, 1:1 up to 1920x1920, 4:5 up to 1080x1350 ("recommended vertical ratio", 720x900), 9:16 up to 1080x1920; captions as SRT only (https://www.linkedin.com/help/lms/answer/85306; read; "4 months ago").
- Tips page (2026, no date): "Show what you want your audience to see in the first 10 seconds", "a large portion of LinkedIn members will watch your ad with the sound off" (no percentage), burn in subtitles, a clear CTA, 7 to 15 second videos up to 300% lift in completion (LinkedIn data, 2025) (https://business.linkedin.com/advertise/ads/sponsored-content/video-ads/tips; read).
- A "79% watched with sound off" figure appears in search summaries of LinkedIn material; I did not find it on a page I read (secondary, unverified).
- No safe zone is published for vertical on the spec page.
- Note: showhow `feed` (1080x1350, 4:5) matches LinkedIn's recommended vertical ratio.

### Others

- Pinterest and Snapchat business blogs (search summaries only, secondary): plan for sound on or off, use text and captions, brand in the first one to two seconds, about 6 to 15 seconds on Pinterest, Snapchat tap-through 10 seconds or less, Snapchat commercials non-skippable for 6 seconds.
  I did not read these pages and the Pinterest and Snapchat items are ad guidance.
- X, Facebook organic Reels, Threads, Bluesky: not checked.

## B. Independent evidence on attention, drop-off, captions and sound-off

### What is solid

- Gernsbacher 2015, "Video Captions Benefit Everyone", Policy Insights from the Behavioral and Brain Sciences 2(1), 195-202 (https://pmc.ncbi.nlm.nih.gov/articles/PMC5214590/; abstract via search summary, secondary).
  A review of more than 100 studies, not a meta-analysis; captions improve comprehension, attention and memory, most for non-native speakers, learners and deaf or hard-of-hearing viewers.
  Critics say the evidence for same-language captions in neurotypical native-speaker learners is weaker and that Mayer's redundancy principle predicts some load (blog critique, secondary).
- Guo, Kim and Rubin 2014, ACM Learning at Scale, 6.9 million video-watching sessions in four edX courses: shorter videos, informal talking-head and Khan-style tablet drawing videos were more engaging (https://pg.ucsd.edu/publications/edX-MOOC-video-production-and-engagement_LAS-2014.txt; abstract read).
  Population: MOOC lectures.
- Murphy, Hoover, Agadzhanyan, Kuehn and Castel 2022, Applied Cognitive Psychology 36(1), 69-82, DOI 10.1002/acp.3899: speeds of 1.5x and 2x cost little comprehension immediately and at one week, performance fell at 2.5x (secondary via UCLA news and digests; I could not read the PDF text).
- Stayed-to-watch exists as an official metric on YouTube, but YouTube publishes no distribution of it.

### Platform first-party data (usable, but ads and self-published)

- Meta, Toluna study, Dec 2025: brand and message early 1.7x, speech plus music 2.0x and 2.1x, CTA 1.9x, product shown more than once 2.7x, emoji 2.5x top-20% likelihoods (read; association, ads, method not published in the page).
- Facebook IQ 2016-04-20: 2,183 video-ad ratings of 965 ads, Q4 2014 to Q4 2015, US and EMEA; 0.25s of exposure is enough to recall mobile feed content (Fors Marsh Group); 1.7s average on mobile feed content (read; the page quotes both "850" and "965" ads).
- LinkedIn 2025: 7 to 15s videos, up to 300% completion lift (read; method not published).

### Claims with no traceable independent source

- "85% of Facebook video is watched without sound": Digiday 2016 headline, built from publisher statements (LittleThings, Mic, MEC) and a range from PopSugar of 50 to 80%; no audit (secondary).
- "69% of people view video with the sound off in public places" and "92% view with sound off on mobile": Verizon Media and Publicis Media study, April 2019, reported as 5,600+ US consumers, self-reported, commissioned by an ad seller; I saw it only in write-ups (secondary).
- "79% of LinkedIn feed video is watched muted": not found on a LinkedIn page I read.
- "The first 3 seconds decide everything" and "viewers decide in 1 to 3 seconds": repeated by creator blogs; the only first-party numbers I found are 0.25s recall and 1.7s per feed item (Facebook IQ 2016) and TikTok's 3 and 6 second advice, none of which is a measured drop-off curve.
- A fixed "YouTube viewed-vs-swiped must be above 60 to 70%" cutoff: forum anecdotes only.
- TikTok "93% of top videos use sound" style claims: I found no source.
- "Under 6 minutes" as a hard drop-off for any video: Guo et al. recommend segmenting short; the exact threshold I could not verify from the text I read.

## C. Learning from very short vertical video

- Direct tests are few, small and mostly immediate.
- Stavrinou, Constantinides, Belk, Vassiliou, Liarokapis and Constantinides, "The Reel Deal", CHIGreece 2025, arXiv 2509.05962, submitted 2025-09-07 (read): 62 university students, between-subjects, a 10 to 15 minute lecture versus 5 to 6 LLM-generated reels of 30 to 60 seconds.
  Quiz (6 items) 93.85% (SD 7.89) versus 79.72% (SD 16.98), p = 0.0001; quiz time 328.77s versus 446.23s; revisits 2.90 versus 3.52, not significant.
  Limits: immediate test, six items, the reels were rewritten summaries so content and format are confounded, preprint-style conference paper.
- A 2026 university comparison of multi-segment short-form educational video against long-form reports higher engagement and satisfaction and no significant retention difference on a one-week delayed test (PMC12657513; fetch blocked by a browser check, so this is from a search summary only; secondary, unverified details).
- Nano-video work on TikTok, YouTube and Moodle (1 to 2.5 minutes) argues minimalist design reduces extraneous load; it rests on engagement data (search summary, secondary).
- A student survey (166 medical students) reports 86% saying short-video making improved assimilation; perception, not measured recall (search summary, secondary).
- Event segmentation: a 2025 npj Science of Learning paper (vol. 10, art. 86, 2025-11-26, DOI 10.1038/s41539-025-00378-3) found that watching randomly selected short videos was associated with poorer memory for a continuous movie afterwards and weaker eye synchronisation at event boundaries; the authors point at algorithmic curation, not the format (abstract via search summary, secondary).
  This says nothing about learning from a short video itself.
- What carries over from the existing notes: segments of 15 to 60 seconds, voice synced to action, highlight the target, show the result (Plaisant and Shneiderman 2005, van der Meij; `instructional-video-evidence.md`).
- Pacing that helps retention without hurting comprehension: the only direct evidence is speeded lecture audio (Murphy 2022, secondary), with a ceiling near 2x; no study I found tests pacing of narrated screen demos in vertical.
- Bottom line: short vertical video reliably raises engagement; it is not shown to raise learning on its own; keep the teaching laws.

## D. What should differ, and what should not

### Should differ in the vertical and square cut

| Element | Landscape master | Vertical, square, feed cut | Basis |
|---|---|---|---|
| First 3 seconds | Outcome in 3 to 5s, calm title allowed | Outcome as text at frame 0, voiced within 1s, no title card | TikTok 3s and 6s, Meta 5s (change 1) |
| Text placement | Standard margins | Inside 14% top, 35% bottom, 6% sides in 9:16; text clear of the right rail | Meta Ads Guide; kit already encodes it |
| Text size | 28px chrome at 1920 | At least 32px chrome and about 38px captions at 1080 wide | Derived (change 5) |
| Captions | Burned in | Burned in, same line rules, band inside the safe zone, SRT as well | LinkedIn, Facebook IQ |
| Scene length | Calm holds per style | Same readable holds, shorter subtask holds, test faster cuts only in `hype` | Judgment (change 6) |
| Scenes | All | Drop scenes marked non-essential; target 60s or less for howto and explainer | LinkedIn 15 to 30s ads, Guo; judgment (change 4) |
| End | Outro card, credit line | Result and spoken "Now try it" above the zone; one CTA for promo | TikTok, Meta (change 7) |
| Length cap | 180s | Under 180s so it counts as a Short | YouTube Blog 2024-10-03 |

### Should not differ

- Every label, number and order of steps: "Every frame accurate" and "Grounded claims" hold in every cut.
- Captions match the voice verbatim; if the vertical narration is cut, its captions are rebuilt from that narration.
- No flashing (WCAG 2.3.1), no hype words, no invented claims, the same fictional data.
- Orient, point, act, result: the target is still highlighted and the result still held; vertical zooms tighter rather than skipping the highlight.
- Real product screens, same theme and colours, contrast at 4.5:1.
- One job per video, outcome first.
- Narration quality: voice leads, music ducked under it.

### Conflicts to decide

- Hook at frame 0 versus a calm landscape title: vertical wins, because it is the same law (outcome first) at a tighter clock.
- Per-format captions versus shared `captions.srt`: needed only if scenes are cut; without a cut list nothing changes.
- Safe zone versus tall highlights: highlight wins, the caption moves up inside the zone.
- TikTok "5 to 10 words per second" versus the 0.3s-per-word law: the law wins.
- Faster pace versus "Readable": readable holds win; tighten only silent holds.

## Not checked

- TikTok's actual downloadable safe-zone file and organic creator guidance; the TikTok recommended in-feed length (21 to 34s) was seen only in a search summary.
- Instagram's own page for the 3-minute Reels length and its "hook in 3 seconds" line (search snippets only); Instagram caption help page.
- YouTube Shorts organic best practices (Creator Academy, Creator Insider); Shorts safe zone (none found).
- Pinterest, Snapchat, X, Facebook organic, Threads: read only through search summaries or not at all.
- The original Verizon and Publicis 2019 report, the Digiday 85% article text, any LinkedIn page for "79%".
- Full text of Gernsbacher, Murphy et al., the npj 2025 paper, the 2026 short-versus-long comparison (PMC blocked), and the Guo paper body (only the abstract was readable).
- Apple and Android minimum text size guidance (used only as an arithmetic check, unverified).
- Whether the kit's how-to and explainer caption plates sit inside 14/35/6 in practice; I only read the promo karaoke plate code comments.
- Whether the existing `square` and `feed` formats need the 35% bottom zone: feed placements outside full-screen Reels draw their UI outside the video, and I found no platform page that gives a safe zone for 1:1 or 4:5, so the current "vertical and feed" wording in `design-floor.md` may over-constrain `feed`.
- No video was rendered and nothing in the repo was changed except this file.
