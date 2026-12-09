# Does the video teach? Cheap ways to test showhow videos

Scope: how a small team can tell whether a how-to or explainer teaches, and whether a policy or behaviour video changes what people do.
Read date for every source: 2026-12-08.
This builds on `docs/research/instructional-video-evidence.md` (why the teaching laws are what they are) and does not repeat it.
Sources marked (secondary) were read through a search summary or a third-party page, not the primary page.
Sources marked (abstract) were read as the abstract only, through Europe PMC or arXiv.
Pass bars and sample sizes in the protocols are my proposals, not published thresholds.

## Summary

- The laws in `SKILL.md` are evidence-based, but nothing measures showhow's own videos; the cheapest valid measure is a 5-person "watch, then do it" test scored on success, errors and help requests (protocol 1).
- Never use "do you understand?" or a rating as the result: fluent, polished video raises confidence without raising test scores in several lecture-video studies, and active effort feels worse than it works.
- For explainers, ask 3 questions cold, one day or more later, plus one "what would you do" item; the test itself helps memory, so it measures video plus test, and that has to be said (protocol 2).
- For behaviour and policy videos the field evidence is weak to negative: large phishing-training trials found little or no effect, and the one clean-desk field test found no change in desk behaviour; measure the behaviour, not the quiz (protocol 4).
- Agent checks (walkthrough of steps against the real UI, a model as a novice) cost nothing but never prove learning: the walkthrough catches wrong or missing steps, and the model novice is too capable and too coherent to stand in for people.

## Ranked protocols (E)

Ranking is by what the result tells you per hour of effort, for a team of two to five people with no research budget.
Each protocol states what showhow would have to generate.
None of this exists in the skill today; every artefact below is new.

### 1. Watch, then do it (5 people, how-to videos)

- Cost: about 2 to 3 hours for 5 people at 15 to 20 minutes each, plus 30 minutes to set up a clean copy of the product with fictional data (the data the video used).
- Shows: the share who finish unaided, which steps fail, where they stop or replay, which words or labels they mis-read.
- Method: the person watches once, with no pause rule beyond what they would normally do, then does the task alone on the real product; the facilitator stays silent and logs help requests.
- Score each person in words, not numbers: complete, complete with a minor issue, complete with a major issue, failed (A1, A2).
- Also log time on task, errors (a wrong click that needed undoing), help requests (a hint counts as one), and the first step where the person hesitated more than 5 seconds.
- Pass bar to set before testing: for example 4 of 5 complete with no more than one minor issue, and no step failed by two people.
- Treat two or more people failing the same step as a video or product defect; fix it and re-test with 3 to 5 new people (A1).
- Threat to validity: 5 people find problems but do not estimate a rate; 5 of 5 succeeding still leaves an exact 95% interval of 48% to 100% (computed by me, see A4).
- Second threat: testing right after watching measures short-term performance, not what survives a week; and people recruited from the team already know the product.
- Artefact: `work/watch-then-do.md` generated from the plan's steps, holding the recruit screen (never used this product), the clean starting state, one task prompt in the viewer's words (the Outcome line, no step names), the scoring sheet (one row per plan step: reached, correct, hesitated, help, error), the pass bar, and a one-line "what to change" per failed step.

### 2. Delayed retrieval questions (3 per explainer, plus 1 transfer)

- Cost: about 30 minutes to write, 5 minutes per person, 5 to 10 people, asked by message the next day or a week later.
- Shows: whether viewers can recall the sourced facts and apply the rule to a new case, without the video in front of them.
- Method: three cued-recall questions, one per key fact, taken from the plan's sourced claims; one new scenario ("A colleague leaves a printout face up at lunch. What should happen?") that was not shown in the video; a confidence rating for each answer.
- Compare confidence with correctness: a gap between "sure" and "right" is the finding, not a nuisance (A3).
- Threat to validity: answering questions is itself practice, so a delayed test also strengthens memory (A2); report results as "video plus one test", never as the video alone.
- Second threat: wording that leaks the answer, and recognition (multiple choice) scoring higher than recall; prefer short free-text answers.
- Artefact: `work/retention-check.md` with 3 questions, the answer key with the plan line that sources each, one transfer scenario with an acceptable-answer note, and the delay.
- A cheap variant for the video itself: place one embedded question near the end of a long section; this is a design choice with some support (A2), not a measure.

### 3. Walkthrough of the steps against the real product (no participants)

- Cost: 20 to 40 minutes, can be an agent run before the first preview.
- Shows: wrong or missing labels, an unstated prerequisite, a step the viewer cannot perform from what was shown, an error state the video does not mention.
- Method: for each plan step ask the cognitive walkthrough questions in Spencer's two-question form (will the person know what to do here, and will they see that it worked) against the running app or the real screen, with the first-time viewer's knowledge only (C2).
- Pair it with a short checklist from a published video-design review (C1) so layout and pacing get a read too.
- Threat to validity: it finds design faults the analyst can imagine; it cannot show that a person learned anything, and a model doing the walkthrough knows the product (C3).
- Artefact: `work/walkthrough.md` with one row per step (the viewer's goal, the action, what is visible, the expected result, the verdict) and a list of defects written back to the plan.
- This is the best fit with the existing law "every frame accurate", and it runs before any person's time is spent.

### 4. Behaviour probe for policy and behaviour videos (observed, at 1 and 3 weeks)

- Cost: a count or spot check by the owner at three points, about 30 minutes each for a small office; no tooling.
- Shows: whether the target behaviour moved after the video, compared with before and with a group not yet shown it.
- Method: define the behaviour so an observer can score it from a doorway (for a clean desk: no printed confidential papers and no unlocked screen, per desk, at end of day); count a baseline before release, then at one week and three weeks.
- If the team can stagger the release, show the video to half the team first and compare, then show the rest (a waiting-list control).
- Why these time points: the one clean-desk field test used checks at one and three weeks after training (B3).
- Threat to validity: announced checks change behaviour, desks differ, and 15 to 40 desks give wide intervals; a null result at that size does not prove no effect (B3 says the same of its own sample).
- Artefact: `work/behaviour-check.md` with the observable definition, the scoring sheet (counts only, no names), the schedule, and a note that the owner decides whether spot checks are allowed where the team works.
- showhow produces the sheet; it does not run checks on people.

### 5. Read the platform curves against the chapters (free, after release)

- Cost: 10 minutes per video once there are enough views.
- Shows: where viewers stop, skip or replay; useful for finding the step to re-test in protocol 1.
- Method: map each dip, spike or replay hot spot to a chapter in `chapters.txt` and list the three worst as questions for protocol 1 (D).
- Threat to validity: these are viewing counts, not learning; a replay spike can mean interest or confusion (D1).
- Artefact: `work/curve-notes.md` template with the chapter list and a column for the platform's number at each chapter start.

### 6. A model as a simulated novice (a lint, not a test)

- Cost: minutes; one prompt with the transcript, the plan and screenshots at each step.
- Shows: places where an unprimed reader might ask a question the video does not answer.
- Threat to validity: the evidence says models drop out of the novice role and over-estimate learners (C3); never report its verdict as a result, and never let it replace protocol 1.
- Artefact: the walkthrough sheet from protocol 3, run with the model told only what the viewer would know.
- Rank reason: lowest, because it risks a false "this is clear".

## A. Measuring learning from a short video

### A1. Task tests with few people

- Nielsen and Landauer's model says a test with n people finds a share 1 - (1 - L)^n of the problems, with L, the share one person finds, averaging 31% across the projects they studied.
  [1] [2] (secondary for the model's details: I read the Nielsen article and a search summary of the 1993 paper, not the paper)
- Nielsen's reading: about five people find most of the problems, and several small rounds beat one large one, because each round tests the fixes of the last.
  [1]
- With L = 0.31 the formula gives 67% of problems at 3 people, 84% at 5, 95% at 8 (my arithmetic from [1]'s formula).
- Nielsen's own limits: use at least three people so one odd person does not mislead; groups of very different users need 3 to 4 each; the article is from 2000 and he recommends about 20 people for quantitative studies.
  [1]
- The assumption of a fixed L is the weak point: Faulkner drew random sets from 60 test users, and sets of five found between 55% and 99% of the problems, sets of ten at least 80%, sets of twenty at least 95%.
  [3] (abstract)
- A 2012 CACM piece argues that the average discovery rate varies a lot between studies, so no single number of users suffices.
  [2] (secondary)
- Task success rate is the simplest metric: the share of people who complete the task; partial credit can be scored in levels (complete, minor issue, major issue, failure), reported as separate percentages and never averaged as numbers.
  [4]
- Nielsen and Budiu say 4 to 5 people give qualitative insight but not the tight intervals that rates need.
  [4]
- Implication for showhow: use 5 people as a defect finder, set the pass bar before testing, and do not publish "90% success" from 5 people.
- Time on task, errors and help requests are not described in the pages I read; they are standard usability measures I propose as columns, not claims from [4].

### A2. Testing effect and embedded questions

- Roediger and Karpicke (2006): students who took recall tests after reading remembered more at 2 days and 1 week than students who re-read; re-reading won at 5 minutes and also raised confidence.
  [5] (abstract)
- Karpicke and Blunt (2011): retrieval practice beat elaborative study with concept mapping, on both inference and concept-map tests.
  [6] (abstract)
- Szpunar, Khan and Schacter (2013): two experiments in which a recorded lecture was interrupted by memory tests; tested students mind-wandered less, took more notes and learned more, with lower anxiety about the final test.
  [7] (abstract; the sample sizes are not in the abstract and I did not reach the full text)
- The same lab's commentary notes the work used one lecture on one topic, so durability across many videos is open.
  [7] (secondary)
- Implication: a test is also an intervention, so a retention check changes the thing it measures (protocol 2); and a "Now try it" step or one embedded question in a long explainer is a defensible design choice.

### A3. Why self-reported understanding is unreliable

- Fluent video lecture delivery raised students' ratings of the instructor and their confidence, without a matching rise in test scores, in 22-minute and 31-minute video lectures.
  [8] (secondary: Carpenter, Mickes, Rahman and Fernandez 2016; Toftness and others 2018; the portal pages returned 403 or summaries only)
- A 2022 study of an online lecture found the same pattern, and visual quality of the video had no effect on any outcome.
  [8] (secondary)
- Deslauriers and others (2019): in physics classes with random assignment, students in active instruction learned more but felt they learned less than students in polished passive lectures.
  [9] (abstract)
- Roediger and Karpicke saw the same split: re-reading raised confidence while testing raised retention.
  [5] (abstract)
- Bjork, Dunlosky and Kornell review illusions of comprehension and why learners judge their own learning poorly.
  [10] (secondary: I read the citation and excerpts, not the full text)
- Implication: a "was it clear?" survey or a thumbs-up rating measures polish, which showhow works hard to supply; pair every rating with a performance measure.

### A4. How small a sample can say something

- The cases above give three working rules: 5 people to find defects; 3 minimum so one person does not mislead; about 20 for a rate.
- Exact 95% intervals for a success rate with few people (Clopper-Pearson, computed by me): 5 of 5 gives 48% to 100%; 4 of 5 gives 28% to 99%; 8 of 8 gives 63% to 100%; 10 of 10 gives 69% to 100%; 8 of 10 gives 44% to 97%.
- So with 5 people a perfect score still allows a true rate under 50%, which is why a small test is a defect finder and why the report should say "5 people" next to every number.
- The earlier note (`instructional-video-evidence.md`) already covers procedural, declarative and transfer tests in screencast studies (van der Meij and others); those used 55 to 70 people per study, which a small team will not reach.

## B. Behaviour and policy training

### B1. What the best field evidence says

- UC San Diego Health, 8-month randomized trial, 10 simulated phishing campaigns, over 19,500 employees: no significant relationship between having recently done the annual training and failing a simulation; trained and untrained people differed by only a very small absolute amount in failure rates.
  [11] (read the PDF abstract and introduction)
- The university's own summary adds that embedded training lowered the chance of clicking again by about 2 percentage points, about 75% of people spent a minute or less on it, and about a third closed the page without engaging.
  [12]
- Lain, Kostiainen and Capkun (ETH Zurich), 15 months, over 14,000 employees in a company: email warnings worked; embedded training did not make people more resistant and in some cases made them more susceptible; a report button with crowd reporting detected campaigns quickly.
  [13] (abstract)
- Rozema and Davis, 12,511 people at a US financial technology firm: no significant effect of training on click rate (p = 0.450) or report rate (p = 0.417); harder lures raised clicks from 7.0% to 15.0%.
  [14] (abstract; a reproduction, preprint, v3 dated 2025-10-13)
- All three measure one behaviour (clicking a simulated phishing link) in work email, which is a different thing from a desk habit; they say little about video design.

### B2. How long effects last

- Reinheimer and others (SOUPS 2020): 409 employees of a German public administration; phishing-detection accuracy was better right after the programme and at 4 months, but not at 6 months; reminders based on videos and interactive examples worked best.
  [15] (USENIX page, summary of the abstract; measured by sorting emails as phishing or legitimate, a knowledge test, not an observed click)
- Implication: a knowledge gain can fade within about six months, and any retention check should be scheduled, not one-off.

### B3. Behaviour that is habit, not a click

- A field experiment in a German energy trading company compared classroom training with deterrence arguments, with vulnerability arguments, and a baseline, and measured actual behaviour in two ways: a spear-phishing email, and clean-desk checks of offices one week and three weeks after training.
  [16] (manuscript read in full text; authors and venue not stated in the file; a 2025 article in the European Journal of Information Systems with a similar design may be the published version, unverified)
- Result: knowledge and stated intent rose in the enhanced groups; for actual behaviour, only deterrence training showed a significant effect, and only for the phishing email (19.4% clicked, against 28% and 40%, p < .10 on 81 people).
  [16]
- For the clean desk, the checks found no support for an effect of either enhanced training (80 offices for open confidential papers, 46 to 47 for locked laptops).
  [16]
- The authors' reading: clean-desk behaviour is habitual, and one training session does not change habits; they also name the small sample and a single company with above-average education as limits.
  [16]
- This is the closest published match to showhow's scenario explainers; no study of video alone on a clean-desk policy turned up in my searches (not found, not proven absent).

### B4. Training design and why measuring only knowledge misleads

- Burke and others (2006), 95 quasi-experimental studies, 20,991 workers: the more a method required active participation, the better the knowledge gain and the larger the reduction in accidents and illness; least engaging methods included videos; all methods improved behavioural performance.
  [17] (abstract)
- Behaviour modelling training (show the right way, let people practise, give feedback) is the nearest training tradition to the "wrong way, right way" scenario scenes: Taylor, Russ-Eft and Chan (2005), 117 studies and about 4,200 people, report large effects on knowledge and skill and modest effects on job behaviour, higher when the key points are given as rules and when use of the skill is reinforced.
  [18] (secondary: figures come from a summary page, not the paper)
- Bada, Sasse and Nurse argue that awareness campaigns fail because information alone is not enough; people also need motivation and a fitting risk perception.
  [19] (abstract)
- Implication: for a policy video the likely weak link is not understanding but habit and context, so the probe has to observe behaviour (protocol 4), and the video should end with a concrete action, as "Now try it" already does.
- Weak points of the evidence overall: most studies measure a click or a quiz, not harm avoided; sample units are sessions or emails, not people over time; single-company field settings; vendors' own numbers are not in this list because I did not use them.

## C. Methods that need no participants

### C1. Expert review and checklists

- Heuristic evaluation: Nielsen and Molich found individual evaluators located between 20% and 51% of the problems in four experiments, and aggregating three to five did much better.
  [20] (secondary: the DOI record's abstract through a search summary)
- The Nielsen Norman Group's current guide recommends three to five evaluators working independently, then consolidating, with one task or section as scope.
  [21]
- For video, the nearest published checklist I found is Brame (2016): manage cognitive load, maximise engagement, promote active learning, with signalling, segmenting and weeding as concrete steps.
  [22] (secondary: I read summaries and the citation, not the PMC text)
- Implication: showhow's teaching laws already serve as the checklist; what is missing is a second person scoring a finished video against them, independently.

### C2. Cognitive walkthrough

- The practitioner's guide is Wharton, Rieman, Lewis and Polson (1994), a chapter in Nielsen and Mack's *Usability Inspection Methods*; it asks several questions at each step, the first being whether the person will try to achieve the right effect.
  [23] (secondary: I did not obtain the verbatim four questions)
- Spencer (CHI 2000) streamlined it to two questions per step and less paperwork, to survive time pressure and design defensiveness in a software company.
  [24] (secondary)
- It fits a how-to directly: each plan step is already one action in one screen.

### C3. A language model as a simulated novice

- Borchers, Vie and Azevedo compared GPT-4.1 think-alouds with 630 human learner utterances from chemistry tutoring problems; the model's reasoning was overly coherent, verbose and less variable than humans', it overestimated learner success, and richer context made this worse.
  [25] (abstract)
- Song, Guo and Lin (March 2026): prompting a general model to act as a novice often fails because it drifts to expert explanations; they propose unlearning, tested on Python multiple-choice questions.
  [26] (abstract; preprint)
- UXAgent (CHI EA 2025) presents simulated users as a pre-test, not a replacement; five UX researchers found some output too polished to be human, and the paper cites work saying some simulated traces are simpler than real ones.
  [27] (secondary: search summary of the arXiv paper)
- Hämäläinen, Tavast and Kunnari (CHI 2023): GPT-3 produced believable synthetic questionnaire answers (a study of 155 people judged them); the authors recommend it for ideation and piloting, with findings validated on real data.
  [28] (secondary)
- Wang, Morgenstern and Dickerson's preprint finds models prompted with an identity misportray and flatten identity groups.
  [29] (secondary; preprint, journal version not confirmed)
- Conclusion: published work supports a model as a pilot or lint and does not support it as evidence that a person would learn; I found no study testing a model against real viewers of how-to videos.

## D. What platforms expose as a proxy

- YouTube Studio: "Intro" is the share still watching after 30 seconds; top moments are where almost no one dropped off; spikes are rewatched or shared segments, which can mean strong interest or content unclear enough to replay; dips are skips or exits.
  Moments need a video of at least 60 seconds and 100 views; data takes 1 to 2 days; segment counts can exceed total views because one person can rewatch.
  [30]
- Wistia: a heatmap per viewing session colours each second as unplayed, played once, twice, or rewatched, with a total percentage watched; only plays in the Wistia player are logged; ad blockers and privacy browsers can hide data.
  [31]
- Vimeo: the per-video retention graph shows plays at each point and the share of the audience reaching it; the aggregated Engagement tab counts views, not people, and each replay of a segment is a separate view; a view is complete within 2 seconds of the end; engagement data is not in the API; per-video retention covers the past 30 days.
  [32]
- Loom: Viewer Insights show who watched; Engagement Insights (Business plans and above) give completion rate as the average share watched by tracked viewers and call-to-action conversion; iOS views and untracked sessions are excluded.
  [33]
- H5P Interactive Video can emit answered, interacted and completed xAPI statements for questions embedded in the video, but H5P itself stores none: a learning platform or record store must capture them.
  [34] (secondary: Lumi help centre and H5P community pages via search summary; the H5P documentation pages were not read directly)

What each proxy can and cannot say:

| Proxy | Can say | Cannot say |
|---|---|---|
| Retention curve, dips | Where viewers leave | Whether they left because they had learned it, were bored or were lost |
| Replay spike | A part got watched again | Whether replay meant interest or confusion (YouTube says both [30]) |
| Completion | Reached the end | Understood anything; completed counts a person who left it playing |
| Chapter jump | A step was wanted | That it was learned; may be a find-the-step visit |
| Embedded answers (xAPI) | Answered correctly at that moment | Later recall, or doing the task in the product |

- Guo, Kim and Rubin's engagement data (cited in the earlier note) is also watch time, not learning.
- Use proxies to pick which step to test, never to declare success.

## Not checked

- Primary full texts for Nielsen and Landauer 1993, Nielsen and Molich 1990 (the 35% and 75% figures that circulate), and Wharton and others 1994; I used a Nielsen article, bibliographic records and search summaries.
- The Taylor, Russ-Eft and Chan meta-analysis (figures from a summary page) and Kumaraguru's retention and transfer papers (I did not read their numbers).
- Full texts of Carpenter, Toftness and Witherby fluency studies, the Szpunar sample sizes, and Bjork, Dunlosky and Kornell beyond excerpts.
- Whether the Göttingen manuscript is the same study as the 2025 EJIS article, and its authors.
- Delayed judgments of learning (Nelson and Dunlosky) and the illusion of explanatory depth (Rozenblit and Keil): relevant to confidence ratings, not read.
- Platforms: Panopto, Kaltura, Echo360, Microsoft Stream, LinkedIn and TikTok analytics; the xAPI specification; YouTube chapter-level analytics; Wistia's aggregate engagement graph page.
- Anything on how well a multimodal model reads a rendered video (frames, captions) as a novice; no source found.
- Employment and privacy rules for observing staff (works councils, GDPR), which decide whether protocol 4 is allowed in a given workplace.
- Studies of video alone changing a clean-desk or similar physical habit: searched, not found.
- Whether any of the proposed pass bars (4 of 5, and so on) predict real-world success: they are my choices.

## Sources

1. Nielsen, "Why You Only Need to Test with 5 Users", 2000-03-18, https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/ (read 2026-12-08).
2. Nielsen and Landauer, "A Mathematical Model of the Finding of Usability Problems", INTERCHI '93, via search summary, https://dl.acm.org/doi/10.1145/169059.169166 ; critique: "Sample Size in Usability Studies", CACM 2012, https://cacm.acm.org/?p=43164 (read 2026-12-08, secondary).
3. Faulkner, "Beyond the five-user assumption", Behavior Research Methods, Instruments, & Computers 35(3), 2003, abstract via Europe PMC (PMID 14587545), https://pubmed.ncbi.nlm.nih.gov/14587545/ (read 2026-12-08).
4. Nielsen and Budiu, "Success Rate: The Simplest Usability Metric", 2001-02-17, https://www.nngroup.com/articles/success-rate-the-simplest-usability-metric/ (read 2026-12-08).
5. Roediger and Karpicke, Psychological Science 17(3), 2006, abstract via Europe PMC (PMID 16507066), https://pubmed.ncbi.nlm.nih.gov/16507066/ (read 2026-12-08).
6. Karpicke and Blunt, Science 331, 2011, abstract via Europe PMC (PMID 21252317), https://pubmed.ncbi.nlm.nih.gov/21252317/ (read 2026-12-08).
7. Szpunar, Khan and Schacter, PNAS 110(16), 2013, abstract via Europe PMC (PMID 23576743), https://pmc.ncbi.nlm.nih.gov/articles/PMC3631699 ; commentary via search summary (read 2026-12-08).
8. Carpenter and others on instructor fluency: https://pure.royalholloway.ac.uk/files/25808257/Carpenter_et_al_JEP_A_Pure.pdf , https://collaborate.princeton.edu/en/publications/instructor-fluency-leads-to-higher-confidence-in-learning-but-not/ , https://pubmed.ncbi.nlm.nih.gov/31169395/ (search summaries only, read 2026-12-08, secondary).
9. Deslauriers and others, PNAS 116(39), 2019, abstract via Europe PMC (PMID 31484770), https://pubmed.ncbi.nlm.nih.gov/31484770/ (read 2026-12-08).
10. Bjork, Dunlosky and Kornell, Annual Review of Psychology 64, 2013, https://pubmed.ncbi.nlm.nih.gov/23020639/ (read 2026-12-08, excerpts only).
11. Ho and others, "Understanding the Efficacy of Phishing Training in Practice", IEEE S&P 2025, https://sysnet.ucsd.edu/~voelker/pubs/phishtrain-oakland25.pdf (read 2026-12-08).
12. UC San Diego news, https://today.ucsd.edu/story/cybersecurity-training-programs-dont-prevent-employees-from-falling-for-phishing-scams (read 2026-12-08).
13. Lain, Kostiainen and Capkun, "Phishing in Organizations", IEEE S&P 2022, https://arxiv.org/abs/2112.07498 (abstract, read 2026-12-08).
14. Rozema and Davis, "Anti-Phishing Training (Still) Does Not Work", arXiv 2506.19899, https://arxiv.org/abs/2506.19899 (abstract, read 2026-12-08).
15. Reinheimer and others, SOUPS 2020, https://www.usenix.org/conference/soups2020/presentation/reinheimer (read 2026-12-08).
16. "Changing information security behaviour: A field experiment on the effectiveness of security training based on deterrence and vulnerability arguments", manuscript, https://www.uni-goettingen.de/de/document/download/8aaabf0d8759451dbe3baa3c2aa46768.pdf/manuscript.pdf (read 2026-12-08).
17. Burke and others, American Journal of Public Health 96(2), 2006, abstract via Europe PMC (PMID 16380566), https://pubmed.ncbi.nlm.nih.gov/16380566/ (read 2026-12-08).
18. Taylor, Russ-Eft and Chan, Journal of Applied Psychology 90, 2005, via https://qic-wd.org/node/682 (read 2026-12-08, secondary).
19. Bada, Sasse and Nurse, arXiv 1901.02672, https://arxiv.org/abs/1901.02672 (abstract, read 2026-12-08).
20. Nielsen and Molich, "Heuristic evaluation of user interfaces", CHI 1990, https://dx.doi.org/10.1145/97243.97281 (record via search summary, read 2026-12-08, secondary).
21. Moran and Gordon, "How to Conduct a Heuristic Evaluation", NN/g, 2023-06-25, https://www.nngroup.com/articles/how-to-conduct-a-heuristic-evaluation/ (read 2026-12-08).
22. Brame, "Effective Educational Videos", CBE Life Sciences Education 15(4), es6, 2016, https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380 (summaries only, read 2026-12-08, secondary).
23. Wharton, Rieman, Lewis and Polson, 1994, https://course.khoury.northeastern.edu/is4300sp13/ssl/articles/p381-wharton.pdf (listed in search, not read; secondary).
24. Spencer, CHI 2000, pp. 353-359, https://dl.acm.org/doi/10.1145/332040.332456 (search summary, secondary).
25. Borchers, Vie and Azevedo, arXiv 2602.01015, https://arxiv.org/abs/2602.01015 (abstract, read 2026-12-08).
26. Song, Guo and Lin, arXiv 2603.26142, https://arxiv.org/abs/2603.26142 (abstract, read 2026-12-08).
27. UXAgent, CHI EA 2025, https://arxiv.org/abs/2504.09407 (search summary, secondary).
28. Hamalainen, Tavast and Kunnari, CHI 2023, https://dl.acm.org/doi/10.1145/3544548.3580688 (search summary, secondary).
29. Wang, Morgenstern and Dickerson, arXiv 2402.01908, https://arxiv.org/abs/2402.01908 (search summary, secondary).
30. YouTube Help, "Measure key moments for audience retention", https://support.google.com/youtube/answer/9314415?hl=en (read 2026-12-08).
31. Wistia Help, "Heatmaps", https://support.wistia.com/en/articles/8219083-heatmaps (read 2026-12-08).
32. Vimeo Help, "About viewer retention stats", https://help.vimeo.com/hc/en-us/articles/21137121658897-About-viewer-retention-stats (read 2026-12-08).
33. Atlassian Loom support, "How are Engagement Insights calculated?", https://support.atlassian.com/loom/docs/how-are-engagement-insights-calculated/ (read 2026-12-08).
34. Lumi, "xAPI Statements and coverage", https://help.lumi.education/articles/5878493-xapi-statements-and-coverage ; H5P, https://h5p.org/node/2397 (search summaries, secondary).
