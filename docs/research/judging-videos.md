# Judging a rendered explainer video without watching it

Scope: how to judge "does it look basic, is anyone doing anything, is it engaging, is it correct" automatically or semi-automatically, so a change to showhow can be evaluated without the owner watching every video.
Read date for every source: 2026-12-08.
Sources marked (secondary) were read through a search summary or a third-party write-up, not the primary page.
Sources marked (summarised) were fetched through a tool that summarises the page, so numbers come from that summary of the primary page, not from my own reading of the text.
Sources marked (read) were read as text by me (a PDF converted locally, or a page I read in full).

## Summary

- No gate can see "too basic, just line art" today: G-still measures a global mean change, and nothing measures how filled, populated or varied a frame is (`skills/showhow/scripts/video_gates.py`).
- A vision model can judge a frame sheet, but the evidence says it is a noisy rater: it agrees with humans best when it compares two items, worst when it gives absolute scores, and it cannot see motion from a still.
- So the judge must answer narrow yes/no questions with evidence, code must apply the thresholds, and the owner's past verdicts must be kept as a small test set that both the judge and the computed signals have to get right.
- Retention and engagement cannot be predicted reliably from content features (best published video-memorability model: Spearman 0.494 short-term, 0.256 after 24 to 72 hours), so any automatic result is a smoke alarm, not a score.
- Recommendation: build the verdict test set first, then two computed signals as a report, then a plan check as a hard gate, then a checklist judge as a report only, and use the pairwise judge only when a tool change is being compared.

## E. Options for showhow, ranked by effect for effort

Cost per video is for one render; "n/a" means it costs nothing per video.
The judge cost is an estimate from the image formula in the Anthropic vision docs [A1], not a measured bill (see D.5).

| # | Option | Effort | Cost per video | Hard gate or report |
|---|---|---|---|---|
| 1 | Verdict test set: keep each owner verdict as a labelled frame sheet plus the video's numbers | hours | n/a | neither: it is the test the other options must pass |
| 2 | Two computed signals in `video_gates.py`: per-scene motion coverage and per-frame ink and colour coverage | 1 to 2 days | n/a (ffmpeg and PIL, already used) | report first; a hard floor only after step 1 shows a clean gap |
| 3 | Plan check P-actor: every body scene names who does what to which object, and no two neighbours repeat | 0.5 day | n/a | hard gate (runs before the render, so it is cheap to fail) |
| 4 | Checklist judge on the frame sheet: 6 to 8 yes/no criteria, evidence required, "unknown" allowed | 2 to 3 days | about 0.02 to 0.15 USD | report only |
| 5 | Pairwise before/after judge for a tool change, both orders, only consistent verdicts count | 1 day on top of 4 | about 2x to 4x option 4, per change not per video | report only; it decides whether the owner needs to look |
| 6 | Five-viewer panel with a fixed protocol | half a day of other people's time | human time | never a gate; use for a new visual system, not a tweak |

### 1. Verdict test set

- What it catches: a signal or judge that does not flag the video the owner called "too basic, just line art" is useless, and you find out before you rely on it.
- What it misses: nothing by itself; with one known bad video it can only tell you the tool is not blind, not that it is accurate.
- Main risk: n = 1 negative.
  Any threshold tuned on it overfits.
  Add the owner's "this one is fine" video as the positive, and every future verdict as a new row.
- Where it goes: next to `verdicts.md` and `edits.md` from `skills/showhow/references/house-style.md`, which record the owner's feedback as text today.
  No `verdicts.md` or `edits.md` exists in the repo (searched with a recursive file listing on 2026-12-08), so start the file with this one.

### 2. Two computed signals

- Signal A, motion coverage per scene: for each plan scene (start and length are already known from `parse_plan`), the share of the above-caption area that changes over the scene, not the mean change.
  Catches: a scene where nothing moves except a small element, which the G-still mean can hide (my inference from how G-still averages down to 80x45 and takes a mean; untested on a real render).
  Misses: whether the movement means anything.
- Signal B, ink and colour coverage per frame: share of pixels that are not the ground colour, count of distinct hues, and a colourfulness number (Hasler and Susstrunk [B6]).
  Catches: an empty ground with thin outlines, which is the owner's complaint in numbers.
  Misses: a busy frame that is still wrong, and a deliberately sparse design.
- Main risk: Goodhart.
  The agent that must pass the gate also builds the video, so it can add grain, a gradient or a drifting shape to pass.
  G-still already ignores grain (STILL_DEADBAND), so measure area and hue, not noise, and keep the thresholds out of the skill text the agent reads.
- Report first.
  Promote to a hard floor only when options 1 and 2 show a gap between the bad and good videos wider than the spread inside the good ones.

### 3. Plan check P-actor

- What it catches: a plan whose body scenes have no actor, no object, or the same layout repeated; this is the cheapest place to stop "line art with captions".
  It fits the scenario scenes, whose Params already name `who`, `props` and `beat` (`skills/showhow/scripts/plan_gates.py` docstring, P-params).
- What it misses: anything about the render; a plan can name a person and the render can still draw a stick figure that does nothing.
- Main risk: the plan is the agent's own text, so the agent can satisfy it with words.
  Pair it with option 2 so the render has to agree with the plan.
- Open point: I did not check whether the owner's rejected video used scenario scenes; if it did not, this gate would not have fired.

### 4. Checklist judge on the frame sheet

- What it catches: the criteria in section D, including "is a filled figure acting on an object" and "does the picture show what the narration says", which no computed signal sees.
- What it misses: motion (a still has none), timing, audio, and anything small: Claude's docs warn about small and low-quality images and approximate counting [A1].
- Main risk: a judge that is the same model family as the maker may favour the maker's output [A5, A6]; Anthropic's own example code comments that it is generally best to grade with a different model from the one that produced the output [A2].
  Calibrate it with option 1 before trusting any pass.
- Report only: with three or four calibration items you cannot know its error rate.

### 5. Pairwise before/after judge

- What it catches: "is the new tool output better on criterion X than the old one" on the same brief, which is the question a tool change asks.
- What it misses: absolute quality (two bad videos still produce a winner), and it is the format most easily swayed by a distractor: pairwise preferences flipped in about 35% of cases against 9% for absolute scores in one study [A7].
- Main risk: position bias; judge both orders and count only verdicts that agree [A3].
- Report only.

### 6. Five-viewer panel

- What it catches: confusion, boredom and wrong understanding that no model sees.
- What it misses: anything quantitative; five viewers find most usability problems, not an engagement rate [C4].
- Main risk: cost in other people's time, and the viewers see only the new version, so there is nothing to compare against unless you show both.

## A. A vision model as a judge

### A.1 Published evidence on reliability

- Zheng et al. 2023 test strong text LLMs as judges against crowd and expert human votes (summarised) [A3].
  - On MT-bench with ties excluded, GPT-4 pairwise agreed with humans 85% of the time against 81% for human-human; with ties counted, 66% against 63%.
  - Single-answer grading by GPT-4 was 85% (ties excluded) and 60% (ties counted).
  - These are text-only chat judges from 2023, not vision models and not Claude.
- MLLM-as-a-Judge (Chen et al. 2024) is the closest published study to a vision judge (summarised) [A4].
  - Three tasks: scoring, pair comparison, batch ranking.
  - Pair comparison was the strongest: GPT-4V's average agreement with humans was 0.773 without ties and 0.636 with ties.
  - Scoring was weaker: average Pearson 0.490 for GPT-4V and 0.304 for Gemini.
  - The authors say the models show biases, hallucinations and inconsistent judgments, and are not yet reliable evaluators.
  - Run-to-run consistency over six repeats was lower for scoring than for pair comparison (GPT-4V: 0.796 and 0.836 average).
  - Step-by-step chain of thought reduced hallucination but did not improve agreement with humans.
  - Answer length alone raised scores by 0.6 (GPT-4V) and 0.75 (Gemini) points.
  - The paper contradicts itself on GPT-4V's pair agreement (79.3% and 78%), so treat the third digit loosely.
  - Neither Claude nor video was tested.
- SLVMEval (2026) compares automatic video judges with humans on paired good and degraded videos (summarised) [A8].
  - Humans scored 84.7% to 96.8% accuracy; the systems fell short of humans on nine of ten aspects.
  - A caption-first text pipeline beat the direct video pipeline on some aspects (for example +17.1 points on appearance style for Qwen3).
  - The paper's text and its table disagree on one GPT-5 figure, so I quote no model-specific accuracy from it.
  - It measures long videos from a text prompt, not explainers.
- VideoScore (He et al., EMNLP 2024) reports that general multimodal models such as GPT-4o and Gemini agreed poorly with human raters when scoring generated video, which is why the authors trained a dedicated scorer (secondary, via search summary) [A9].

### A.2 Known failure modes

- Position bias: the order of two candidates changes the verdict (Wang et al. 2023: Vicuna-13B beat ChatGPT on 66 of 80 queries when ChatGPT judged, and the ranking could be reversed by reordering) (summarised) [A10].
  A larger study of 15 judges found the bias is not random, differs by judge and task, and grows when the two candidates are close in quality (summarised) [A11].
- Zheng et al. measured consistency across swapped order for the default prompt: GPT-4 65.0%, GPT-3.5 46.2%, Claude-v1 23.8% (summarised) [A3].
  Their fix: declare a winner only when both orders agree, otherwise a tie.
  Few-shot examples raised GPT-4's consistency from 65.0% to 77.5%.
- Self-preference: models rate their own output higher.
  Zheng et al. saw a 10% higher win rate for GPT-4 and 25% for Claude-v1 and said the data was too limited to be sure [A3].
  Panickssery et al. found GPT-4 and Llama 2 recognise their own text better than chance and that the strength of self-recognition tracks the strength of self-preference [A5].
  G-Eval's authors flag a bias toward LLM-generated text [A6].
  I found no study of this for Claude judging Claude-made visuals, and none for images; treat it as a risk, not a measured size.
- Pairwise is not safer on every axis: it flipped in about 35% of cases under a distractor feature, absolute scoring in 9% (Tripathi et al. 2025) (summarised) [A7].
  A generator that optimises against the judge can exploit this.
- Leniency: I did not find a primary study that measures VLM leniency against human raters, so I make no numeric claim.
  One search summary says a 2026 NeurIPS paper corrects "systematic leniency" in absolute scoring with a judge ensemble, and I did not see its human baseline (secondary, unverified) [A12].
- Vision limits from the vendor: Claude may hallucinate or err on low-quality, rotated or very small images (under 200 px), counts are approximate, and localisation is approximate [A1].
- A model reading a frame sheet sees stills.
  Claude's docs say animated GIFs use only the first frame, and the vision page documents images only [A1], so a video must go in as separate stills and motion must come from another source.

### A.3 Rubric design and pairwise versus absolute

- Anthropic's evaluation guide: use detailed, clear rubrics; make outputs empirical (a single word such as correct or incorrect, or a 1 to 5 scale); and let the grader reason first, using a grader model with thinking on, which "increases evaluation performance, particularly for tasks requiring complex judgment" [A2].
  It also says one use case may need several rubrics, and to prefer volume of automatable questions over fewer hand-graded ones [A2].
- Anthropic's engineering post on agent evals: calibrate a model judge against human experts, give it a way out such as "Unknown", grade each dimension with its own judge instead of one judge for all, and note that vague criteria produce inconsistent judgments [A13].
  It lists pairwise comparison as one of the model-grader methods and says nothing on judge bias (summarised).
- Reading across A.1 to A.3, the defensible default is:
  - binary or counted observations per criterion, with code applying the threshold;
  - the judge cites the tile number for every yes;
  - an "unknown" option;
  - pairwise only for a before/after question, in both orders;
  - a different model tier from the maker, and a fresh context with no access to the plan's intent beyond the script.
- Chat-judge numbers (Zheng) and GPT-4V numbers (Chen) do not transfer to a current Claude model; calibrate on your own items (D.3).

## B. Computable signals, and what they miss for flat animation

- Frame difference in showhow today: G-still compares each frame with the one 15 frames earlier after averaging to 80x45, ignores differences under 1 gray level, and reports the mean change in percent; a run over 3 s under 0.016 fails (`skills/showhow/scripts/video_gates.py`, STILL_CHANGE, STILL_LAG, STILL_SIZE).
  It is a global mean, so a moving figure in a large frame can read as near zero (my inference; not tested on a render).
- Optical flow: VBench's Dynamic Degree uses RAFT flow between consecutive frames and takes the average of the largest 5% of flows to decide whether a clip is static (read) [B1][B2].
  RAFT is a learned flow network reported on KITTI and Sintel [B2].
  I did not find a source on how it behaves on flat, untextured vector fills; flow methods are known to be weak on regions with no texture, but that is general knowledge I did not check.
- Static content passes consistency metrics: VBench says a completely static video can score well on its temporal-quality dimensions (read) [B1].
  So "smooth and consistent" is not evidence of anything happening.
- Colour: Hasler and Susstrunk's colourfulness metric was fitted to ratings of natural images in seven categories and reports over 90% correlation with them; it is cheap and meant for real-time video (secondary, via the EPFL record and a search summary) [B6].
  Its validity for flat, palette-limited illustration was not tested in that paper.
  It cannot separate a colourful but empty frame from a rich one.
- Aesthetic and quality models: VBench scores each frame with the LAION aesthetic predictor, a small network on CLIP embeddings trained on image-rating data such as AVA; its README states no limitations (summarised) [B1][B3].
  DOVER predicts quality of user-generated video from aesthetic and technical views and was built on a UGC survey (DIVIDE-3k) [B4].
  Both were built for photographs and camera footage; I found no validation on flat vector explainers, so treat any score as unvalidated.
- Fréchet Video Distance compares the distribution of generated clips against real ones and was validated in a human study on generative models [B5].
  It needs a reference set and a pool of clips, so it cannot judge one explainer.
- Shot length and motion: Cutting and colleagues measured shot length, motion and luminance over 160 films from 1935 to 2010 and found shorter shots and more motion over time (secondary, via search summary) [B7].
  That describes film norms, not quality, and showhow already knows its scene boundaries from the plan, so a cut detector adds nothing.
  For reference, PySceneDetect's ContentDetector flags a cut when the HSV frame-to-frame change passes a threshold (default 27.0, minimum scene 15 frames) [B8].
- Figure presence: a face or person detector is the obvious signal for "is anyone in the frame".
  I did not check how any detector handles flat cartoon figures, so I make no claim; asking a vision judge "is a character visible in tile N" is the safer route and it is a yes/no question the judge can answer.
- Evidence that the owner's complaint maps to signals: Guo et al. recommend introducing motion and continuous visual flow into tutorials and found Khan-style tablet drawings more engaging than slides or code screencasts, measured by watch time (read) [C1].
  Kim et al. manually examined 80 videos and found 61% of interaction peaks coincided with visual transitions (secondary, via search summary) [C2].
  Both are about lecture and tutorial videos on edX, not explainers, and both are correlational.

## C. Engagement and effectiveness without a large audience

- What the large-sample work measures: Guo, Kim and Rubin used 6.9 million edX watching sessions across four courses, with watch time and attempts at the post-video problem as the proxies (read in part, secondary for the session count) [C1].
  They state that true engagement cannot be measured without direct observation and questioning, and that watch time cannot show whether a viewer is paying attention (read) [C1].
  Median engagement time was at most 6 minutes whatever the video length (read) [C1].
  This does not transfer to a single new video; it needs an audience you do not have.
- Attention and emotion in advertising: Teixeira, Wedel and Pieters used eye tracking and automatic facial coding on 58 adults watching 28 online ads, and found surprise concentrates attention while joy sustains retention (secondary, via a search summary and a business-school write-up) [C3].
  This needs equipment and a panel and is not practical per video.
- Pre-testing norms: the PACT principles (1982) ask for several measures rather than one, a stated link between the test and the ad's objective, agreement on how results will be used before testing, and comparable finished versions (secondary: slide decks and a search summary; the primary is the 1982 Journal of Advertising paper, not read) [C5].
- Small panels: Nielsen's model says 5 users find about 85% of usability problems when one user finds about 31%, for comparable users, and he recommends several small tests over one large (read) [C4].
  Faulkner (2003) simulated samples from a 60-person test and concluded testers may want more than five (secondary, abstract only) [C4b].
  The claim is about finding problems.
  It says nothing about estimating engagement, so a five-person panel gives you reasons, not a rate.
- A cheap measure for learning, from the learning side: a single 9-point mental-effort rating (Paas 1992) is the common single-item cognitive load measure in multimedia learning, with mixed validity evidence (secondary, search summary) [C6].
  The repo already holds the instructional-video evidence on post-tests and review; see `docs/research/instructional-video-evidence.md`, section 1 (van der Meij studies).
- Predicting retention from content features is weak.
  Cohendet et al.'s VideoMem set has 10,000 videos with memorability measured minutes after viewing and again 24 to 72 hours later; the best model reached Spearman 0.494 (short term) and 0.256 (long term) (secondary, via search summary of the arXiv abstract) [C7].
  Nothing I found predicts retention of an instructional explainer from its frames.
- A five-viewer protocol for a big change (my design, assembled from the sources above, not a published protocol):
  1. Each viewer watches once with no pausing, on the target device.
  2. Free recall first: write what the video taught, without help.
  3. One question per planned takeaway, scored right or wrong.
  4. A single 1 to 9 mental-effort rating [C6].
  5. Mark on a timeline the moments they drifted or were confused.
  6. Show the same people the previous version only if you want a comparison, and say which they saw first.
  Treat the output as a list of problems to fix, not as a score.

## D. A practical rubric and how to calibrate it

### D.1 The rubric

The judge gets the frame sheet (tile number and scene name on every tile), the plan's script per scene, and one question per criterion.
It answers yes, no or unknown, quotes the tile numbers it used, and reports counts.
Code applies the thresholds, not the judge.
Frames: three per body scene (start, middle, end) so change inside a scene is visible; `frame_sheet.py` already tiles frames at given times with labels.

| # | Criterion | Observable question to the judge | Code threshold (proposed, not tested) |
|---|---|---|---|
| R1 | A person acts | In how many body scenes is a person or character visible and doing an action with a named object? List the scene numbers. | at least half of body scenes |
| R2 | Something changes | For each scene, do the start and end tiles differ in the position, size, state or presence of at least one object? | every body scene yes |
| R3 | Not only outlines | In how many tiles is at least one shape filled with solid colour, rather than drawn as an outline only? | at least half of the tiles |
| R4 | Visual variety | Are there two neighbouring scenes whose middle tiles share the same layout and subject position? | no neighbouring pair |
| R5 | Picture matches words | For each scene, is the object or action in the narration sentence visible in that scene's tiles? | every body scene yes; no counts for unknown |
| R6 | Text is clean | Is any on-screen text clipped, overlapped by the caption band, or different from the numbers in the narration? | zero tiles |
| R7 | The opening shows the subject | Does the first tile show the subject or an actor, not a title or empty ground? | yes |

- Each criterion maps to something an observer can point at on a tile, so the judge is asked to count and cite, not to rate quality.
- R3 and R4 are the ones that would have flagged "just line art"; R1 and R2 answer "is anyone doing anything"; R5 is the correctness check; R6 and R7 cover legibility and hook.
- "Is it engaging" has no criterion on purpose: nothing above predicts engagement (section C), so do not let a judge claim it.
- Run one judge call per criterion with its own question, as Anthropic's post advises [A13]; if cost matters, group R3, R4 and R7, which need only the sheet, and keep R5 separate because it needs the script.
- Put the images before the text and label them Image 1, Image 2 and so on, as the vision docs recommend [A1].
- Ask for the evidence first, then the verdict, with thinking on [A2].

### D.2 Using computed signals as a cross-check

- R3 has a computed twin (ink and colour coverage, option 2) and R2 has one (motion coverage per scene).
- Where judge and signal disagree, flag the scene for the owner; that is a cheaper trigger than watching everything.
- Disagreement also tells you which of the two is miscalibrated while there is no large set.

### D.3 Calibrating against the owner's verdicts with very few examples

- Start with two rows: the rejected topic video (expected: R3 fails, R1 or R2 fails) and one video the owner accepted (expected: pass).
  The vendor's own advice is to calibrate model judges against human experts [A13]; with two rows this is a sanity check, not a measurement.
- Run each criterion three times per row and record the answers.
  Chen et al. found run-to-run consistency varied a lot for scoring (GPT-4V 0.796, Gemini 0.531) [A4], so a criterion that flips between runs is not usable.
- For each row, write the owner's reading of the same tiles next to the judge's answer and quoted tile numbers.
  Read the judge's evidence, not only its yes or no: a right answer for the wrong tile is a failure.
- Add every new owner verdict as a row, with the video's computed signals.
  After roughly 10 or more rows per criterion, compute agreement per criterion; I did not find a reliable minimum, and one search summary recommends reporting a chance-corrected statistic (Cohen's kappa) with the confusion matrix and base rates for binary criteria (secondary, unverified) [A14].
- A criterion that cannot separate the rejected video from an accepted one gets dropped or rewritten before it is allowed to report.
- Keep the thresholds and the rubric out of the files the maker reads, so the maker cannot write to the test.

### D.4 Pairwise before/after for a tool change

1. Fix a brief set (the plan files of two or three past videos) so only the tool differs.
2. Render with the old and new tool and build one frame sheet per render at the same times.
3. For each criterion ask "in which sheet is more X: Image 1, Image 2, or equal", where X is the criterion's observable (for example "more scenes with a person acting on an object").
4. Run it twice with the order swapped; count a win only if both orders agree, as Zheng et al. do [A3].
5. Report the per-criterion table.
   A change that loses a criterion in both orders goes to the owner or back to the maker; a tie or unknown does not block.
6. Keep asking narrow questions rather than "which is better": pairwise is the format that was most easily swayed by distractor features in one study [A7].
7. Still run the absolute checklist on the new render; two bad videos produce a winner.

### D.5 Cost estimate for the judge pass

- Claude's docs: an image costs ceil(width/28) x ceil(height/28) visual tokens; the high-resolution tier (Claude 4.7 and later) allows a 2,576 px long edge and 4,784 tokens; the standard tier 1,568 px and 1,568 tokens; the 1920x1080 example costs 1,560 tokens on standard and 2,691 on high-resolution [A1].
- The doc's example price for the high-resolution tier is 4 USD per million input tokens for Claude Opus 5.5, giving about 5.18 USD per thousand 1000x1000 images [A1].
- `frame_sheet.py` makes 640 px tiles in 3 columns (1920 px wide) with a 28 px label; 12 tiles in 4 rows is about 1920x1552, or 69 x 56 = 3,864 tokens, my arithmetic from the formula.
  At the docs' example price that is roughly 0.015 USD per sheet in image input, before the script text, the rubric and the output.
- Seven isolated criterion calls on one sheet are then about 27,000 image tokens, roughly 0.11 USD at that rate plus text and output; one grouped call is about a seventh of that.
- These are estimates from the formula and the page's example price, not a measured bill; check the current pricing page and your model's tier before relying on them.

## Not checked

- Whether any published study tests a Claude model as a visual judge, or any vision judge on flat vector explainers; I found none.
- Leniency of vision judges against human raters; no primary source found.
- Self-preference when a Claude judge grades Claude-made images; only GPT-4, Llama 2 and Claude-v1 text results were found.
- Whether face and figure detectors or optical flow behave on flat, textureless animation; no source read.
- The primary text of Hasler and Susstrunk 2003, Nielsen and Landauer, Faulkner 2003, Teixeira et al. 2012, Kim et al. 2014, Cutting et al. 2011, Paas 1992 and the PACT paper; read only through abstracts, search summaries or publisher records.
- The arXiv papers I fetched through a summarising tool (Zheng, Chen, Wang, Shi, Tripathi, Panickssery, G-Eval, VBench abstract, SLVMEval): the quoted numbers come from the summary of the paper's page or HTML, not from my own reading of the tables.
- Arxiv identifiers for 2026 papers (SLVMEval, the agreement-metrics paper, the NeurIPS 2026 judge-bias paper) come from search results; the NeurIPS and agreement-metrics ones I did not open.
- Anthropic guidance on video input or on judging video; none found, the vision page covers images only.
- Whether the owner's rejected video used scenario scenes, and whether a verdict file already exists elsewhere (only this repo was searched).
- Earshot and audio quality; out of scope here.
- Any run of the signals or the judge on a real render; every threshold above is a proposal, none is measured.

## Sources

Anthropic documentation, read 2026-12-08:

- [A1] Vision, https://platform.claude.com/docs/en/build-with-claude/vision (image limits, token formula, resolution tiers, label and ordering advice, limitations, GIF first frame only).
- [A2] Define success criteria and build evaluations, https://platform.claude.com/docs/en/test-and-evaluate/develop-tests (tips for LLM-based grading; the "different model" comment is in the code examples; read in part, the page is long).
- [A13] Demystifying evals for AI agents, https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents (summarised).

Judge studies, read 2026-12-08:

- [A3] Zheng et al., Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena, https://arxiv.org/abs/2306.05685 (numbers via https://arxiv.org/html/2306.05685v4, summarised).
- [A4] Chen et al., MLLM-as-a-Judge, https://arxiv.org/abs/2402.04788 (numbers via https://arxiv.org/html/2402.04788, summarised, first 100,000 characters).
- [A5] Panickssery, Bowman, Feng, LLM Evaluators Recognize and Favor Their Own Generations, https://arxiv.org/abs/2404.13076 (abstract, summarised).
- [A6] Liu et al., G-Eval, https://arxiv.org/abs/2303.16634 (abstract, summarised).
- [A7] Tripathi et al., Pairwise or Pointwise?, https://arxiv.org/abs/2504.14716 (abstract, summarised).
- [A8] SLVMEval, https://arxiv.org/html/2603.29186v1 (summarised, first 100,000 of about 125,000 characters).
- [A9] VideoScore, https://arxiv.org/abs/2406.15252 (secondary, via search summary).
- [A10] Wang et al., Large Language Models are not Fair Evaluators, https://arxiv.org/abs/2305.17926 (abstract, summarised).
- [A11] Shi et al., Judging the Judges, https://arxiv.org/abs/2406.07791 (abstract, summarised).
- [A12] Judge-bias paper, https://neurips.cc/virtual/2026/178218 (secondary, unverified, not opened).
- [A14] Agreement metrics paper, https://arxiv.org/html/2606.00093v1 (secondary, unverified, not opened).

Signals:

- [B1] Huang et al., VBench, https://arxiv.org/abs/2311.17982 (abstract) and https://arxiv.org/html/2311.17982 (Appendix G.1 and section 3.1.1 quoted in the summary, first 100,000 of about 148,000 characters).
- [B2] Teed and Deng, RAFT, https://arxiv.org/abs/2003.12039 (abstract).
- [B3] LAION aesthetic predictor README, https://github.com/christophschuhmann/improved-aesthetic-predictor (summarised).
- [B4] Wu et al., DOVER, https://arxiv.org/abs/2211.04894 (abstract, summarised).
- [B5] Unterthiner et al., FVD, https://arxiv.org/abs/1812.01717 (abstract, summarised).
- [B6] Hasler and Susstrunk, Measuring Colourfulness in Natural Images, SPIE 5007, 2003, https://infoscience.epfl.ch/record/33994 (secondary, via search summary of the record).
- [B7] Cutting, Brunick, DeLong, Quicker, Faster, Darker, i-Perception 2011, https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 (secondary, via search summary).
- [B8] PySceneDetect detectors, https://www.scenedetect.com/docs/latest/api/detectors.html (summarised).

Engagement and pre-testing:

- [C1] Guo, Kim, Rubin, How Video Production Affects Student Engagement, L@S 2014, https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf (PDF text read locally; the 6.9 million session count comes from a search summary).
- [C2] Kim et al., Understanding In-Video Dropouts and Interaction Peaks, L@S 2014, https://iis.seas.harvard.edu/papers/kim14video.pdf (secondary, via search summary; the PDF was not opened).
- [C3] Teixeira, Wedel, Pieters, Emotion-Induced Engagement in Internet Video Advertisements, Journal of Marketing Research 49(2), 2012, https://hbswk.hbs.edu/item/6807.html (secondary, via search summary).
- [C4] Nielsen, Why You Only Need to Test with 5 Users, https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/ (summarised).
- [C4b] Faulkner 2003, https://pubmed.ncbi.nlm.nih.gov/14587545/ (secondary, abstract and search summary).
- [C5] PACT principles 1982 (secondary, slide decks and a search summary; primary not read).
- [C6] Paas 1992 and Leppink et al. 2013 (secondary, via search summary).
- [C7] Cohendet et al., VideoMem, https://arxiv.org/abs/1812.01973 (secondary, via search summary of the abstract).

Repo files read 2026-12-08: `skills/showhow/scripts/plan_gates.py` (docstring), `skills/showhow/scripts/video_gates.py`, `skills/showhow/scripts/frame_sheet.py`, `skills/showhow/scripts/check_fixture.py` (docstring), `skills/showhow/references/step-4-deliver.md`, `skills/showhow/references/house-style.md` (verdict lines only), `README.md` (earshot lines), `docs/research/instructional-video-evidence.md` and `docs/research/brag-study.md` (opening sections, for format).
