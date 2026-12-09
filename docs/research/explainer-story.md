# Explainer script craft: hook, curiosity, reasons, structure

Scope: how to write the narration of a 60-120 second explainer about a topic, a behaviour or a policy so people keep watching and remember it.
Date read for every source: 2026-12-08, unless a source says otherwise.
Rules apply to `skills/showhow/references/explainer.md` and `references/step-2-plan.md`; nothing was changed there.

## Summary

- A good explainer opens on a gap the viewer wants closed (a concrete question or surprising claim about their own world), not on the topic name; this does not break "outcome first" if the outcome is stated as that gap plus a promise.
- Interesting facts help only when the explanation needs them: the seductive-details literature says interesting but irrelevant material lowers learning, so the surprising fact must be the reason for a rule, not decoration.
- Every rule travels with its reason (the mechanism or who gets hurt); evidence for this is strong for motivation and internalising rules, weak and partly unreplicated for the famous "because" study.
- Shape the whole script as setup, problem, wrong way, right way, payoff; stories beat essays for memory and comprehension in a large text meta-analysis, but there is no video-specific evidence.
- Evidence quality is uneven: most curiosity work is lab trivia, most narrative work is text, and I could read abstracts but not full texts of most papers, so effect sizes below are mostly absent or secondary.

## D. Rules showhow's explainer should adopt (ranked by effect for effort)

Rules are written so an agent can follow them and a gate in `plan_gates.py` could test them.
"Gate" means a mechanical check on the plan text; "judgement" means a reviewer must decide.

### R1. Open on the gap and the stake, not the topic

- The first voiced sentence is at most 12 words (about 5 seconds at 2.5 words per second) and is a concrete claim or question about the viewer's world, with a noun from the topic.
- The second sentence promises the answer and its size: "Three habits keep yours healthy, and each has a reason."
- Banned openers: "This is how to", "Welcome", "In this video", "Today we", "Let's talk about".
- The Outcome scene's `On screen:` repeats the claim or question in at most 8 words, so it works muted.
- Gate: scene 1 narration is at most 12 words in its first sentence, contains a question mark or a number or a digit-free concrete noun from `## Sources`' topic, and matches none of the banned openers; `On screen:` is present and at most 8 words.
- Tie to evidence: A1 (information-gap, prediction), A2 (curiosity helps modestly), A5 (Brewer and Lichtenstein: showing the outcome before the events creates curiosity).
- Conflict: "Outcome first, within 5 seconds" (SKILL.md Teaching laws) and the explainer's Outcome scene ("what you'll understand").
  Reconcile: the outcome is the question the video answers plus the promised size of the answer.
  "Axolotls can bite each other. Three habits stop it." is an outcome; "This is how to keep an axolotl healthy" is a topic label.
  Also keep "Name the parts" as scene 2 (pre-training, Mayer 2002 per `explainer.md`) and cap it at 8 seconds so the hook is not buried.

### R2. Every rule carries its reason, in the same or the next scene

- A point is: the rule, then one sentence of why (the mechanism, the consequence, or who gets hurt).
- Name a person or thing that is affected, not an abstract risk: "a bigger one bites the smaller one's gills" beats "this can cause injury".
- No more than two imperative sentences in a row without a sentence that is not an imperative.
- Gate: split narration into sentences; a sentence is imperative when its first word is a bare verb from the bold-label or a short verb list; fail on 3 imperatives in a row; fail a point (imperative scene) whose own scene and next scene contain none of "because", "so ", "otherwise", "which means", "or else", "that way" or a sentence naming a consequence (judgement for the rest).
- Tie to evidence: B3 (rationale and internalisation, Deci 1994; patient-focused hand-hygiene signs, Grant and Hofmann 2011; awareness campaigns fail on information alone, Bada et al.).
- Conflict: SKILL.md already allows "at most one of why" per action, and explainer "one scene per voiced sentence".
  Reconcile: the why is its own sentence and its own scene, and in a `scenario` topic that scene is the `wrong` beat showing the consequence.

### R3. Lead with the strongest fact, and make it load-bearing

- Put the most surprising true fact in the hook or the first point, never at 1:10.
- Test every interesting fact: delete it; if a later rule no longer makes sense, it is load-bearing and stays; if nothing changes, cut it or move it to the companion article.
- The hook fact must be used again: a rule or the recap depends on it.
- Gate: take the longest noun phrase of the hook (or a `Hook fact:` field if the plan template adds one) and fail if it appears in no later scene's narration; this is a proxy for "used again", the judgement is whether the later scene needs it.
- Tie to evidence: A3 (seductive details: interesting but irrelevant material harms; small to moderate effect; relevant interest is a different matter).
- Conflict: none with an existing law; it adds a use for "Grounded claims" (the surprising fact must be sourced, `[NEED: ...]` otherwise).
  Note the tension with promo's "hook rule": promos hook on the buyer's pain, an explainer hooks on the topic's surprise, so the two hook rules stay separate.

### R4. Shape the script as setup, problem, wrong way, right way, payoff

- Use the And-But-Therefore spine: what is normal (and), what goes wrong (but), what to do about it (therefore).
- For a behaviour or policy, show the common mistake and its cost before the correct behaviour, as `scenario` already does (`wrong` then `right`).
- Section names are roles, not topics: `Hook`, `Why it matters`, `Point 1..N`, `Payoff`, so a gate can check order.
- Gate: first narration scene is the hook role; every `wrong` scenario beat is followed by a `right` beat (already P-params); the last voiced scene before the outro is a recap (already P-end); add a check that a `Point` section exists after the hook and before the recap.
- Tie to evidence: B1 (narrative beats expository text, large meta-analysis, text only), B2 (misconception-first video, Muller 2008).
- Conflict: explainer shape "Outcome -> Name the parts -> sentence scenes -> Recap".
  Reconcile: the shape stays, the role names are added to the section headings so chapters (`chapters.txt`) still read as what each part explains ("The bite risk", "Water", "Food").

### R5. Three or four points, each with one concrete thing

- 60-120 seconds at 2.5 words per second is 150-300 words; after a hook of about 25 words and a recap of about 25, that leaves room for 3-4 points of 35-55 words each.
- Twenty imperatives is a checklist, not an explainer; cut to the points the viewer would get wrong, and put the rest in `showhow.md`.
- Each point contains one concrete anchor: a number with a unit, a named object, or a worked example.
- Gate: count `### ` sections or `Point` scenes (fail above 4, warn at 5+ imperatives per point); fail a point scene with no digit and no capitalised or bold concrete noun (heuristic, many false positives, so a warning).
- Tie to evidence: B4 (segmenting and signaling help, mostly secondary), B5 (worked examples; unverified this session), C (practitioner convention).
- Conflict: Teaching laws "One job per video" is satisfied; the explainer target of 60-120s is satisfied; P-time already warns above the target.

### R6. Close the loop, then recap in one picture

- The last point or the recap answers the question from the hook, in the hook's own nouns.
- The recap is one or two sentences, 8-16 words each, and states the idea, not a list of steps.
- End on the outcome or the one thing to remember, with no "In summary" and no new call to action unless the user supplies one.
- Gate: the recap scene shares at least one content noun with the hook scene (callback test); recap sentences are 8-16 words.
- Tie to evidence: A5 (curiosity is resolved when the answer arrives), B4 (review helps in some studies and not others, from `instructional-video-evidence.md` section 1).
- Conflict: none; explainer already requires a recap (P-end), this fixes its content.

### R7. Write for the ear, one idea per sentence

- 8-16 words, subject then verb, the key noun repeated instead of a pronoun, the new information at the end of the sentence.
- Numbers and units are written as spoken; contractions are fine.
- Gate: already enforced as 8-16 words; add a warning when a sentence starts with "It", "This", "That" or "They" and the previous sentence has more than one noun candidate (heuristic), and fail words from `BANNED_WORDS` in explainer too (today only hype and promo run P-words).
- Tie to evidence: C (plain language and radio writing guidance; convention, weak evidence).
- Conflict: P-words runs only for hype and promo; SKILL.md says the rule holds everywhere and the gate enforces it only there.
  Reconcile: run P-words for every explainer, since the constraint "no hype words" is stated for every mode and the gate costs nothing.

### Worked example: the axolotl explainer

Facts below are marked `[NEED: source]` because I did not verify them here; P-need would block the render until they are sourced, which is the intended behaviour.

Before (as reported):

> This is how to keep an axolotl healthy at home.
> (then 20 imperatives; "they may eat each other" at 1:10)

After, scenes 1 and 2 (R1, R3):

```
### Hook
Outcome - On screen: "Axolotls bite each other."
Narration: Put two axolotls together and one may bite the other. [NEED: source]
Narration: Three habits keep yours healthy, and each has a reason.
```

Word counts: 10 and 10, so the outcome is voiced by about 4 seconds and the promise by about 8 seconds, and the on-screen line is 4 words.
The bite fact is the hook and is also the reason for point 1, so it passes the R3 test.

After, point 1 (R2, R5; scenario `wrong` then `right`):

```
### Point 1: Same size together
wrong beat - Narration: A bigger axolotl can bite the legs or gills of a smaller one. [NEED: source]
right beat - Narration: Only keep axolotls of the same size in one tank. [NEED: source]
right beat - Narration: If one grows faster, move it out before it bites. [NEED: source]
```

Word counts: 13, 10, 11.
The rule comes after its cost (R4), the reason names who is hurt (R2), and the anchor is a concrete action ("move it out", "same size").
The payoff: the recap says "Same size, cool water, regular food: that is how two axolotls stay whole" (14 words), which reuses the hook's nouns (R6); the temperature and feeding claims need their own sources.

## A. Openings, attention, curiosity

### A1. Curiosity as an information gap

- Loewenstein (1994, Psychological Bulletin 116(1):75-98) proposes curiosity as a feeling of deprivation caused by a perceived gap between what you know and what you want to know. [1]
  - The abstract also says curiosity depends on some prior knowledge and on expecting the information to satisfy it (the second point is from a search summary of the paper, secondary). [1]
  - I could not read the full text; the CMU PDF I fetched was the wrong file.
- Kang et al. (2009, Psychological Science 20(8):963-973), fMRI of subjects reading trivia questions: curiosity correlated with activity in reward-linked regions, more curious subjects paid more tokens or waiting time for answers, and curiosity predicted recall of surprising answers one to two weeks later. [2]
  Abstract only; the fetched summary gave no sample size.
- Gruber, Gelman and Ranganath (2014), fMRI: people remembered information they were curious about better, and also remembered incidental material learned while curious, on immediate and one-day tests. [3]
  Abstract only; journal and sample size not shown in what I read.
- Brod and Breitwieser (2019, npj Science of Learning 4): asking people to generate a prediction before the answer raised curiosity ratings and, in turn, memory for the answer, with larger pupil dilation. [4]
  Numerical-facts task, not video.
- Wade and Kidd (2019, Psychonomic Bulletin & Review 26(4):1377-1387): curiosity was better predicted by what people think they know than by what they know; learning was predicted by curiosity and by actual knowledge; the authors call curiosity's boost to learning small. [5]
  Trivia task.
- A 2025 review (Ten et al., Open Mind, via Europe PMC abstract) describes an inverted-U between knowledge and curiosity: most curious at moderate knowledge. [6]
  Abstract only, 7 accounts reviewed, no new data.
- Implication: the gap must be about something the viewer already half-knows ("pet axolotls are fine alone, right?"), and a question the viewer can guess at is stronger than a topic label.
  Evidence is lab trivia; no video-specific test of a hook line was found.

### A2. Does a hook conflict with "outcome first"?

- No source I found tests "outcome first" against "hook first" in explainer video.
- The nearest evidence is weak and indirect: Guo, Kim and Rubin (2014, 6.9 million edX sessions) show shorter videos hold viewers longer, and YouTube Help says to move compelling content earlier because audience falls over the video (both read 2026-11-27, see `instructional-video-evidence.md` section 2).
- Reading: put the payoff of curiosity (the surprising fact) early, and state the outcome as the gap; the two rules do not collide unless the hook is a joke or a mood piece.
- The 5-second figure remains a heuristic, as that earlier note already says.

### A3. Seductive details

- Harp and Mayer (1998, Journal of Educational Psychology 90(3)), "How seductive details do their damage: a theory of cognitive interest in science learning": the original line of work; I verified the title and year only, not the findings. [7]
- Sundararajan and Adesope (2020, Educational Psychology Review 32(3):707-734), "Keep it coherent": a meta-analysis. [8]
  - Per search summaries (secondary): 58 studies, more than 7,500 students, learners with seductive details scored lower, effect small to moderate.
  - Per the WSU press coverage (secondary): harm was worse when the detail sat next to relevant diagrams or was constant.
  - Per the same summaries: only cognitive outcomes were measured and most sessions were short.
  - Bibliographic details confirmed by Semantic Scholar and OpenAlex; the abstract itself was empty in both, and the Springer page was blocked, so no pooled g is quoted.
- Mayer, Fiorella and Stull (2020, ETR&D 68), "Five ways to increase the effectiveness of instructional video": the abstract was read for `instructional-video-evidence.md` (2026-11-27) and lists seductive details among the video cautions; I could not re-fetch it. [9]
- Reading for showhow: the finding is about interesting material that does not serve the learning goal.
  A surprising fact that the rule depends on is a reason, not a seductive detail; this is my inference, not a result any of these papers tests.
  A fact that is only fun (an unrelated record, a joke) belongs in the companion article.

### A4. Pre-questions and predictions

- Carpenter and Toftness (2017, J Applied Research in Memory and Cognition 6:104-109), per a search summary (secondary): 85 students watched a short video on Easter Island, half answered two pre-questions before each of three segments, and the pre-question group scored higher on a 12-question final test. [10]
- Toftness, Carpenter, Lauber and Mickes (2018, same journal 7:370-378), per a search summary (secondary): effects were limited with authentic lecture videos. [10]
- Carpenter and colleagues (2017, Cognitive Research: Principles and Implications), abstract via OpenAlex: in an undergraduate chemical engineering course, pre-questions gave no benefit beyond weekly retrieval practice. [11]
- Reading: pre-questions and predictions help in simple lab video, and the benefit shrinks in realistic settings.
  For a 90-second narrated explainer the cheap version is the hook as a question the viewer can guess, with a 1-second beat before the answer; do not build a quiz.
- van der Meij's advance-organiser result (2019, 61 pupils) and the weak-to-medium review and practice evidence are in `instructional-video-evidence.md` section 1.

### A5. Surprise, suspense and curiosity from structure

- Brewer and Lichtenstein (1982, Journal of Pragmatics 6:473-486), per a search summary (secondary): suspense comes from postponing the outcome, curiosity from presenting the outcome before the events that lead to it, and surprise from an unexpected event; later tests partly support this but find the structures overlap. [12]
- Reading: "they may eat each other" first, then why, is a curiosity structure; "water must be cool" first, then a surprise at 1:10, wastes the surprise.
- Their work is about stories, not explainers.

## B. Structure, reasons, concreteness

### B1. Narrative versus expository

- Mar, Li, Nguyen and Ta (2021, Psychonomic Bulletin & Review 28(3):732-749): across more than 75 samples and more than 33,000 participants, stories were understood and recalled better than essays; the effect held under sensitivity checks and was not moderated by the study characteristics tested. [13]
  The studies are texts; no video, no 90-second format; abstract read via Europe PMC.
- Dahlstrom (2014, PNAS 111 suppl 4:13614-13620): narratives improve comprehension, interest and engagement for non-expert audiences, and carry ethical risks since they persuade; a review essay, not a trial. [14]
- Muller, Bewes, Sharma and Reimann (2008, J Computer Assisted Learning 24(2):144-155), per a search summary (secondary): 364 first-year physics students watched one of four videos on Newton's laws; the two that stated and refuted misconceptions produced more learning than the two that only explained, with the largest absolute gains for students with the least prior physics. [15]
  I could not read the paper, so no effect size is quoted.
- Reading: "the wrong way, then why it fails, then the right way" is supported (B2 from Muller), and a story spine is supported for text; nothing here proves a story spine beats a tight expository script at 90 seconds.

### B2. Reasons with rules

- Deci, Eghrari, Patrick and Leone (1994, Journal of Personality 62(1):119-142), per a search summary of the abstract (secondary): an experiment supported that a meaningful rationale, acknowledging the person's feelings and conveying choice promote internalising a rule instead of merely complying. [16]
  Laboratory task; the sample size was not in the summary.
- Grant and Hofmann (2011, Psychological Science 22(12):1494-1499): two hospital field experiments; hand hygiene rose when signs emphasised patient safety and did not when they emphasised personal safety. [17]
  Per press summaries (secondary): 66 dispensers, a 33% rise in soap and gel use per dispenser and a 10% rise in washing likelihood, over two weeks.
  So the content of the reason (who is harmed) matters, not only the presence of a reason.
- Bada, Sasse and Nurse (arXiv 1901.02672, from a 2015 conference paper): awareness campaigns often fail because information alone does not change behaviour; people must understand, be able to apply the advice, and be motivated; risk perception is central. [18]
  Literature review, not an experiment.
- Langer, Blank and Chanowitz (1978), the "because" copy-machine study: popular accounts report compliance of 60% for a plain request, 93% for "because I have to make copies" and 94% for "because I'm in a rush". [19]
  Secondary only; the original paper places it at CUNY, and Folkes (1985) is reported not to have replicated it in some conditions; the request was a small favour, so it says little about safety rules.
  Weakest of the four; do not build a rule on it alone.
- Reading: explain why, and make the why about a concrete person or animal affected; do not rely on the bare word "because".

### B3. Concreteness and worked examples

- I did not reach a primary source on the concreteness effect or on worked examples this session.
- The existing showhow law "show the real thing" and the prior note's Mayer material cover pictures; for words, treat "one named thing or number per point" as convention until a source is read.
- Mark: unverified.

### B4. Spacing, segmenting, recaps, calls to action

- Segmenting and signaling meta-analyses (Rey et al. 2019; Schneider et al. 2018) are in `instructional-video-evidence.md` as secondary: they support breaking content into learner-sized chunks and cueing the key words.
- Review and recap: helped procedural knowledge in van der Meij and van der Meij (2016, 55 pupils) and not in others (2018, 65 pupils; Brar and van der Meij 2017); the review video was watched by 60.5% against 94.1% for the originals (van der Meij and Dunkel 2020). [20]
  So a recap helps sometimes, costs attention, and should be short.
- Calls to action: the only evidence read is for promo (`commercial-video.md`); none found for explainers.
- Spacing of points: no experiment on how many points fit in 90 seconds was found; the 3-4 point figure in R5 is a budget from words per second, not a finding.

## C. Practitioner craft

- Plain-language guidance (digital.gov, the US federal plain language guide): address the reader as "you", prefer active voice and shorter words, turn nouns built from verbs back into verbs, use present tense. [21]
  Convention backed by usability testing the agency cites; the page gives no sentence-length number.
- Writing for the ear (radio script guides, search results only, secondary): write as if speaking to one listener, use contractions, break sentences for emphasis, read the script aloud.
  I did not reach the BBC Academy or NPR house guidance; the "one idea per sentence" rule is not confirmed from them. [22]
- And-But-Therefore (Randy Olson, "Houston, We Have a Narrative", per interview and AAAS summaries, secondary): a narrative template adapted from South Park's writers, where "and" becomes "but" or "therefore" at each turn; Olson treats it as an approximation, and critics doubt the "but" ratio as a measure. [23]
  Convention; no controlled test found.
- Derek Muller (Veritasium) has published that expository "clear, concise" science videos teach poorly unless they address misconceptions first, from his doctoral work; the experimental basis is Muller et al. 2008 above. [15]
  The video itself was not watched; only search summaries were read.
- Evidence-backed versus convention:
  - Backed to some degree: misconception-first (one 364-student study), narrative over exposition (text meta-analysis), seductive-details caution (meta-analysis), who-is-harmed reasons (one two-week field study).
  - Convention: And-But-Therefore, one idea per sentence, 3-4 points, hook length, recap form.

## Gate sketch for `plan_gates.py` (not implemented)

- `E-hook`: first sentence at most 12 words, question mark or digit or topic noun, no banned opener, `On screen:` at most 8 words (R1).
- `E-reason`: no 3 imperatives in a row; a reason marker within the point scene or the next one (R2).
- `E-callback`: hook noun appears in a later scene and the recap (R3, R6).
- `E-points`: at most 4 point sections (R5).
- `E-words`: P-words runs for explainer (R7).
- Expect false positives on E-reason and E-callback; start them as warnings.

## Not checked

- Full texts of Loewenstein 1994, Sundararajan and Adesope 2020, Harp and Mayer 1998, Mayer, Fiorella and Stull 2020, Deci et al. 1994, Langer et al. 1978, Muller et al. 2008, Carpenter and Toftness 2017 and Brewer and Lichtenstein 1982; Springer, PubMed and publisher pages blocked or returned abstracts only, so pooled effect sizes are missing or secondary.
- Concreteness effect, worked-example effect, and any experiment on hook wording, number of points or recaps in 60-120 second video: not found, not searched beyond one query each.
- BBC, NPR and Vox house style guides, Kurzgesagt and 3Blue1Brown published methods, Ira Glass on storytelling: not read.
- Whether a hook line raises completion for narrated explainers: no platform data read beyond `instructional-video-evidence.md`.
- Axolotl facts (cannibalism, size matching, temperature, feeding): none sourced; they are `[NEED]` in the example.
- One fetched search-result page contained text asking the reader to request an API key; it was treated as data and ignored.

## Sources

1. Loewenstein, "The psychology of curiosity: a review and reinterpretation", Psychological Bulletin 116(1), 1994. https://doi.org/10.1037/0033-2909.116.1.75 (abstract paraphrase via OpenAlex https://api.openalex.org/works/doi:10.1037/0033-2909.116.1.75 and a search summary; full text not read).
2. Kang et al., "The wick in the candle of learning: epistemic curiosity activates reward circuitry and enhances memory", Psychological Science 20(8), 2009. Abstract via Europe PMC REST search, https://www.ebi.ac.uk/europepmc/webservices/rest/search (read 2026-12-08).
3. Gruber, Gelman and Ranganath, "States of curiosity modulate hippocampus-dependent learning via the dopaminergic circuit", 2014. Abstract via Europe PMC REST search (read 2026-12-08).
4. Brod and Breitwieser, "Lighting the wick in the candle of learning: generating a prediction stimulates curiosity", npj Science of Learning 4, 2019. Abstract via Europe PMC REST search (read 2026-12-08).
5. Wade and Kidd, "The role of prior knowledge and curiosity in learning", Psychonomic Bulletin & Review 26(4), 2019. https://doi.org/10.3758/s13423-019-01598-6 (abstract via Europe PMC REST search).
6. Ten, Oudeyer, Sakaki and Murayama, "The Curious U", Open Mind, 2025. Abstract via Europe PMC REST search (read 2026-12-08).
7. Harp and Mayer, "How seductive details do their damage", Journal of Educational Psychology 90(3), 1998. https://doi.org/10.1037/0022-0663.90.3.414 (title and year only, Semantic Scholar).
8. Sundararajan and Adesope, "Keep it coherent: a meta-analysis of the seductive details effect", Educational Psychology Review 32(3), 2020. https://doi.org/10.1007/s10648-020-09522-4 (bibliography via Semantic Scholar and OpenAlex; numbers from search summaries of https://news.wsu.edu/2020/03/19/seductive-details-inhibit-learning/, which returned 403 on direct fetch) (secondary).
9. Mayer, Fiorella and Stull, "Five ways to increase the effectiveness of instructional video", ETR&D 68, 2020. https://doi.org/10.1007/s11423-020-09749-6 (abstract read 2026-11-27 per `docs/research/instructional-video-evidence.md`; not re-fetched today).
10. Carpenter and Toftness, JARMAC 6:104-109, 2017; Toftness et al., JARMAC 7:370-378, 2018. Search summaries only (secondary), including https://www.bps.org.uk/research-digest/heres-simple-way-boost-your-learning-videos-prequestion and https://pure.royalholloway.ac.uk/en/publications/the-limited-effects-of-prequestions-on-learning-from-authentic-le/ (PDF returned 403).
11. "Prequestions do not enhance the benefits of retrieval in a STEM classroom", Cognitive Research: Principles and Implications, 2017. https://doi.org/10.1186/s41235-017-0078-z (abstract summary via OpenAlex search).
12. Brewer and Lichtenstein, "Stories are to entertain: a structural-affect theory of stories", Journal of Pragmatics 6, 1982. Search summary only (secondary).
13. Mar, Li, Nguyen and Ta, "Memory and comprehension of narrative versus expository texts: a meta-analysis", Psychonomic Bulletin & Review 28(3), 2021. https://doi.org/10.3758/s13423-020-01853-1 (abstract via Europe PMC REST, PMID 33410100).
14. Dahlstrom, "Using narratives and storytelling to communicate science with nonexpert audiences", PNAS 111 suppl 4, 2014. Abstract via Europe PMC REST search (read 2026-12-08).
15. Muller, Bewes, Sharma and Reimann, "Saying the wrong thing: improving learning with multimedia by including misconceptions", JCAL 24(2), 2008. https://doi.org/10.1111/j.1365-2729.2007.00248.x (search summary only) (secondary); Veritasium coverage via https://www.openculture.com/2012/06/expert_gently_asks_whether_khan_academy_videos_promote_meaningful_learning.html (secondary).
16. Deci, Eghrari, Patrick and Leone, "Facilitating internalization: the self-determination theory perspective", Journal of Personality 62(1), 1994. https://doi.org/10.1111/j.1467-6494.1994.tb00797.x (abstract via search summary) (secondary).
17. Grant and Hofmann, "It's not all about me: motivating hand hygiene among health care professionals by focusing on patients", Psychological Science 22(12), 2011. Abstract via Europe PMC REST; 66 dispensers, 33% and 10% from https://www.psychologicalscience.org/news/releases/patients-health-motivates-workers-to-wash-their-hands.html via search summary (secondary).
18. Bada, Sasse and Nurse, "Cyber security awareness campaigns: why do they fail to change behaviour?" https://arxiv.org/abs/1901.02672 (abstract summary, read 2026-12-08).
19. Langer, Blank and Chanowitz, "The mindlessness of ostensibly thoughtful action", Journal of Personality and Social Psychology 36, 1978. Figures and the Folkes 1985 note from search summaries, e.g. https://jamesclear.com/copy-machine-study (secondary).
20. van der Meij and van der Meij 2016 and 2018, Brar and van der Meij 2017, van der Meij and Dunkel 2020: as in `docs/research/instructional-video-evidence.md` sources 2-6 (some secondary there).
21. Digital.gov, "Writing for understanding" (plain language). https://digital.gov/guides/plain-language/writing (read 2026-12-08).
22. Radio script writing guides via search results, e.g. https://www.cbc.ca/radio/docproject/blog/the-craft-of-writing-for-radio-16-tips-from-a-veteran-script-writer-1.3562474 (snippet only, not fetched) (secondary).
23. Olson, "Houston, We Have a Narrative", via https://www.scientificamerican.com/blog/observations/how-the-word-but-could-save-the-world/ and https://www.aaas.org/events/aristotle-south-park-abt-framework-new-tool-science-communication (search summaries only) (secondary).
