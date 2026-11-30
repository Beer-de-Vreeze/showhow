# Promo craft research for showhow promo mode

Scope: how to make a B2B software promo persuade (script, benefits, proof, voice, sound, hook, failure modes).
Not repeated here: platform specs, length, muted viewing, CTA and brand timing, legal rules (see `commercial-video.md`).
Date checked for every source: 2026-11-30.

## Read this first: evidence quality

WebFetch failed in this session (the fetch model was unavailable, and two primary URLs returned 400 or 404).
Every source below is a web-search summary, not a page I read in full.
I did not watch any of the teardown videos, so no second-by-second timing in this file comes from my own viewing.
Where a timing appears, it comes from a written breakdown and is marked as such.
Most "what works" claims come from vendor blogs.
Treat numbers (dB, BPM, words per minute) as rules of thumb, not research findings.

## 1. Script frameworks for a short product ad

### The frameworks in one line each

- Problem-Agitate-Solve (PAS): name the pain, twist it once, offer relief. [S9]
- Before-After-Bridge (BAB): show the painful now, the wanted outcome, then the product as the bridge. [S9]
- StoryBrand (SB7): the customer is the hero with a problem; the brand is the guide with empathy and authority, a simple plan, one call to action, stakes and a success picture. [S10]
- Jobs-to-be-done (JTBD): frame the buyer's situation as "When [observable moment], I want [motivation], so I can [outcome]". [S11]

### What the sources say about fit

- PAS suits an acute, specific pain the viewer already feels; keep the agitation to one beat. [S9]
- BAB suits a visible transformation and audiences put off by hard-sell tone; it leans on hope, not fear. [S9]
- StoryBrand's own caution: fear is "the salt", a pinch is enough; the internal frustration sells more than the external problem. [S10]
- JTBD is not a script form.
  It is a way to write the hook: the "when" clause must be an observable moment, in the buyer's words, not "when I want to grow". [S11]
- One source notes JTBD is contested as a copy tool and may suit product decisions better than messaging. [S11]

### Fit with the fixed 5-part structure

| Framework | Hook | Promise | Benefits | Proof | CTA | Verdict |
|---|---|---|---|---|---|---|
| PAS | Problem | Solve (product named) | Solve, shown | - | - | Fits; the Agitate step is one clause inside the Hook, not a scene. |
| BAB | Before | After + Bridge (product) | Bridge, shown as before-to-after on screen | - | - | Fits best for a desktop assistant, because the screen can show the after state. |
| StoryBrand | Character + problem | Guide (empathy + authority) | Plan + success | Authority evidence | Direct CTA | Fits as a checklist; do not give it a scene each. |
| JTBD | The "when" moment | The promise as the "so I can" | One benefit per job | - | - | Use it to write the Hook line and each benefit's one result. |

Recommendation: write the Hook with JTBD (a real moment), run the body as BAB (benefits show before to after on one real screen), and borrow StoryBrand's single-CTA and "customer is the hero" rules.
Do not use pure PAS with heavy agitation; the `release` style and B2B legal posture favour a light touch.

### Worked example, 45 seconds

Fictional product: "Quill", an AI assistant on a Windows desktop that answers from the user's own files.
All numbers and claims below are invented for the example and would each need a source in a real run.
Word count 78 spoken words for 45s, about 104 words per minute, which is deliberately slow so the screens can breathe.

| Time | Scene | On screen | Voiceover |
|---|---|---|---|
| 0-3s | Hook | Text: "Which file had the supplier terms?" Small Quill mark and URL from frame 1. | "Somewhere in 4,000 files is the answer." |
| 3-8s | Promise | Quill name large, panel opens on a real Windows desktop. Text: "Ask your files." | "Quill is the AI assistant on your Windows desktop. Ask in plain words." |
| 8-20s | Benefit 1 | Real search panel: typed question, answer appears with the source file and page cited. Result card: "12 seconds". | "Ask a question. Quill answers from your own files and shows the page it used. Twelve seconds, not twenty minutes." |
| 20-32s | Benefit 2 | Select a contract, type "summarise the changes", one-page summary lands in a draft email. Result card: "1 page". | "Pick a contract. Say what you need. You get one page, ready to paste into your email." |
| 32-39s | Benefit 3 | Settings screen showing local processing. Result card: "Stays on your PC". | "Your files stay on your machine. Nothing leaves unless you send it." |
| 39-45s | CTA | Text: "Try Quill on your own files." URL large. Music hits, then a short silence under the last line. | "Try Quill on your own files. Book a demo at quill dot example." |

Notes on the example:

- The Hook is a buyer moment ("which file had...") not a feature.
- Each benefit ends on one result shown as a card and spoken, which satisfies P-described.
- The proof beat is left out because nothing sourced exists; the spec allows that.
- The URL is spoken as words because TTS reads URLs badly (see section 5).

## 2. Teardowns

Limit: I could not watch these videos or fetch the pages.
Patterns come from written breakdowns of the videos (S1 to S8), so confidence is medium at best.
Second-by-second timings are NOT verified; where none is given, the sources did not give one.
Before turning any pattern into a hard rule, watch the video with a stopwatch.

### 2.1 Linear (feature launch reels)

- Length 45-90s, one job-to-be-done per video, dark UI, minimal narration. [S1]
- Shots hold 5-7s because the UI carries the point. [S1]
- Hook example: the news is typed into the product's own input box, then a realistic question is asked. [S1]
- Another reel time-boxes the promise ("in 60 secs") as the hook. [S1]
- Pattern: the hook is a real input in the real UI, not a claim about it.

### 2.2 Notion Calendar launch (Jan 2024)

- Sources conflict on length (1:20 vs about 90s) and on whether live action appears. [S1][S2]
- Described as no talking head, all UI, walking a linear path through scheduling, blocks and integrations. [S1][S2]
- Capture the start state, the key action, the result state. [S2]
- Pattern: follow how a person moves through the product, not a stack of unrelated feature cards.

### 2.3 Figma (Config reels and Specs clip)

- Keynote content is cut into 30-120s reels; the short clips get ruthless about time to the moment the feature visibly works. [S1]
- In the Specs clip, one oversized "+ Spec" button with the pointer on it makes the key control unmissable. [S1]
- Pattern: enlarge or isolate the one control that does the work; do not make the viewer find it.

### 2.4 Stripe

- Treats the API as hero, with motion graphics of code and payment flows, aimed at technical buyers, under 90s. [S1]
- One analysis says Stripe used a continuous music bed and buried micro-interaction sounds, while Figma and Airtable used tactile click sounds. [S1]
- Pattern: pick one sound philosophy (continuous bed or tactile clicks) and keep it for the whole video.

### 2.5 Loom AI launch (2023)

- First-person narration over the real UI showing summaries, action items and titles. [S1]
- A second source says the story is "follow-up work no longer needs manual effort": show the original task, the new interaction, the changed output. [S2]
- One source says it teased meeting friction, then cut sharply to the fast UI. [S1]
- Pattern: before state, one interaction, after state, in that order, all on the product.

### 2.6 Apple (product films, limited evidence)

- Guides describe "show, don't tell", short on-screen phrases, sometimes no voiceover at all. [S5]
- A launch-video guide recommends alternating tempo (fast, slow, fast) and treating silence as a marked beat so edits do not fill it by accident. [S5]
- On-screen cards under seven words so they can be read twice in two seconds. [S5]
- Pattern: text cards short enough to read twice; silence written into the script.
- Weakest evidence of the six: no real Apple teardown was found, only generic guides.

### 2.7 Cross-cutting dataset (low trust)

- A write-up of 720+ AI and startup launch videos reports a "4-beat storyboard" and 0-second UI cold opens as common. [S3]
- Median length of recent SaaS launches is about 50 seconds, one line of on-screen text per scene. [S1]

### Repeatable patterns

1. Open on the real UI doing something, with the buyer's situation as text on top.
2. One idea per video; one job per benefit.
3. Hold each screen 5-7s so a viewer can see what changed.
4. Show start state, action, result state for every benefit.
5. Isolate or enlarge the control that does the work.
6. One line of text per scene, under seven words.
7. Reach the "it works" moment fast; everything before it costs viewers.
8. One consistent sound philosophy; silence is planned.

## 3. Writing benefits that land

### Specificity (primary, old, still cited)

- Hopkins, "Scientific Advertising" (1923): exact figures keep full weight; the same claim without a number leaves doubt. [S6]
- His examples: "prices reduced" lands weakly, "prices reduced 25 per cent" lands fully. [S6]
- Why it works: vague claims are expected from any seller and get discounted to zero; a specific claim can be proved wrong, so it is believed more. [S6]
- Caveat from the same review: a precise number without context or from a weak study can mislead. [S6]
- Ogilvy endorsed the book strongly. [S6]

### Rules for a benefit line

- Format: verb + object + one result.
  "Ask a question, see the source page, in 12 seconds."
- The result is a number, a file, a state or a time, and it is visible on the screen at the same moment.
- If the number cannot be sourced, show a state instead ("the file opens at the cited page").
- Replace "fast", "easy", "powerful" with the measured thing.
- Ask "so what?" after each feature; keep only the answer. [S12]
- Each benefit gets one screen and one result, not a tour.

### Line length and pace for voiceover

| Use | Words per minute | Words per second | Source |
|---|---|---|---|
| Tutorial or step-by-step demo | 120-140 | about 2.0-2.3 | [S7] |
| Product overview | 140-150 | about 2.3-2.5 | [S7] |
| Broadcast ad read | 150-180 | 2.5-3.0 | [S7][S13] |
| Paid social, muted-first | about 110-120 | about 1.9 | [S7] |

- A 30s ad is about 75 words at 2.5 words per second; write 60-75 to leave room for pauses and music builds. [S13]
- Breaths and edited pauses add 10-15% to runtime. [S7]
- Numbers, URLs and phone numbers take longer to say than they look. [S13]
- Dense or technical terms need a slower pace. [S7]
- Recommendation for showhow: a promo is a demo-over-ad hybrid, so budget about 100-120 words per minute of narration, which is 75-90 words for 45s.

### On-screen text

- Under seven words per card, readable twice. [S5]
- Caption chunks of 4-7 words (already in `commercial-video.md`, from LinkedIn).

## 4. Proof that moves B2B buyers

Evidence is thin and mostly vendor-sourced.

- Closest direct comparison found (UserEvidence survey, via CaseLeap): 51% of buyers rank statistical evidence among the most trustworthy types, 49% case studies or testimonials; 57% of sellers think peer recommendations are most trusted, so sellers misjudge buyers. [S14]
- Specificity is called the strongest predictor of testimonial effectiveness (vendor claim). [S14]
- Testimonials work late, when the buyer decides whether to trust you with budget; early awareness gains less. [S14]
- Logo walls are described as validation but with the weakest evidence; enterprise buyers respond to quantified case studies first. [S14]
- The B2B Institute adds that rational proof matters in procurement and technical review and works best when it confirms confidence the brand already built. [S4]
- The 78% "logos influence enterprise decisions" figure could not be verified; do not use it.

### Presenting proof in 3-5 seconds

1. A single metric with who and what: "Cut report time from 2 hours to 7 minutes - Customer, Dept." beats a quote if the number is sourced.
2. A short quote only when it names a result, on screen as text plus a small name and role, under 12 words.
3. A logo alone is decoration; use it only next to a metric or quote, never as the proof.
4. Always on screen with the source line; speak the number (P-described).
5. For AI Workbench there is no customer proof until the user supplies it with `permission: yes`; skip the beat, per `promo.md`.

## 5. Voiceover direction and TTS

### Direction for ads (human voice)

- Tone: confident and conversational, like one colleague showing another; no announcer voice for B2B software. (Expert consensus, secondary.)
- Pace: slower than a podcast because viewers also read; speed up slightly in the Hook, slow at the result and CTA. [S7]
- Emphasis: stress the result word (the number or state), not the verb.
- Leave air before the result card so the eye can land.
- Voiceover sits above the music by 6-12 dB, with ducking. [S15]

### Kokoro (now)

- Pacing comes from punctuation and sentence length only; no markup for pauses or emotion. [S16]
- Full stop gives a clear pause, comma a small one, question mark changes the melody; "a comma is a beat". [S16]
- SSML tags, `[happy]` style markers and ALL CAPS are ignored or read aloud; do not put them in the text. [S16]
- Measured pause control: each separately synthesised chunk carried about 0.78s of edge silence; one developer trimmed it and re-added 0.3s at a clause, 0.5s at a sentence, 0.8s at a paragraph. [S16]
- Speed multiplier works best at 0.95-1.05. [S16]
- Best input length is roughly 100-200 tokens; very short inputs get weaker. [S16]
- Write numbers and years as words; write URLs and acronyms phonetically ("quill dot example"); brand names may need phonetic respelling or IPA. [S16]
- Implication: synthesise each scene as its own chunk, trim edge silence, and place pauses in the timeline, not in the text.
  Keep sentences short enough for one breath (target 6-12 words for Hook and CTA, 8-16 elsewhere).

### ElevenLabs (later)

- v3 and v4 do not support SSML `<break>`; control pauses with ellipses, line breaks, punctuation and the `[pause]` tag. [S17]
- `<break time="1.5s" />` works on Multilingual v2, Flash v2 and v2.5, up to 3 seconds, and too many can cause problems. [S17]
- Pacing tags exist (`[deliberate]`, `[slows down]`, `[emphasized]`); use one or two per line, right before the word they affect, never contradictory tags together. [S17]
- Tags amplify a voice but do not transform it; the chosen voice must already be close to the delivery. [S17]
- Implication: keep a pause-mark in the plan's narration that the renderer translates per engine (silence insert for Kokoro, tag or break for ElevenLabs), instead of writing engine syntax into the script.

## 6. Music and sound

- Pick a bed that has room to build, not one that starts at full energy and stays there. [S15]
- Tempo rules of thumb: 90-110 BPM for SaaS and explainers so the voice stays clear; 100-128 for paid social. [S15]
- The B2B Institute guidance: good music strongly lifts positive emotion; happiness is the most valuable emotion, surprise second. [S4]
- Build to the CTA: subdued motif for the hook, added layers through the benefits, peak at the product reveal or CTA, cut or thin the music right before the final line. [S15]
- Silence as emphasis: removing music just before a key line often sharpens attention more than adding an instrument; write the silence into the script so edits do not fill it. [S5][S15]
- Do not put maximum emphasis on hook, reveal, offer and CTA at once. [S15]
- Sound design: one philosophy per video, either continuous bed (Stripe-like) or tactile clicks (Figma-like); sound on a silent UI is said to make it feel less broken. [S1]
- Mix: duck music under voice automatically; check on laptop and phone speakers. [S15]
- Optional: a 3-5 second sting reused on every end card builds a sound asset over many videos. [S15]
- Check licensing of every bed; library and social-platform music licences differ. [S15]

## 7. The hook

### What the sources agree on

- The first frame's on-screen text is the real hook on LinkedIn because video autoplays muted. [S18]
- Specificity beats cleverness: name the exact buyer, pain or outcome. [S18]
- Duplicate the post's text hook into the video's opening scene. [S18]
- Avoid logo animations, slow intros, "Hi, I'm from X", agenda slides. [S18]
- Do not overpromise; skeptical B2B viewers punish inflated hooks (one source claims 58% unfollowed after misleading hooks, vendor figure). [S18]

### 10 hook patterns for B2B pain (adapted to the `release` style)

Examples are for a fictional file-search assistant; all numbers must be sourced in a real run.

1. Moment: "It's 4:45 and the contract clause is somewhere in your files." (JTBD "when" moment)
2. Named buyer: "Procurement teams: where is the signed supplier version?"
3. Quantified waste: "20 minutes to find one file. Four times a day." (needs a source)
4. Plain question: "Which of these 4,000 files has the answer?"
5. Enemy: "Your folder structure is not a search engine."
6. Result first: "A one-page summary of this contract, in 12 seconds." (needs a source)
7. Before/after split: "Before: 14 tabs. After: one question."
8. Contrarian: "More folders will not fix this." (keep factual, no competitor claim)
9. Time-box: "Find any file in your PC in under a minute." (needs a source)
10. Insider honesty: "Everyone has a file they cannot find." (relatable, low claim, safest for `release`)

Patterns 3, 6, 9 are numeric and trigger P-need if the number is unsourced.
Patterns "fired our best salespeople", "I spent $200K" and confession hooks are creator-voice and do not fit a company promo.

### What kills a hook

- Logo or brand animation first. [S18]
- A claim anyone could make ("save time", "supercharge"). [S12][S18]
- A feature name instead of a buyer moment.
- Text too long to read in 2 seconds (over about 7 words). [S5]
- Hook that the Promise does not answer (curiosity gap with no payoff).
- Jargon the buyer would not say to a colleague. [S12]
- A hook that needs sound to work.

## 8. Failure modes checklist

Use as a review gate; each item is a yes/no.

- [ ] Opens on a logo, founder intro, or dashboard instead of a buyer pain. [S12]
- [ ] More than three benefits, or a feature list. [S12]
- [ ] Any feature stated without its result ("so what?" unanswered). [S12]
- [ ] Jargon the buyer does not use; fails the "explain it back" test with three outsiders. [S12]
- [ ] Abstract shapes or stock footage instead of real product UI. [S12]
- [ ] Outdated or generic UI on screen. [S12]
- [ ] Video unreadable with the sound off. [S12]
- [ ] Vague CTA ("Learn more") instead of one named action. [S12]
- [ ] Length wrong for the placement (see `commercial-video.md`). [S12]
- [ ] Narration faster than viewers can read the screen text.
- [ ] Every beat at maximum emphasis; no silence, no slow moment. [S15]
- [ ] Number on screen not spoken, or spoken number not on screen.
- [ ] Music drowns or competes with the voice. [S15]
- [ ] Proof is a logo with no claim.
- [ ] Brand only on the end card, with nothing distinctive earlier. [S4]
- [ ] Ending frame loses the CTA or URL (dead frames after CTA). [S5]

## Rules for promo.md

Ranked by expected impact, then cost to apply.
`CONFLICT` marks a rule that disagrees with the decided structure; `TENSION` marks a mild mismatch the structure already handles.

1. Write the Hook as the buyer's specific moment or named pain in the buyer's words, under 7 words on screen; no logo, feature name or generic claim. [S11][S18]
2. Every benefit follows start state, one action, result state on one real screen, and ends on one result (number, file or state) that is on screen and spoken. [S2][S6]
3. Use a number only when sourced; otherwise show a state.
   Replace "fast/easy/powerful" with the measured thing. [S6]
4. Hold each real screen 5-7 seconds; enlarge or isolate the one control or result that matters. [S1]
5. One idea and one job per benefit; two benefits are better than three when the story is thin. [S12]
6. Budget narration at about 100-120 words per minute (75-90 words for 45s), 8-16 words per sentence, 6-12 for Hook and CTA, and one breath per sentence. [S7][S13]
7. Text cards under seven words, one per scene, readable twice. [S5]
8. Write pauses and silence into the script as marks, and let the renderer translate them per engine: separate chunks with measured silence for Kokoro, ellipsis or tags for ElevenLabs.
   Spell URLs and numbers as words. [S16][S17]
9. Music: a bed with room to build, ducked under the voice, thin or cut just before the final CTA line, one sound philosophy throughout. [S15][S1]
10. Proof, when present, is one sourced metric (or a short quote naming a result) with who and what, shown 3-5 seconds, spoken; a logo never stands alone. [S14]
11. Brand with a small distinctive asset from frame 1 and name the product by 5 seconds; a branded end card alone is not enough. [S4]
    TENSION with "hook first": already resolved by the persistent mark in `promo.md`.
12. Run PAS as one clause inside the Hook and BAB across the body; no multi-beat agitation. [S9][S10]
13. Close on the CTA and URL, hold the last frame, no dead frames after it. [S5] 
14. Review every draft against the failure-mode checklist in section 8 before Stop 1.
15. Teaser: the product name must be visible in the teaser's hook or benefit scene, because the teaser drops the Promise scene.
    TENSION: the teaser structure (hook, benefit, CTA) omits Promise; the persistent mark covers it only if it names the product.
16. CTA appears once at the end only (decided).
    CONFLICT: Wistia-style data (via `commercial-video.md`) favours a CTA early in sub-60s videos; mitigate with the URL visible from frame 1, which is already decided, and do not add a second CTA.
17. Narration at 8-16 words per sentence is the decided range.
    TENSION: Kokoro and ear-first reading favour shorter; keep the decided range but prefer 8-12 and break long ones at a clause.
18. Do not use faces or an on-screen speaker to say the brand (Google ABCD finds on-screen audio brand mentions beat voiceover ones). [S5b]
    CONFLICT only if the user later wants people; the decided structure has no people, so ignore for now.

Conflicts and tensions with the decided structure, summary:

- Early CTA vs single end CTA (rule 16): real conflict with Wistia data; resolved by the existing persistent URL.
- Teaser drops Promise (rule 15): add a product-named mark requirement to P-teaser.
- Sentence length 8-16 (rule 17): mild tension with TTS; no change required.
- Promise by 5s and hook by 3s: consistent with all sources; no conflict.
- Hype style: nothing here recommends hype wording; `hype` should change pace, cuts and music energy, not claims.

## Sources

All checked 2026-11-30.
"Search summary" means I only saw a search-engine summary of the page; "read" means I read the page text directly.
No source was read directly in this session.

| ID | Source | URL | Method |
|---|---|---|---|
| S1 | Arcade, 10 AI-powered product launch examples (Linear, Notion, Figma, Stripe, Loom) | https://www.arcade.software/post/product-launch-video-examples | Search summary |
| S2 | TapVid, 8 product launch video examples | https://tapvid.ai/blog/product-launch-video-examples | Search summary |
| S3 | ShipScenes on dev.to, 720+ launch videos and the 4-beat storyboard | https://dev.to/shipscenes/we-analyzed-720-ai-startup-launch-videos-openai-linear-cursor-raycast-here-is-the-4-beat-43c | Search summary |
| S4 | LinkedIn B2B Institute, principles of B2B marketing, plus Marketing Week "Three rules" | https://business.linkedin.com/marketing-solutions/b2b-institute/b2b-research/trends/principles-of-b2b-marketing ; https://www.marketingweek.com/three-rules-more-effective-b2b-marketing/ | Search summary |
| S5 | Google ABCD playbook and Ads Help; generic launch-video guides for pacing and silence (Apple section) | https://www.thinkwithgoogle.com/_qs/documents/8472/ABCD_Complete_V7b_HR_1.pdf ; https://support.google.com/google-ads/answer/14783551 ; https://www.productmarketingalliance.com/3-product-video-examples-that-get-it-right/ | Search summary (first PDF fetch returned 404 on an older URL) |
| S5b | Google ABCD, audio brand mentions by on-screen people | https://business.google.com/us/think/future-of-marketing/youtube-video-ad-creative/ | Search summary |
| S6 | Hopkins, Scientific Advertising (1923), with commentary | https://copywritersroundtable.com/wp-content/uploads/2009/09/Scientific_Advertising.pdf ; https://kingmancomms.com/kingman-book-reviews/scientific-advertising-review/ | Search summary (primary text exists, not read) |
| S7 | Words-per-minute guides (Motiongraphix, VideoPrompter, Lance Blair, Parlixa) | https://motiongraphix.io/explainer-video-words-per-minute/ ; https://videoprompter.app/blog/best-words-per-minute-for-video | Search summary |
| S9 | Before-After-Bridge vs PAS guides | https://dowordsgood.com/before-after-bridge-formula-ad-trick/ ; https://radianceimpact.com/insights/ad-copywriting-frameworks | Search summary |
| S10 | StoryBrand SB7 overview and workbook | https://storybrand.com/downloads/StoryBrand-Online-Marketing-Course-Workbook.pdf ; https://www.impactplus.com/learn/what-is-the-storybrand-framework | Search summary |
| S11 | Jobs-to-be-done for marketers; Moesta and Spiek talk; Intercom | https://oppira.com/guides/jobs-to-be-done-for-marketers/ ; https://businessofsoftware.org/talks/bob-moesta-and-chris-spiek-uncovering-the-jobs-to-be-done/ ; https://www.intercom.com/blog/podcasts/podcast-bob-moesta-on-jobs-to-be-done | Search summary |
| S12 | B2B SaaS explainer mistake roundups (Vidpros, Motiongraphix, ContentBuck, Full Send) | https://vidpros.com/saas-explainer-video ; https://motiongraphix.io/explainer-video-mistakes/ ; https://fullsendagency.co/blog/features-or-outcomes-the-saas-product-video-mistakes-that-kill-conversion | Search summary |
| S13 | 30-second ad script word-count guides (APM guidance cited by Spark UGC, Granary, Robert Starling) | https://www.sparkugc.com/resources/ad-script-length-words-per-second ; https://robertstarling.com/how-many-words-fit-in-a-30-second-commercial-a-voiceover-script-timing-guide/ | Search summary |
| S14 | Social proof in B2B (CaseLeap citing UserEvidence; ReelFlow; vendor blogs) | https://www.caseleap.com/post/b2b-testimonial-case-study-statistics ; https://www.reelflow.com/insights/how-effective-is-video-for-b2b-marketing | Search summary (vendor sources) |
| S15 | Music and sound for product video ads (Closer Music, Puritano, Song Creator Pro, ROASPIG, Benly) | https://closermusic.com/blog/how-to-choose-music-for-new-product-videos ; https://www.puritano.com/post/sound-design-in-commercials ; https://benly.ai/learn/ad-creative/sound-design-video-ads | Search summary (vendor blogs) |
| S16 | Kokoro TTS punctuation and pacing guides; pacing pull request | https://deapi.ai/blog/kokoro-tts-guide-how-to-control-41-voices-with-nothing-but-punctuation ; https://kokoroweb.app/en/blog/kokoro-tts-voice-quality-tips ; https://github.com/jarida-io/goose-in-a-pond/pull/773 | Search summary (third-party, not hexgrad's own docs) |
| S17 | ElevenLabs best practices, v3 audio tags, pauses help article | https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices ; https://elevenlabs.io/blog/v3-audiotags ; https://help.elevenlabs.io/hc/en-us/articles/13416374683665-How-can-I-add-pauses | Search summary |
| S18 | B2B video hook roundups (Komet Media, OpusClip, Vidico, FluxNote) | https://www.kometmedia.com/blogs/100-hook-examples-for-b2b-sales-videos ; https://www.opus.pro/blog/linkedin-video-hooks-formulas ; https://vidico.com/news/best-video-hooks/ | Search summary |

## What I did not verify

- I read no page in full; every source is a search summary, so quotes and numbers should be re-checked at the source before they become hard rules.
- I did not watch any teardown video; the teardowns are secondhand and have no second-by-second timings.
- No Apple, Stripe or Loom video was analysed directly; the Apple section rests on generic guides.
- The Notion Calendar length (1:20 vs about 90s) and live-action claim conflict between sources.
- Wistia and Vidyard primary reports were not re-read here; proof-type effect comes from vendor blogs and one UserEvidence survey via CaseLeap.
- The LinkedIn B2B Institute claim "emotional B2B is 7x more effective" is cited from summaries; the IPA/B2B Institute PDF was not opened.
- The Binet and Field 5 principles PDF and the System1 "Cashing In On Creativity" figures were not opened.
- Kokoro's pause timings (0.78s edge silence, 0.3/0.5/0.8s) come from one developer's pull request; measure them on our own build.
- ElevenLabs tag behaviour changes between model versions; re-check the current docs when switching.
- dB and BPM figures are vendor rules of thumb.
- Not researched: books by Ogilvy, Sugarman, Schwartz, Miller (only secondary summaries), Vidyard or Wistia craft guides specifically on script, accessibility of caption styling, and non-English (Dutch) VO pacing.
