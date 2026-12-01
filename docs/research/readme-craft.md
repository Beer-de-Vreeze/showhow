# README craft research for showhow

Scope: how to write a good README for an open-source agent skill, and how showhow's current README measures up.
Not repeated here: video craft (see `instructional-video-evidence.md`, `promo-craft.md`).
Date checked for every source: 2026-12-01.

## Read this first: evidence quality

Every page below was fetched through a tool that returns a model-written summary of the page, not the raw page.
Figures such as "10MB" and "500 KiB" are therefore the summarizer's reading of the page, one hop from the source.
Re-check any number before it becomes a hard rule in a script or a check.
The README comparisons (section 5) are from the same kind of summary, not from reading each README in full.
Where only a secondary source says something, it is marked "secondary".
Citations like [S3] point to the Sources table at the end.

## 1. What an agent-skill README must cover that a library README does not

A library README answers: what is it, how do I install it, how do I call it. [S1][S2]
A skill README has four extra jobs, because the "user" is a person who hands control to an agent.

### 1.1 Install per agent

- A skill is a folder with a `SKILL.md`, and the agent loads it when it is installed in a place that agent scans. [S6][S7][S8]
- Claude Code scans `~/.claude/skills/`, `.claude/skills/` in a project, and `<plugin>/skills/` for plugins. [S7]
- Codex scans `$CWD/.agents/skills`, the repo root's `.agents/skills`, `$HOME/.agents/skills` and `/etc/codex/skills`. [S8]
- The paths differ per agent, so a README that says only "copy the folder" is wrong for someone.
- Give one install block per path the project supports: the `npx skills add owner/repo` command (the skills CLI) and the Claude Code marketplace commands. [S5][S9]
- Claude Code's marketplace flow is `claude plugin marketplace add <owner>/<repo>` in a shell, then `claude plugin install <plugin>@<marketplace>`; inside a session it is `/plugin marketplace add` and `/plugin install`. [S9]
- Large skill repos give every supported agent its own subsection. [S11]
- obra/superpowers lists 16 agents, each with its own install block, and its install steps vary in detail and format, which the summary counts as a weakness. [S11]
- anthropics/skills covers only Anthropic surfaces and says nothing about other agents. [S10]
- Lesson: list only the agents you have tested, and use the same block shape for each.

### 1.2 Invocation

- Claude Code invokes a skill by `/skill-name` or by description match. [S7]
- A plugin skill is namespaced: `/plugin-name:skill-name`, and the page's own example is `my-plugin/skills/review/SKILL.md` becoming `/my-plugin:review`. [S7][S9]
- Codex invokes explicitly with `$skill` or `/skills`, and implicitly by description match. [S8]
- So one README example (`/showhow ...`) cannot be right for every agent.
- Say how to invoke it per agent, or say "your agent's skill prefix may differ" and show how to list skills.
- The `description` field decides implicit use: up to 1024 characters, and it should say what the skill does and when to use it. [S6]
- The `description` text is a trigger list, so a README can quote the two or three phrases that trigger it.

### 1.3 What the agent will do and access

- Skills can include `scripts/`, and Codex's page says to prefer instructions over scripts unless you need deterministic behavior or external tooling. [S8]
- The Codex page does not describe sandboxing for scripts; it points to separate pages. [S8]
- Claude Code's `allowed-tools` pre-approves tools for the turn that invokes the skill, and Claude Code applies it from project skills even in an untrusted folder, so the page tells readers to review the field in repository skills. [S7]
- `disable-model-invocation: true` stops Claude loading a skill on its own and is recommended for actions with side effects. [S7]
- skills.sh says routine audits happen but it does not guarantee each skill is safe, and it tells users to review skills before installing. [S5]
- anthropics/skills puts a plain disclaimer section in the README: for demonstration, behaviour may differ, test before critical use. [S10]
- Lesson: a skill README should state which files it reads, what it writes and where, which tools it runs (installers, renderers), what needs admin rights, and what it never does.
- vercel-labs/skills has no security section in its README and handles integrity through lock-file hashing, per the summary. [S12]
  That is the gap to beat, not a pattern to copy.

### 1.4 Cost and privacy

- Skills.sh's CLI collects anonymous install telemetry and documents it. [S5]
- vercel-labs/skills documents telemetry and the opt-out (`DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1`). [S12]
- obra/superpowers discloses telemetry for an optional component in its own section. [S11]
- Lesson: any network call, paid API or telemetry belongs in a named README section, with the opt-out and what is sent.
- Paid calls need the price and a "waits for your yes" line, because the agent, not the reader, issues the call.

### 1.5 Requirements

- The Agent Skills spec has an optional `compatibility` field (max 500 characters) for intended product, system packages and network needs. [S6]
- The same facts belong in the README's install section, because the spec field is read by agents and not by people choosing whether to install.

## 2. Ordering and length

### 2.1 What the guides say about order

- GitHub: a README says what the project does, why it is useful, how to get started, where to get help, and who maintains it. [S1]
- makeareadme.com order: name, description, badges, visuals, installation, usage, support, roadmap, contributing, authors, license, status. [S2]
- It says a project that has slowed or stopped should say so at the top. [S2]
- It says to keep the smallest useful example in the README and link to longer ones. [S2]
- Standard Readme fixes this order: title, banner, badges, short description, long description, table of contents, security, background, install, usage, extra sections, API, maintainers, thanks, contributing, license. [S3]
- Standard Readme requires title, short description, TOC (optional under 100 lines), install, usage, contributing and license, with license last. [S3]
- Its short description must be under 120 characters. [S3]
- Its badges and banner must not have their own heading, and the banner must be a local image directly after the title. [S3]
- Treat Standard Readme as a checklist of parts, not a mandate, because it is a spec for its own linter (secondary reading; it is a community spec, not a GitHub rule).

### 2.2 Above the fold

Observed pattern in the READMEs read (summaries, section 5):

- Title and a one-line tagline come first. [S12][S13][S14]
- A demo (GIF, screenshot or video) comes before or right after install. [S13][S14][S15]
- vhs puts a demo GIF near the top, then a tutorial, then install. [S13]
- ripgrep opens with a one-paragraph intro, badges, then a "Documentation quick links" block that points to install, guide and FAQ. [S14]
- Hyperframes opens with a tagline, a pitch line, nav links and an autoplaying hero video, then install per agent. [S15]
- Lesson for a skill: tagline, one sentence on what it does, demo, then a copy-paste install and one example command before any feature table.

### 2.3 Length and when to split

- makeareadme.com: "too long is better than too short", and use a wiki or other docs if the README gets too long. [S2]
- GitHub truncates README content past 500 KiB; that is a hard cap, not a style guide. [S1]
- GitHub finds a README in `.github`, the repo root or `docs`, in that order. [S1]
- vercel-labs/skills is long (about 12 sections) and links to `docs/` for detail and full flags. [S12]
- ripgrep keeps the README high-level and moves depth to `GUIDE.md` and `FAQ.md`. [S14]
- vhs is long because its command reference sits in the README, which is the pattern to avoid for a project with many options. [S13]
- Diataxis gives a reason to split: tutorials, how-to guides, reference and explanation serve different needs, and mixing them is a root cause of many documentation problems. [S4]
- Applied: the README holds the tutorial-shaped first run and a short reference pointer, and `docs/` holds the full option table, per-type guides and explanation of how it works.
- The 500 KiB cap is not the constraint. Scannability is. No source gives a line count, so treat any number here as judgment.

## 3. How GitHub renders demo video and GIFs

### 3.1 Limits from GitHub's docs

- Images and GIFs: 10MB. [S16]
- Videos: 10MB for repositories owned by a user or organization on a free plan, 100MB on a paid plan. [S16]
- Other files: 25MB. [S16]
- Supported video formats: `.mp4`, `.mov`, `.webm`, and GitHub recommends H.264 for the widest browser support. [S16]
- Video upload works "everywhere you can author Markdown in GitHub", which per the changelog covers repo Markdown files, so READMEs. [S17]
- The attaching-files page itself covers issues, pull requests and comments and says nothing about READMEs. [S16]
- The basic-syntax page says you can attach files such as images by dragging or pasting into `.md` files in a repo. [S18]
- A README's own size cap is 500 KiB, and an uploaded attachment does not count toward it because the README holds only a URL (inference, not stated by GitHub). [S1]

### 3.2 Two ways to put video in a README

- Upload route: drag the MP4 into the README editor on github.com, and GitHub inserts a `https://github.com/user-attachments/assets/<id>` URL. [S17] and secondary search summary [S19]
- A bare user-attachments URL on its own line renders as a playable video (secondary: a plugin README and a how-to blog, not GitHub docs). [S19]
- A `<video>` tag pointing at an `.mp4` committed to the repo does not play (secondary, one blog example). [S19]
- `<iframe>` tags are stripped, so a YouTube embed fails; the usual fallback is a clickable thumbnail image linking to the video (secondary). [S19]
- Repo images are better with relative links, which GitHub rewrites per branch and which survive clones. [S1][S18]
- A GIF in the repo is a plain image and plays everywhere, but it is capped at 10MB and has no sound. [S16]

### 3.3 What I could not confirm

- Autoplay behaviour of a user-attachments video in a README: no GitHub doc says.
- Poster frame: no GitHub doc says; showhow bakes the poster into frame 0, which is a safe workaround, and the first-frame behaviour itself is unverified.
- Whether the video has controls, loops, or plays muted: no source read.
- Whether the 10MB/100MB split applies to a drag-and-drop upload in a repo file editor in the same way as in an issue: the docs page names issues, pull requests and comments only.
- The Hyperframes README summary says "autoplaying hero video", but I did not check how it is done (GIF, video, or a linked page). [S15]

### 3.4 Social preview

- The repo's social preview image can be PNG, JPG or GIF, under 1 MB, at least 640 by 320 pixels, and 1280 by 640 for the best display. [S20]
- It is set under Settings > Social preview and is shown only for public repositories. [S20]
- Standard Readme's banner must be a local image in the repo, which is a separate thing from the social preview. [S3]

## 4. Tables vs prose, badges, TOC, accessibility

### 4.1 Tables vs prose

- No primary source ranks tables over prose, so this is judgment backed by the examples.
- vercel-labs/skills uses a command table and leaves flags inline in examples, then links to a reference. [S12]
- Hyperframes uses use-case and skill tables plus a comparison table. [S15]
- ripgrep uses a per-OS install list, each entry a short command block. [S14]
- Diataxis says reference should mirror the structure of the thing it describes, and tables fit that. [S4]
- Rule of thumb from these: a table for lookup facts (options, files, install per agent), prose for how and why, a command block for anything the reader will copy.

### 4.2 Badges

- makeareadme.com treats badges as optional metadata such as test status, and points to shields.io. [S2]
- Standard Readme: badges are optional, newline delimited, and have no heading of their own. [S3]
- skills.sh offers an install-count badge at `skills.sh/b/owner/repo`. [S5]
- anthropics/skills uses exactly one badge, a skills.sh badge. [S10]
- vhs and ripgrep use badges for release, docs and build status, which are live signals. [S13][S14]
- Lesson: keep a badge only if it shows a live fact. A static "agent skill" or "built with X" badge shows nothing a reader can check (judgment).

### 4.3 Table of contents

- GitHub generates an outline for any rendered Markdown file with two or more headings, behind an "Outline" icon at the top of the page. [S1][S18]
- No size or count limit is documented for it. [S1]
- Standard Readme requires a TOC when a README is 100 lines or more, and it must link every level-two heading. [S3]
- ripgrep has no TOC and uses a short "quick links" block, and vhs and Hyperframes are long with scannable headings. [S13][S14][S15]
- No source tests whether a manual TOC helps readers who skip the Outline icon.
- Judgment: a manual TOC is cheap and shows the whole shape without a click, but it is a duplicate of the outline. A short "quick links" row (install, usage, options, docs) is the ripgrep compromise.

### 4.4 Accessibility

- Alt text is "a short text equivalent of the information in the image", written as `![alt](path)`. [S18]
- W3C's alt decision tree: empty alt for decorative images or images that repeat nearby text; a short description for an image that adds meaning; complex images need their content given elsewhere on the page. [S21]
- Headings should be real headings in the markup, not just bold or large text. [S22]
- GitHub builds its outline and anchors from real headings, so skipped heading levels make a worse outline (inference). [S18]
- GitHub's alerts (NOTE, TIP, IMPORTANT, WARNING, CAUTION) should be used only when crucial, one or two per article, not back to back and not nested. [S18]
- For video, WCAG 1.2.2 wants captions for prerecorded audio in synchronized media, unless the media is a clearly labelled alternative to text that is already on the page. [S23]
- A README video has no alt text slot, so put a one-sentence text description next to it (judgment; no GitHub rule).
- showhow already writes `captions.srt` and a `showhow.md` companion, which are the right files for this.

## 5. Gap check: showhow's current README

README read: `README.md`, 309 lines, 12 level-two sections, one video, three badges, a manual Contents list.
Install was checked against Claude Code's marketplace command shape, which matches. [S9]

### 5.1 What other skill and CLI READMEs do well

| Repo | Does well | Source |
|---|---|---|
| anthropics/skills | Short; one badge; install per surface; minimal copyable skill template; blunt disclaimer | [S10] |
| obra/superpowers | One block per agent (16); pipeline shown as numbered steps; troubleshooting and telemetry disclosure. Weak: long, repeated blocks, sponsor pitch near the top, one-line skill descriptions | [S11] |
| vercel-labs/skills | Supported-agent callout above the fold; command table; flags inline; details in `docs/`; telemetry opt-out. Weak: no security section | [S12] |
| charmbracelet/vhs | Demo GIF near the top, then a short tutorial, then install. Weak: command reference makes it very long | [S13] |
| BurntSushi/ripgrep | Quick-links block, short install commands per OS, depth in `GUIDE.md` and `FAQ.md` | [S14] |
| heygen-com/hyperframes | Hero video, install per agent with skills-first path, tables, expandable details. Weak: very long | [S15] |

### 5.2 What showhow already does right (keep)

- Tagline, one-paragraph description and a video above the fold, then four real example commands. [S2][S13][S15]
- The video is a user-attachments URL on its own line, the form that plays. [S17][S19]
- Output files table: concrete, scannable, and tells the reader what lands on disk.
- Privacy and cost section: names every network call, what is sent, the price estimate, the "waits for a yes" rule and what it skips. This is the part most skill READMEs lack. [S5][S11][S12]
- Install is split into numbered steps with the Windows installer separated from the macOS and Linux tool table, and pinned versions.
- Credits and licences: needed because of CC BY music and fonts.
- Plain wording, no marketing words, and hyphens instead of em dashes (checked below).
- Relative links to repo files; GitHub recommends this. [S1]

### 5.3 Gaps, ranked by impact

1. **No install command above the fold.**
   The first install command is at line 79, after "What it makes" and "What you get".
   Fix: a three-line "Quick start" under the video (add skill, add Hyperframes, run `/showhow install`, then one example), and link down to the full Install section.
   Source basis: vhs and Hyperframes both put a first run early. [S13][S15]
2. **Invocation may be wrong for the plugin route.**
   Claude Code namespaces plugin skills as `/plugin-name:skill-name`. [S7][S9]
   showhow's plugin and skill are both named `showhow`, so the plugin route may expose `/showhow:showhow`, while `npx skills add` may expose `/showhow`.
   I could not test which is true.
   Fix: test both installs, then say in the README which command each route gives.
3. **Trust information is at line 282.**
   A skill that installs software (Node, ffmpeg, Python, whisper-cpp, optional Docker with admin) and may send a script to ElevenLabs should say so early.
   Fix: a short "What it does on your machine" box right after Install, with four bullets (installs, reads, network calls, paid calls) and a link to the full section.
   Source basis: skill-specific needs in 1.3 and 1.4. [S5][S7][S10]
4. **Reference content bloats the README.**
   Lines 153 to 273 (video types, voice, look and feel, quality checks, options) are reference and explanation, about 40 percent of the file.
   Fix: move to `docs/` (see 5.4) and leave a one-row-per-type table plus links.
   Source basis: ripgrep, vercel-labs/skills; Diataxis. [S4][S12][S14]
5. **Static badges.**
   "Agent skill" and "Built with Hyperframes" show nothing live.
   Fix: keep License; replace the "Agent skill" badge with the skills.sh install-count badge at `skills.sh/b/Beer-de-Vreeze/showhow`; move "Built with Hyperframes" into the credits line. [S5][S10]
6. **No text alternative or poster beside the video.**
   The caption line is "showhow 3.0, made with showhow." and says nothing about what the video shows.
   Fix: one sentence under the video saying what it shows (judgment), plus a link to the `showhow.md` companion if a sample is published. [S23]
7. **No support, contributing or status section.**
   Standard Readme requires Contributing, and makeareadme.com lists support and project status. [S2][S3]
   Fix: a three-line section: where to file issues, whether PRs are welcome, and what to expect.
8. **No troubleshooting.**
   The install path has several failure points (PATH after restart, `HYPERFRAMES_PYTHON`, missing whisper-cli).
   Fix: a short list of the three most likely failures, or a `docs/troubleshooting.md` link. superpowers has such a section. [S11]
9. **Supported-agent claim is broader than the install section.**
   Line 9 names Claude Code, Codex, OpenCode and "any agent that loads SKILL.md skills", but the install section shows only the skills CLI and Claude Code.
   Fix: say which agents were tested, or add one line per agent for how to confirm the skill loaded. [S8]
10. **Manual Contents list.**
    It duplicates GitHub's Outline. [S1]
    After the move to `docs/` the README drops to about 7 sections, so the list can go, or shrink to a quick-links row.
11. **Social preview not checked.**
    I could not see the repo settings. The image should be under 1 MB and 1280 by 640. [S20]

### 5.4 Keep, cut, move, add

| Action | Item |
|---|---|
| Keep | Tagline, description, video, example commands, output files table, install steps, privacy and cost, credits, license |
| Cut | "Agent skill" badge; the manual Contents list (or shrink it); the "`--mode general` is gone" note (move to a changelog or `docs/`) |
| Move to `docs/` | Video types detail, voice/music/languages, look and feel, quality checks, full options table, how it works, per-OS tool table |
| Add | Quick start above the fold; per-route invocation line; "what it does on your machine" box; contributing and support; troubleshooting; one sentence describing the video |
| Re-check | Plugin command name; which agents were tested; the video's size and plan limit (10MB free, 100MB paid) [S16] |

## 6. Checklist for showhow's README

Tick each item against the current README.
Status is from my read of the file, not from running anything.

- [ ] A first-run block (add skill, add Hyperframes, one example command) sits above the first feature table. Currently: no, install starts at line 75.
- [ ] The invocation command is correct for each install route, and the README says which route gives which command. Currently: untested for the plugin route (`/showhow` vs `/showhow:showhow`).
- [ ] Every agent named in the intro has an install line or a "how to check it loaded" line. Currently: only the skills CLI and Claude Code have install lines.
- [ ] The README states what is installed, what is read, what is sent over the network and what costs money, within the first screen after Install. Currently: all stated, but at line 282.
- [ ] The privacy section names the opt-out or the flag for each network call. Currently: yes for the paid calls; the free downloads (Incompetech, Openverse) have no opt-out named.
- [ ] The short description is under 120 characters. Currently: tagline is 52 characters (yes). [S3]
- [ ] The video is an uploaded attachment on its own line, under 10MB on a free plan or 100MB on a paid plan, H.264 MP4. Currently: attachment URL yes; size and codec unchecked. [S16]
- [ ] A one-sentence text description sits beside the video. Currently: no.
- [ ] Each badge shows a live fact. Currently: License yes; "Agent skill" and "Built with Hyperframes" no.
- [ ] Heading levels never skip (h1, then h2, then h3). Currently: yes in the file as read.
- [ ] Images (if added) have alt text per the W3C tree: empty when decorative, short when informative. Currently: no images other than badges. [S21]
- [ ] Reference material (full options, per-type guides) lives in `docs/` and the README links to it. Currently: no, about 120 lines of it in the README.
- [ ] The README has a Contributing and Support section. Currently: no. [S2][S3]
- [ ] A troubleshooting list covers the three most likely install failures. Currently: no.
- [ ] Credits and licences for CC BY and OFL assets stay in the README or in a linked `CREDITS.md`. Currently: in the README, fine.
- [ ] Wording rules: no em dashes, no marketing words, one sentence per line. Currently: see the check below.
- [ ] The GitHub About line, topics and social preview (under 1 MB, 1280 by 640) are set. Currently: not checked. [S20]

## Sources

| ID | What | URL | How read |
|---|---|---|---|
| S1 | GitHub Docs, About READMEs (contents, location order, 500 KiB truncation, outline, relative links) | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes | Fetch summary |
| S2 | makeareadme.com (sections, "too long is better than too short", visuals, status) | https://www.makeareadme.com/ | Fetch summary |
| S3 | Standard Readme spec (section order, TOC at 100 lines, 120-character description, badge and banner rules) | https://github.com/RichardLitt/standard-readme/blob/main/spec.md | Fetch summary |
| S4 | Diataxis, start here (four doc types, do not mix) | https://diataxis.fr/start-here/ | Fetch summary |
| S5 | skills.sh docs (install command, telemetry, badge, audits, review before install) | https://skills.sh/docs | Fetch summary |
| S6 | Agent Skills specification (frontmatter fields, `compatibility`, 500 lines, progressive disclosure) | https://agentskills.io/specification | Fetch summary |
| S7 | Claude Code docs, skills (paths, `/name` invocation, plugin namespacing, `allowed-tools`, `disable-model-invocation`) | https://code.claude.com/docs/en/skills | Fetch summary; last 12,148 characters not read |
| S8 | Codex skills docs (scan paths, `$skill` and implicit invocation, scripts, 2 percent context cap). The old URL https://developers.openai.com/codex/skills redirects here | https://learn.chatgpt.com/docs/build-skills | Fetch summary |
| S9 | Claude Code docs, create a marketplace (`marketplace add`, `plugin install name@marketplace`, entry and manifest name must match) | https://code.claude.com/docs/en/plugin-marketplaces | Fetch summary |
| S10 | anthropics/skills README | https://github.com/anthropics/skills | Fetch summary |
| S11 | obra/superpowers README | https://github.com/obra/superpowers | Fetch summary |
| S12 | vercel-labs/skills README | https://github.com/vercel-labs/skills | Fetch summary |
| S13 | charmbracelet/vhs README | https://github.com/charmbracelet/vhs | Fetch summary |
| S14 | BurntSushi/ripgrep README | https://github.com/BurntSushi/ripgrep | Fetch summary |
| S15 | heygen-com/hyperframes README | https://github.com/heygen-com/hyperframes | Fetch summary |
| S16 | GitHub Docs, attaching files (10MB images and GIFs, 10MB or 100MB video, 25MB other, mp4/mov/webm, H.264) | https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files | Fetch summary |
| S17 | GitHub changelog, video uploads generally available (2021-05-13) | https://github.blog/changelog/2021-05-13-video-uploads-now-generally-available | Fetch summary |
| S18 | GitHub Docs, basic writing and formatting syntax (alt text, alerts, relative links, outline, `<picture>`) | https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax | Fetch summary |
| S19 | Secondary: community guides on README video (bare user-attachments URL plays, repo-file `<video>` does not, iframes stripped) | https://bobbyhadz.com/blog/embed-video-into-github-readme-markdown ; https://www.npmjs.com/package/markdown-it-github-video | Search summary only, pages not opened |
| S20 | GitHub Docs, social media preview (under 1 MB, 640x320 minimum, 1280x640 best) | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview | Fetch summary |
| S21 | W3C WAI, alt decision tree | https://www.w3.org/WAI/tutorials/images/decision-tree/ | Fetch summary |
| S22 | WCAG 2.2 Understanding 1.3.1, info and relationships (headings in markup) | https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html | Fetch summary |
| S23 | WCAG 2.2 Understanding 1.2.2, captions prerecorded | https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html | Fetch summary |

## What I did not verify

- Every page is a fetch-tool summary, not a raw read, so figures and quotes need a re-check at the source.
- Whether a user-attachments video in a README autoplays, loops, shows controls or uses a poster: no GitHub doc found.
- Whether the 10MB/100MB video limit applies to uploads made in a repo file editor the same way as in issues: the page names issues, pull requests and comments only.
- That a repo-file `<video>` tag fails and that iframes are stripped: secondary sources from a search summary, not opened.
- The GitHub topics doc returned 404, so topic limits and the discovery effect are not covered.
- I did not run showhow's plugin install, so whether the plugin route gives `/showhow` or `/showhow:showhow` is open.
- I did not read the six comparison READMEs in full; "does well" comes from summaries and may miss parts.
- I did not check the repo's About text, topics, social preview, or the size and codec of the embedded video.
- No source tests whether a manual TOC or badges change reader behaviour; those points are judgment.
- Not researched: the agent-skill directories beyond skills.sh (for example marketplaces' listing requirements), and non-English README conventions.
