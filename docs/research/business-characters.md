# Business characters for showhow videos

Research date: 2026-12-01.
Builds on `docs/research/characters.md` (behaviour modelling, pedagogical agents, Open Peeps, DiceBear, Blush, Kenney licences).
That file is not repeated here; only what is new is added.
Marks: [P] = primary source (brand guideline, licence page, regulator, paper abstract, standard).
[S] = secondary (blog, agency write-up, search-result summary); verify before relying on it.
[G] = general knowledge or my inference, not checked against a source.
Sources are listed at the end; "(search)" means read as a search-result summary, not the full page.

## Summary

- Business mascots fall into six working types: animal, abstract blob or shape, robot or object with a face, a plain human figure, the product icon with limbs, and a restrained line-art figure.
  Animals are the most common type in B2B tech (about 61% of 105 recurring mascots counted) [S1].
- Mascots make a brand easier to recall; they do not make it different, and the evidence for payoff is mostly consumer (B2C), not B2B [S1, S11].
- The best primary guidance on use comes from the brands themselves: GitHub tells its own teams not to use Mona for money, security, sales, enterprise offerings, apologies, politics or crises [P10].
  Mailchimp never personifies Freddie [P12].
- For showhow, a character is a few seconds of entrance, one gesture and an exit; keep it off any step that teaches (see `skills/showhow/references/characters.md`).
- Start from CC0 or no-attribution parts, or draw a new figure from flat shapes.
  Avoid CC BY-SA sets (OpenMoji) and CC BY styles unless you will carry the credit and the licence terms.
- Never use a competitor's mascot, a real person's likeness, or a character that stands in for a regulated product claim.

## 1. Mascot archetypes businesses use

### 1.1 Animal

- Examples: Duolingo's Duo (an owl, with a cast of world characters whose mouths have 20+ shapes each) [P13]; Mailchimp's Freddie (a chimp) [P12, S4]; the Go Gopher and Tux in open source [S1].
- Why it works: animals are 61% of the mascots in a 2026 census of 105 B2B tech brands, and over half sit in developer tools and open source [S1].
  Animal shapes simplify to a round head plus a few distinct extras (ears, tail), which suits a flat SVG with `ear-l`, `ear-r` and `tail` parts [G].
- Fits: consumer apps, education, developer tools, retail, martech.
- Risks:
  - Childish read.
    The ASA tells UK advertisers to be wary of cartoon characters and cute animals that could appeal particularly to children [P16 (search)].
    That matters for gambling, alcohol, less healthy food and finance aimed at young audiences.
  - Cultural meaning of animals differs by market [G]; check the animal with the people who will watch.
  - Distinctiveness: a mascot pays off only if the brand is already distinctive, and should be judged on brand attribution rather than likability [S11 (search)].

### 1.2 Abstract blob or shape

- Examples: Headspace's rounded, simplified characters with two-dot faces and a warm palette (the dot-eye and rounded-only rules come from an unofficial guide) [S2, S3 (search)].
  Headspace moved to a simplified style because feedback called the earlier look "childish and cartoony", and it needed to work for more ages and more parts of the company [S2].
  Headspace's characters were not meant to be brand mascots in the first place [S3 (search)].
- Why it works: no species, age, gender or skin colour to get wrong; a rounded body animates with few parts [G].
  DiceBear ships several CC0 blob styles (Blobs, Shapes, Thumbs, Moods) [P1].
- Fits: wellbeing, healthcare-adjacent apps, finance, SaaS aimed at mixed audiences.
- Risks: weak recall if the shape is generic; expression range must carry the personality because the body has none.

### 1.3 Friendly robot or object with a face

- Examples: GitHub's Hubot and Copilot as sidekicks to Mona (named on GitHub's brand pages; the mascot page itself covers Mona and Ducky only) [P10, S5 (search)]; Clippy as the cautionary precedent for an assistant that interrupts [S1].
- Why it works: robots read as neutral about people and fit tools, automation and AI; an object (a cloud, a key, a mailbox) can stand for the product's job [G].
- Fits: B2B SaaS, developer tools, fintech back office, IoT, support tools.
- Risks: a robot beside an AI feature can suggest the character is the AI; do not let it speak for the product's output.
  The STFO author sees AI agents turning the mascot into the product's interface [S1].
  Keep it a guide, not the answer.

### 1.4 Plain human cast

- Examples: Slack's illustration library of people for marketing and external material that needs "a touch of humanity or a friendly face", and so customers can see themselves [S10 (search); the library itself is behind a sign-in].
  Open Peeps, Humaaans and Blush people are the open versions [P6, P7, P4].
- Why it works: people can show a behaviour, a role or a before-and-after, which is where characters help learning most (see `docs/research/characters.md`, section 1).
- Fits: internal training, onboarding, healthcare how-tos, education, any process video with roles.
- Risks: stereotypes and tokenism (that file, section 5); real-person likeness; a human figure invites readings of age, race and gender that a blob avoids.
  Rotate roles; do not tie a trait to the wrong-doer.

### 1.5 The product's own icon brought to life

- Examples: Mailchimp's icon contains Freddie, and the style guide says "we never personify him": no writing in his voice, no content from his perspective [P12].
  Mailchimp's 2018 rebrand kept the chimp but simplified it so it works at many sizes [S4 (search)].
- Why it works: no new asset to learn; the logo already carries recognition.
- Fits: any app with a simple mark, especially consumer and prosumer.
- Risks: the logo is a trademark with its own usage rules, which often ban changing it (GitHub forbids modifying its logos and using its mascots in place of the logo [P9]).
  Animating your own logo is fine; animating someone else's is not.

### 1.6 Restrained line-art figure

- Examples: Notion's hand-drawn, black-and-white, same-thickness line characters with deliberately uneven proportions [S9 (search)].
  The widely quoted stroke specs come from a community skill file, not Notion; do not treat them as rules [S9 (search)].
  Imitators copy the drawing without the rest of the system [S9 (search)].
- Why it works: it sits on a quiet page, carries mood without a colour palette, and survives grayscale [G].
- Fits: productivity tools, finance, legal, healthcare, any brand whose look is plain.
- Risks: easy to imitate Notion too closely; keep your own line weight and proportions.

### 1.7 Which archetype for which business

| Business | Safer | Use with care | Avoid |
|---|---|---|---|
| B2B SaaS | Robot or object, blob, icon, line figure | Animal (fine in developer tools [S1]) | Cute animal on a security or billing step [P10] |
| Consumer app | Animal, blob, icon | Human cast | Characters that block the UI |
| Finance | Blob, line figure, no-face guide | Robot | Any character on fees, risk, loans or complaints [P10, G] |
| Healthcare | Blob, plain human cast, line figure | Animal for children's services | Any character that implies a product claim, results or diagnosis [G] |
| Education | Animal, blob, human cast | Robot | Characters that grade or shame the learner [G] |

The columns are my synthesis from [P10, P16, S1] and [G]; no source tabulates them.

## 2. What makes a mascot work in short video

- Evidence is thin and mostly craft advice; the rules below are working defaults.
- **Silhouette first.**
  Fill the figure solid black; if the pose and the character are still readable, the shape holds at small sizes [S6 (search)].
  Give each part a clear outline so the silhouette changes when `arm-r` lifts for a wave [G].
- **Few shapes, each one meaning something.**
  Circles read as friendly, squares as dependable, triangles as sharp [S6 (search)].
  Duolingo's design guide came before animation, and each character got general pose states plus separate mouth-only states [P13].
  showhow has no lip sync, so spend that budget on two or three expressions instead.
- **Palette tied to the brand.**
  GitHub's illustration palette is a triad that stays close to its UI colours, and mascots have a dark-mode variant [P11, P10].
  Rule for showhow: body from the accent, outline and details from the ink, face and highlight from the paper, and one tint of the accent for shading.
- **Consistency rules written down.**
  GitHub artists work from model and expression sheets [P11]; Headspace keeps a small team and weekly stand-ups so assets stay consistent [S2].
  For a kit: one line weight, one corner radius, feet on the bottom edge, always front-facing, eyes at the same height.
- **Expression range.**
  Headspace widened its characters to show stress and sadness as well as joy [S3 (search)].
  Three states are enough for showhow: neutral, pleased, thinking [G].
- **Few moving parts.**
  Duolingo's pipeline is lighter when each character is a small set of states, because thousands of lessons had to run on Android, iOS and web without large files [P13].
  showhow's kit has the same logic: `head`, two arms, two legs, plus at most one or two extras.
- **Motion is optional for the viewer.**
  Moving content that starts automatically, lasts over five seconds and sits beside other content needs a way to pause, stop or hide it (WCAG 2.2 SC 2.2.2, Level A) [P14].
  A rendered video is not a web page, but keep the character's time on screen short; a loop that runs under a how-to step fails the same intent [G].
- **Use sparingly.**
  GitHub's rule: "less is more", no mascot as a space filler, and public use needs brand approval [P10].
  For consumer-brand evidence on trust: a spokes-character's features improve brand attitude through trust, and mainly for people with little experience of the brand [P15 (abstract)].
  That fits a how-to for new users, and says little for existing ones.

## 3. Open-licence starting points

All licence pages were read 2026-12-01 unless marked.
"Parts" means whether the set can supply the flat, named groups showhow needs (`head`, `arm-l`, `arm-r`, `leg-l`, `leg-r`).
My parts judgement is [G] unless a source says otherwise.

| Set | Licence | Commercial, modify | Attribution | Parts for showhow |
|---|---|---|---|---|
| Open Peeps (Pablo Stanley) | CC0 [P6, P1] | Yes, yes | None | Sections for body language, hair, glasses, facial hair and expressions; standing, sitting and bust poses [P6]. Poses are whole figures, so arms are not separate; you re-cut them in an editor |
| Humaaans (Pablo Stanley) | CC0 [P7] | Yes, yes | None | Mix-and-match hair, tops and pants; the page says parts can be rotated and positioned but gives no part list [P7]. Check the file before promising `arm-l` and `arm-r` |
| DiceBear styles | Per style: 44 CC0 (Blobs, Shapes, Thumbs, Moods, Lorelei, Notionists and others), 14 CC BY 4.0 (Adventurer, Big Ears, Croodles, Miniavs, Personas, Toon Head and others), Avataaars and Bottts on the artist's terms ("free for personal and commercial use"), Icons MIT; code MIT [P1] | CC0 yes, yes; CC BY yes, yes with credit; artist terms yes | CC BY: credit the artist and link the licence | Heads and shoulders only; no legs. Good for a `head`-only badge or to borrow a face. The page is a summary; the linked licence texts are authoritative [P1] |
| Bottts / Pixelbot (robot styles) | Bottts: artist terms [P1]; Pixelbot: CC0 [P1] | Yes | None stated | Robot head and body; no limbs |
| OpenMoji | CC BY-SA 4.0 [P2] | Yes, yes | Credit required, say if you changed it; for video, put the credit in the description and mention it in the credits or voice track when first shown [P2] | Single emoji glyphs. ShareAlike means your modified version must carry CC BY-SA 4.0 [P2]; a brand character built on it would be share-alike. Avoid for a brand mascot |
| Blush (platform and its collections) | Blush licence [P4] | Yes (client work too), yes | Not required | You may not resell or redistribute, print on merchandise, compile into a competing service, or claim ownership, even of modified versions [P4]. Per-collection parts vary |
| unDraw | unDraw licence [P3] | Yes, yes | Not required [P3] | Scene illustrations, not rigs. Bans packaging assets into packs, building a competing service, and AI training or fine-tuning use [P3]. Do not ship it inside a kit that others download |
| Kenney characters | CC0 [P5, P8] | Yes, yes | Not required; credit appreciated [P5] | The Toon Characters 1 page lists 270 assets tagged "character" and "poses", with no stated format or part split [P8]. Many Kenney sets are sprite sheets or 3D, so check for SVG before using it in a flat kit |

Rules that follow:

- Prefer CC0 and no-attribution sets for a kit that others copy.
  Keep a copy of the licence text, the download date and the source URL in `cast.json` (`source`, `licence`).
- A kit is "built from" an open set, not "an open set": if you change a CC BY or CC BY-SA set, you still owe the credit, and with BY-SA the share-alike obligation applies to your adapted art [P2].
  I did not verify how CC BY-SA attaches to a video that contains a share-alike character; ask counsel if it matters.
- Do not put unDraw or Blush files in a kit the repo ships; both ban redistribution [P3, P4].
- Check each set's file for real SVG groups before promising a move.
  I did not download any set.

## 4. Practical rules for showhow

### 4.1 When not to use a character

- GitHub states where its own mascots do not appear: money, security, sales, enterprise offerings, apologies, politics, crises, and serious topics [P10].
  Use that list as the default no-go for a business video.
- Regulated and sensitive subjects (a loan's fees, a drug's risks, an investment's risk, legal rights, a data breach notice, an apology): use no character, or a faceless guide that never reacts to the content [G].
  A mascot that smiles through a risk warning looks like a claim.
- ASA: cartoon characters and cute animals can appeal particularly to children, which matters for gambling and alcohol ads and for less healthy food, where a brand character was banned from an ad [P16 (search)].
  For financial products the regulator is mainly the FCA, and I found no mascot-specific rule [P16 (search)].
  US rules (FTC) on mascots in health or finance ads were not checked.
- A how-to step that points, acts or shows its result gets no character on screen at all (see `characters.md`, "When a character helps, and when it hurts").
- No one in the audience should need the character to understand the step [G].

### 4.2 Likeness and other people's mascots

- Never draw a real person.
  If a character's name or likeness identifies a living person, the USPTO generally requires that person's consent to register it [S8 (search)]; the same logic applies to using it.
- Never use a competitor's mascot or a lookalike.
  GitHub says no adaptation or use of any kind of its registered Octocat without written permission [P9]; it also bars implying endorsement or affiliation [P9].
  Do not make "a cat-octopus" to sit beside a GitHub integration; use the plain GitHub logo as GitHub allows, to show that you integrate with it [P9].
- Drawing "in the style of" a known brand is the risk case: imitators of the Notion style copy the drawing without the system, which marks them as imitators [S9 (search)].
- A kit made from the user's reference sheet needs the owner's approval (existing rule in `characters.md`).

### 4.3 Trademark when a mascot becomes part of a brand

- Copyright covers the drawing; trademark covers the character as a source of goods or services, and only when used that way in commerce [S8 (search)].
  A character that appears only inside a creative work usually does not work as a trademark; it must identify the source beyond its role [S8 (search)].
- If the mascot is yours: register the name and image for the relevant classes, after a clearance search; the filing fee is per class (one firm cites $350) [S8 (search)].
- If the mascot came from an open set, you cannot own the base art: CC0 art can be copied by anyone, so a plain Open Peeps figure is weak as a trademark.
  Change enough that it is yours (new shapes, name, palette), and record who drew the changes [G].
- Provenance matters: the Octocat began as stock clip art by Simon Oxley, which GitHub licensed, renamed and trademarked after redrawing [S5 (search); details conflict between sources].
  Keep the receipt for whatever you build on.
- Write the usage rules once, as Mailchimp did: what the character may do, and what it may not (never speak, never take a position) [P12].

## Starter characters for showhow

Each is flat shapes, front-facing, feet on the bottom edge, one line weight.
Palette rule for all: body = brand accent; outline and details = brand ink; face and highlights = paper (the brand's light surface or white); one 30% tint of the accent for shading.
If accent and ink fail 4.5:1 contrast with each other, darken the outline, not the body [G, WCAG AA].
Parts are `head` plus those listed; each uses the moves in `characters.md` (`hopIn`, `wave`, `walkIn`, `peek`, `wiggle`).

### 1. Blob

- Concept: a rounded-rectangle body with two dot eyes and a small mouth; no species or gender.
- Fits: B2B SaaS, wellbeing, healthcare-adjacent apps, finance (calm), any mixed audience.
- Parts: `head` (the whole body with face), `arm-l`, `arm-r` (short capsules), `leg-l`, `leg-r` (stubs). Pivots: shoulders at the top of each arm.
- Make it yours: the body proportions (taller or squatter), the accent, eyes (dots, ovals or half-closed), and a single mark on the chest (a letter, your logo's shape).

### 2. Helper robot

- Concept: a box head with an antenna, a small body, and a screen face with two eye shapes.
- Fits: developer tools, automation, fintech back office, IoT, support tools.
- Parts: `head`, `antenna` (for `wiggle`), `arm-l`, `arm-r`, `leg-l`, `leg-r`.
- Make it yours: head shape (square, round, tablet), antenna tip, the screen colour (a tint of the accent), and the eye shapes.
- Keep it a guide; it must not read as the product's AI giving answers [S1].

### 3. Small animal

- Concept: a round-headed animal with two ears and a tail (fox, owl, cat or bear in the same simple construction).
- Fits: consumer apps, education, retail, martech, developer communities.
- Parts: `head`, `ear-l`, `ear-r`, `tail`, `arm-l`, `arm-r`, `leg-l`, `leg-r`.
- Make it yours: species and ear shape, tail shape, one marking in the ink or accent tint, and the name.
- Check the animal's meaning in the target market, and the child-appeal rules if the product is regulated [P16 (search)].

### 4. Icon buddy

- Concept: your app icon or logo mark as the body, with a face on it and arms and legs added.
- Fits: any app or product with a simple mark; the quickest to make theirs.
- Parts: `head` (the icon with face), `arm-l`, `arm-r`, `leg-l`, `leg-r`.
- Make it yours: the icon shape itself, the face placement, and limb style (thin lines or capsules).
- Check the logo usage rules first; it must be your own mark, and the character must not change it in public use beyond what your brand rules allow [P9, P12].

### 5. Plain person

- Concept: a simple flat figure with a round head, a bean torso, and a distinct hair shape; clothing in accent and ink.
- Fits: internal training, onboarding, healthcare and education how-tos, process videos with roles.
- Parts: `head`, `hair` (one strand or tuft for `wiggle`), `arm-l`, `arm-r`, `leg-l`, `leg-r`.
- Make it yours: hair shape and colour, clothing colour, build, and glasses or a lanyard; make a second and third figure with different silhouettes, not only different colours [`characters.md`, section 5].
- Draw it fresh from shapes; use Open Peeps or Humaaans only as a reference you may change, and never a real person.

### 6. Faceless guide

- Concept: a line-art figure, a round head with no features, a bean torso, one accent scarf or badge; the pose carries the mood.
- Fits: finance, legal, healthcare, security-adjacent products, and any brand with a plain look.
- Parts: `head`, `scarf-tail` (for `wiggle`), `arm-l`, `arm-r`, `leg-l`, `leg-r`.
- Make it yours: line weight, scarf or badge colour, and head shape (round, oval, rounded square).
- Use it for the entrance and the outro only; it never reacts to a risk, fee or warning [P10, G].

## What I could not verify

- The official Duolingo and Headspace brand guideline pages: Duolingo's redirected and Headspace's were not retrieved.
  Duo's shape and colour rules, and Headspace's "rounded shapes only" rule, are not confirmed from the brands.
- Slack's illustration rules (the library is behind a sign-in) and Notion's official brand guide.
- Mailchimp's full brand asset page: only the "never personify" sentence was read.
- Whether Open Peeps, Humaaans, Kenney or Blush files contain separate, named `arm` and `leg` groups; I did not download any.
- The OpenMoji SVG structure, and how CC BY-SA applies to a video that contains a modified OpenMoji character.
- US advertising rules on mascots in health and finance (FTC), and any B2B-specific mascot effectiveness study; the evidence found is consumer or agency opinion.
- Octocat origin details beyond a design-history summary; sources disagree.
- Trademark points come from law-firm blogs, not the USPTO manual; ask counsel before registering.

## Sources

All read 2026-12-01.
"(search)" = search-result summary only.

- P1. DiceBear style licences. https://www.dicebear.com/licenses/ (fetched)
- P2. OpenMoji FAQ (CC BY-SA 4.0, credit wording, video credit). https://openmoji.org/faq/ (fetched)
- P3. unDraw licence. https://undraw.co/license (fetched)
- P4. Blush licence. https://blush.design/license (fetched)
- P5. Kenney licence note (CC0). https://kenney.nl/support (fetched)
- P6. Open Peeps (CC0, components). https://www.openpeeps.com/ (fetched)
- P7. Humaaans (CC0). https://www.humaaans.com/ (fetched)
- P8. Kenney Toon Characters 1 (CC0, 270 assets). https://kenney.nl/assets/toon-characters-1 (fetched)
- P9. GitHub brand, logo and trademark rules (Octocat). https://brand.github.com/foundations/logo (fetched)
- P10. GitHub brand, mascots (Mona, Ducky, usage limits). https://brand.github.com/graphic-elements/mascots (fetched)
- P11. GitHub blog, How we illustrate at GitHub. https://github.blog/engineering/user-experience/how-we-illustrate-at-github (fetched)
- P12. Mailchimp style guide, Writing about Mailchimp (Freddie never personified). https://styleguide.mailchimp.com/writing-about-mailchimp/ (fetched)
- P13. Duolingo blog, world character visemes (20+ mouth shapes, design guide first). https://blog.duolingo.com/world-character-visemes (fetched)
- P14. WCAG 2.2, Understanding SC 2.2.2 Pause, Stop, Hide. https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html (fetched)
- P15. Garretson and Niedrich (2004), Spokes-characters: creating character trust and positive brand attitudes, Journal of Advertising 33(2):25-36. https://repository.lsu.edu/marketing_pubs/39 (search; abstract only)
- P16. UK ASA, particular appeal of animals and cartoon characters. https://www.asa.org.uk/news/the-particular-appeal-of-animals.html and https://www.asa.org.uk/advice-online/children-general.html (search); M&M's character ruling https://www.marketingweek.com/mms-brand-character-lhf-ad-rules/ (search)
- S1. STFO, B2B mascot census, 105 mascots, 2026-06-08 (author sells positioning work). https://www.stfo.io/research/b2b-mascot-census (fetched)
- S2. Blush interview with Karen Hong on Headspace illustration. https://blush.design/blog/post/headspace-mindfulness-app (fetched)
- S3. Headspace characters and style rules. https://advertisingweek.com/aw360/news/unlocking-headspaces-inner-brand-character/19717/ ; https://blakecrosley.com/guides/design/headspace (search; the rules there are unofficial)
- S4. Fast Company on Mailchimp's 2018 rebrand. https://www.fastcompany.com/90241616/see-mailchimps-weird-new-branding (search)
- S5. Octocat origin. https://cameronmcefee.com/work/the-octocat/ and https://github.blog/2012-03-12-the-creation-of-an-octocat (search)
- S6. Shape language and silhouette test. https://blog.cg-wire.com/character-shape-language/ and https://www.creativebloq.com/art/digital-art/how-shape-can-make-or-break-your-character-art (search)
- S8. Character and mascot trademark guides. https://secureyourtrademark.com/can-you-trademark/trademark-a-mascot/ ; https://novagraaf.com/en/insights/registering-character-marks-case-uncle-sam ; USPTO living-individual consent https://www.uspto.gov/trademarks/laws/inquiry-regarding-nameportraitsignature-particular-living-individual-mark (all search)
- S9. Notion illustration style (third party; no official guide found). https://webtrends.pages.dev/posts/notion-marketing-design-analysis and https://www.notion.com/blog/the-thinking-behind-our-latest-brand-campaign (search)
- S10. Slack design on its people illustration library. https://slack.design/?p=19338 ; brand hub https://brand.slackhq.com/ (search)
- S11. B2B mascot opinion on distinctiveness. https://www.thedrum.com/opinion/2024/02/21/b2b-mascots-are-out-favor-they-still-deliver-great-results (search)
