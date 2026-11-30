# Commercial video research for showhow promo mode

Scope: B2B SaaS promo video practice, cut-down specs, hype style safety, Microsoft partner branding, and EU/NL claim law.
Date checked for every source: 2026-11-30.
Read method matters: WebFetch was broken in this session, so most platform and data facts below come from search-engine summaries of the primary page (marked "(summary)"), not a full read.
Facts read directly from the page text are marked "(read)".
Third-party blog numbers are marked "(secondary)" and must not be hard-coded as rules.
Repo docs `instructional-video-evidence.md` and `competitor-landscape.md` were skimmed; nothing here repeats them (they cover teaching video and tools).

## Summary

- Platforms want short for cold reach: LinkedIn recommends 15 to 30 seconds, YouTube bumpers are 6 seconds, Meta/TikTok reservation ads favour 9 to 15 seconds.
- The decided 30 to 60 second main cut fits warm leads, the website and Wistia-style data, not cold LinkedIn paid reach; the teaser cut carries the cold audience.
- Brand early is supported by Google (ABCD: brand in the first 5 seconds) and a LinkedIn-sourced 17% CTR figure (secondary), which sits in tension with "hook first, product second".
- Muted viewing is the default on LinkedIn: captions or burned-in text carry the whole message.
- Microsoft's screenshot permission is strict (no cropping, no portions, no overlays) and conflicts with zoom-and-highlight demos of Microsoft UI unless the reseller agreement says otherwise.
- Hype style is safe if no more than 3 flashes per second (WCAG 2.3.1) and no large-area luminance or saturated red flicker.
- Customer logos, quotes and numbers need written permission and a source on file; comparative claims have six-plus cumulative conditions.

## 1. What makes B2B promo video work

### Length by placement

- LinkedIn video ads accept 3 seconds to 30 minutes; LinkedIn recommends 15 to 30 seconds to qualify for all placements (summary). [1][2]
- LinkedIn videos of 20 seconds or less loop and replay (summary). [1]
- Secondary: videos of 15 seconds or less cost 54% less per completed view than 16 to 30 second ones from the same advertiser (Kiin). [14]
- Wistia 2025 (14 million videos, 100,000 businesses, 2024 data): under 1 minute averages 50% engagement, 1 to 3 minutes 46%, 3 to 5 minutes 45% (summary). [6]
- Vidyard 2025 (943,305 videos): 65% of viewers stay to the end of videos under 1 minute, 20% for videos over 20 minutes (summary). [7]
- Skippable YouTube in-stream: viewers can skip after 5 seconds; non-skippable is 7 to 15 seconds standard, bumper up to 6 seconds (summary). [3][4]
- Website hero loops: about 8 to 15 seconds (secondary). [13]
- Implication: 30 to 60 seconds is fine for sales meetings, the website and organic posts; paid cold reach should get the 15 to 30 second and 6 second cuts.

### Hook and first seconds

- Google ABCD: Attract, Brand, Connect, Direct (named Attention, Branding, Connection, Direction in current Ads Help). [5]
- Attract: two or more shots in the first 5 seconds; faces draw attention; the first 5 seconds are the only guaranteed view on skippable ads (summary). [5]
- Brand: introduce the brand or product in the first 5 seconds; Google notes this raises recall but also skip likelihood (summary). [5]
- Google says its ABCD guidance is correlational (Kantar 2021: up to 30% short-term sales lift, 17% long-term brand contribution) (summary). [5]
- LinkedIn counts a view after 2 continuous seconds of playback (secondary). [15]
- LinkedIn's own guide says show the logo or key message within the first 10 seconds (secondary summary of LinkedIn page). [8]
- Secondary: a visible logo in the first 2 seconds gives a 17% CTR lift (LinkedIn Creative Lab, as reported by Storykit); the primary study was not read. [15]
- Secondary: agencies say the first 3 to 5 seconds decide scroll or stay, and open with the problem or the result, not a logo animation. [15]

### Muted viewing and captions

- LinkedIn feed video autoplays without sound; LinkedIn guidance says design for sound off (summary). [8]
- Secondary: almost 80% of LinkedIn users watch video ads with sound off; LinkedIn's guide suggests caption text of 4 to 7 words at a time. [15]
- LinkedIn accepts an SRT caption file with no custom font or colour (summary). [1]
- Burned-in captions are the only option that works across LinkedIn, Meta and TikTok; ship a sidecar SRT as well.
- Rule: the video must make full sense with the sound off, on-screen text carries the hook, benefits and CTA.

### Branding timing, CTA, benefit framing

- Branding: put a persistent small logo or product name watermark from the first frame, and name the product by about 5 seconds (ABCD plus LinkedIn tension, see Contradictions).
- CTA: Wistia 2025 reports that for videos under 5 minutes a CTA near the start performs well, and in videos under 60 seconds a CTA in the first quarter converts nearly 40% of viewers (summary). [6]
- CTA count: no primary source found that fixes the count; Google Direct says use specific, urgent CTAs via text card, animation or voiceover (summary). [5]
- Benefit versus feature: no primary data read; LinkedIn B2B Institute argues creative, emotional B2B ads drive more consideration than functional ones, and that only about 5% of buyers are in market (secondary, not verified at source). [15]
- Proof: no primary benchmark read on proof types; the legal section below governs what may be shown.

## 2. Teaser and cut-down practice

### Structures

- 6 second bumper (YouTube bumper, non-skippable, up to 6 seconds): one idea only, pain or result in text, product name, no CTA beyond a URL or end tag (summary of Google spec; the structure itself is practice, not Google doctrine). [3][4]
- 15 second cut: hook (0 to 3 s), product plus one-line promise (3 to 6 s), one benefit on a real screen (6 to 12 s), CTA (12 to 15 s); drop the proof beat unless it is a single number.
- 30 second cut: hook, product, two benefits, proof or skipped, CTA.
- Keep in every cut: the pain text, the product name, one real screen, one CTA.
- Cut first: second and third benefits, logos wall, transitions longer than 0.5 s, voiceover explanations.
- Evidence level: the structures are derived from platform lengths and the ABCD rules, not from a primary study of teaser anatomy.

### Aspect ratios and specs

| Placement | Ratios | Resolution | Length | File | Notes |
|---|---|---|---|---|---|
| LinkedIn video ad | 1:1, 16:9, 4:5, 9:16 | 360 to 1920 px each side; 16:9 max 1920x1080, 4:5 max 1080x1350, 9:16 max 1080x1920 | 3 s to 30 min; 15 to 30 s recommended | MP4, H.264, AAC, 75 KB to 500 MB, 30 fps recommended | 9:16 gets side borders, LinkedIn recommends 4:5; upload the file directly; captions as SRT [1][2] |
| YouTube bumper | 16:9, 9:16, 1:1 | 1920x1080 / 1080x1920 / 1080x1080 (secondary) | up to 6 s, non-skippable | uploaded to YouTube, public or unlisted | [3][4] |
| YouTube skippable in-stream | same | same | skip at 5 s; no hard max | same | Google recommends 15 s per one summary [3][4] |
| YouTube non-skippable | same | same | 7 to 15 s standard; 16 to 30 s on CTV (horizontal) | same | [4] |
| Meta Stories and Reels | 9:16 | 1080x1920 (Meta recommends 1440x2560 master) | short; point made in first seconds (secondary) | n/a | safe zone below [9] |
| Meta Feed | 4:5 | 1440x1800 recommended master (secondary) | n/a | n/a | [9] |
| TikTok | 9:16 | min 540x960; 1080x1920 usual | In-Feed auction up to 10 min; reservation 5 to 60 s, 9 to 15 s recommended (secondary) | MP4/MOV etc., 500 MB | safe zone varies, use TikTok's overlay template [10] |
| Website hero loop | 16:9 | 1280x720 is enough | 8 to 15 s loop | 1 to 3 MB desktop, under 1 MB mobile, audio stripped (secondary) | needs pause control if over 5 s, WCAG 2.2.2 [11][13] |

### Safe zones for vertical overlays

- Meta, all 9:16 Stories and Reels: keep the top 14%, bottom 35% and 6% each side free of text and logos (summary of Meta Ads Guide via third-party writeups). [9]
- At 1080x1920 that is 269 px top, 672 px bottom, 65 px sides, leaving about 950x979 px.
- Reels with disclaimers: keep the bottom 40% clear; the button column bottom-right is about 21% of width by 40% of height (summary). [9]
- TikTok publishes no single number set; measured third-party values for a 1080x1920 frame conflict (240 px top, 660 px bottom, 120 px sides, 180 px lower-right column versus 130 / 484 / 44 / 140), so use the strictest union and the official template. [10]
- Rule: design all 9:16 text inside the Meta box (top 14%, bottom 35%, sides 6%), which also covers TikTok's worst measured case except the 660 px bottom (use 35% or 36%).
- Rule: LinkedIn is better served by 4:5 or 1:1 than 9:16 because of the side borders. [1]

## 3. Hype style without flash hazards

- Pace seen in launch videos (secondary, small samples): about 1 to 3 seconds per shot, cutting on 2-beat or 4-beat phrases at 122 to 128 BPM; one sample measured about 4 cuts per 10 seconds (about 2.5 s per shot). [12]
- Text pacing: plan around 2 words per second; a tool reference uses about 3.2 words per second with a 1 second minimum hold; BBC subtitle guidance works out to a minimum of about 0.3 s per word (secondary). [12]
- Varied speed: fast beats for lists, a long hold for the one line that matters (secondary). [12]
- In a sample of 7 launch videos, 5 used smooth morphs and pans, 2 used hard kinetic cuts, so hard cuts are not required (secondary, tiny sample). [12]
- WCAG 2.3.1 (Level A): no more than 3 general flashes and 3 red flashes in any one second, or the flashing area stays under 0.006 steradians (about 341x256 px of a 1024x768 screen, so a quarter of a 10 degree field). [12a]
- General flash: a pair of opposing relative-luminance changes of 10% or more of maximum where the darker state is below 0.80.
- Red flash: saturated red transitions get a stricter test; avoid red strobing outright.
- Rule for hype style: minimum shot or beat length 0.34 s (never more than 3 changes per second) as a hard cap, with a practical floor of about 0.5 s; no full-frame white-to-black or black-to-white alternation; no saturated red flicker; no strobing flashes at all on the hook; prefer motion (scale, slide, wipe) over luminance changes.
- Test with a tool, not by eye: the Understanding page names PEAT (Windows) and techniques G15 and G19. [12a]

## 4. Partner-product promos (Microsoft)

### Names, logos, attribution

- Microsoft wordmarks (product names) may be used to truthfully describe your offering as long as users are not led to believe Microsoft is affiliated with or endorses it; logos, icons and designs need an express licence (summary of Trademark and Brand Guidelines). [16]
- Use Microsoft names less prominently than your own brand unless you have a strategic partnership agreement; use them as adjectives before a noun (summary). [16]
- Attribution (read in secondary quotation of the official page): add a footnote such as "Microsoft, [other trademarks] are trademarks of the Microsoft group of companies." [16]
- Partner-led marketing for Azure, Microsoft 365, Teams and Power Platform has separate partner-led guidelines: lead with your own brand, state partnership roles only in partner-owned channels (summary). [16][17]

### Partner badges

- The Microsoft AI Cloud Partner Program badge comes only from Partner Center Logo Builder (read). [18]
- Do not modify badge wording or proportions outside Logo Builder; no sublicensing; stop using it when qualification lapses (March 2024 badge guide, summary). [18]
- Name the designation with a solution area ("Microsoft Solutions Partner for Security"), never just "Microsoft Solutions Partner", never "MSP", and do not use Silver or Gold (summary). [18]
- Preferred placement: lower left, or top or bottom right; banner ads place the badge right of your logo with clear space (summary). [18]
- A Solutions Partner designation is not an endorsement, guarantee or proof of functionality, and Microsoft says so in its own footnote (read). [18]

### Screenshots (read directly from Microsoft's copyright permission page)

- Screenshots may be used in advertising and videos if you: do not alter them except to resize, do not use portions of screenshots, do not include them in your product UI, do not use screenshots with third-party content, and do not use screenshots with an identifiable individual. [19]
- Not allowed: boot, opening or splash screens, and screens from beta or unreleased products. [19]
- Required: the full product name and the statement "Used with permission from Microsoft." [19]
- Not allowed: implying Microsoft sponsorship, affiliation or endorsement; using product sounds, animations, logos or icons without permission. [19]
- Consequence for showhow: zooming into a region, cropping, adding highlight rings or cursors, or showing a customer's tenant data on a Microsoft UI screenshot or recording would break these terms if the page applies to a reseller video as written; a reseller agreement may override this and must be checked.
- General rule (inference, no single primary page): showing a vendor's UI in a reseller ad is allowed only with the vendor's published permission terms or a contract, with a non-affiliation line, the vendor's attribution line, and no implied endorsement; if neither exists, use your own product's UI or a licensed mock-up.

## 5. Legal basics (EU and NL), short

- Comparative advertising (Directive 2006/114/EC, Article 4): allowed only if cumulatively not misleading, compares goods meeting the same needs, objectively compares material, relevant, verifiable and representative features, does not denigrate or take unfair advantage of a competitor's marks, and avoids confusion (partly read via summary; items (g) and (h) not read). [20]
- Unfair Commercial Practices Directive 2005/29/EC (B2C), Annex I (always unfair): claiming approval or endorsement by a public or private body when you have none (point 4); falsely presenting yourself as a consumer (point 22). [21]
- B2B note: UCPD protects consumers; B2B misleading advertising falls under Directive 2006/114/EC, which Dutch law implements; the Dutch Reclame Code also applies to B2B advertising (inference, not verified in this session). [20][22]
- Dutch Reclame Code art. 8 (misleading advertising): false or ambiguous information, or omitting, hiding or delaying essential information, that can change a transaction decision is misleading; Annex 1 practices are misleading in all circumstances (summary). [22]
- Dutch Reclame Code art. 13 covers comparative advertising and closely mirrors art. 6:194a BW; claims such as "best" or "fastest" make consumers expect solid independent research (summary of a KPN/DELTA ruling). [22]
- Burden of proof sits with the advertiser for factual claims (art. 6:195 BW, summary). [22]
- Reviews: art. 8.3 sub e asks you to say whether and how reviews come from people who really bought or used the product (summary); this is about consumer reviews, not necessarily a B2B customer quote.
- Customer logos and testimonials: no EU or NL primary rule was found that states "you need the customer's permission"; the practical basis is the customer's contract, trademark and portrait or personality rights, and the endorsement point above; treat written permission as a hard requirement (recommendation, not a verified legal rule).
- Rule for showhow: every number, quote and logo carries a sourced entry (document, date, who approved) before it may appear; no source, beat skipped.

## Rules for the promo mode, ranked

1. No claim, number, quote or logo without a sourced entry and written customer or vendor permission on file; otherwise skip the beat.
2. Silent-first: the hook, promise, benefits and CTA must be fully readable with the sound off; burn in captions and ship an SRT.
3. Ship per-placement cuts, not one video: 6 s bumper, 15 s, 30 s and 60 s (hard limit 90 s); cold paid LinkedIn gets 15 to 30 s, the website hero gets an 8 to 15 s muted loop.
4. Export ratios 16:9 (1920x1080), 4:5 (1080x1350, LinkedIn and Meta feed), 1:1 (1080x1080) and 9:16 (1080x1920); all 9:16 text inside top 14%, bottom 35%, sides 6%.
5. Persistent product or company mark from the first frame and a named product by about 5 s.
6. Hype style: cap at 3 luminance changes per second, floor of about 0.5 s per cut, no red flicker, no full-frame inversion; verify with a flash tool.
7. Microsoft products: footnote "Microsoft and [products] are trademarks of the Microsoft group of companies", lead with the reseller brand, no implied endorsement, badge only from Logo Builder with the full designation name.
8. Microsoft screenshots: use whole, unaltered, resized screens only, with "Used with permission from Microsoft" and the full product name, unless a partner agreement says otherwise; no tenant or customer data on screen.
9. Hero loops longer than 5 s need a visible pause control, no audio track, under 3 MB desktop.
10. Comparative claims: only with a verifiable, representative, dated source and no competitor mark disparagement; default to none.

## Contradictions with the decided structure

- Hook first, product second versus brand early: Google ABCD and a LinkedIn Creative Lab figure (secondary) favour brand within 2 to 5 seconds; the hook at 3 seconds with the product after it risks missing the window on skippable placements; mitigation is a persistent small mark from frame 1.
- 30 to 60 second default versus platform guidance: LinkedIn recommends 15 to 30 seconds and bumpers are 6; keep 30 to 60 s only as the warm-lead, website and organic master, and make the teaser the cold-audience asset.
- One CTA at the end versus Wistia's finding that early CTAs convert (under 60 s, first quarter, nearly 40%); decided "one CTA" can still be satisfied by repeating the same CTA early as small text, but that changes the placement rule; confirm.
- "Each benefit shown on a real screen" versus Microsoft's no-crop, no-portion, no-alteration screenshot terms for Microsoft products: highlights and zooms on Microsoft UI are at risk; own-product screens (AI Workbench) are unaffected.
- Sound-on warm leads versus muted cold: not a contradiction, but the voiceover must never be the only carrier of a fact.

## Sources

| # | Source | URL | Checked | Read how |
|---|---|---|---|---|
| 1 | LinkedIn Marketing Solutions Help: Video ads advertising specifications | https://www.linkedin.com/help/lms/answer/a424737 | 2026-11-30 | summary |
| 2 | LinkedIn: Video Ads Specifications | https://business.linkedin.com/advertise/ads/sponsored-content/video-ads/specs | 2026-11-30 | summary |
| 3 | Google Ads Help: About video ad formats | https://support.google.com/google-ads/answer/2375464 | 2026-11-30 | summary |
| 4 | Google Ads Help: Video ads specs and format requirements; non-skippable in-stream | https://support.google.com/google-ads/answer/17091270 ; https://support.google.com/google-ads/answer/11462260 | 2026-11-30 | summary |
| 5 | Think with Google: ABCD playbook; Google Ads Help: About the ABCDs | https://www.thinkwithgoogle.com/_qs/documents/8472/ABCD_Complete_V7b_HR_1.pdf ; https://support.google.com/google-ads/answer/14783551 | 2026-11-30 | summary |
| 6 | Wistia: 2025 State of Video Report and optimal length guide | https://wistia.com/blog/video-marketing-statistics ; https://wistia.com/blog/optimal-video-length | 2026-11-30 | summary |
| 7 | Vidyard: Video in Business Benchmark Report 2025 | https://www.vidyard.com/business-video-benchmarks/ | 2026-11-30 | summary; full report gated |
| 8 | LinkedIn: Guide to successful video ads for B2B marketing | https://business.linkedin.com/advertise/resources/marketing-terms/video-ads | 2026-11-30 | summary |
| 9 | Meta safe zones (third-party writeups of Meta Ads Guide) | https://terrads.com/blog/meta-safe-zones-are-percentages ; https://adsuploader.com/blog/meta-ads-safe-zones | 2026-11-30 | secondary; Meta page not read |
| 10 | TikTok ad specs (third-party writeups of TikTok help) | https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs ; https://selzee.com/blog/tiktok-ad-specs | 2026-11-30 | secondary; TikTok page not read |
| 11 | motionspec: Background video and WCAG 2.2.2 | https://motionspec.dev/blog/background-video-wcag-2-2-2 | 2026-11-30 | secondary |
| 12 | Launch-video pacing teardown and kinetic type guides | https://dev.to/shipscenes/we-analyzed-720-ai-startup-launch-videos-openai-linear-cursor-raycast-here-is-the-4-beat-43c ; https://advids.co/blog/30-top-motion-graphics-launch-video-examples-to-ignite-curiosity | 2026-11-30 | secondary |
| 12a | W3C: Understanding SC 2.3.1 Three Flashes or Below Threshold | https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html | 2026-11-30 | summary |
| 13 | Hero video guides (Trove, Viget, Design TLC) | https://www.trove.ie/auto-playing-hero-videos/ ; https://www.viget.com/articles/best-practices-for-background-videos | 2026-11-30 | secondary |
| 14 | Kiin: LinkedIn video ads best practices | https://kiin.co/blog/linkedin-video-ads | 2026-11-30 | secondary |
| 15 | Storykit, Factors.ai, Ordinal, XMA on LinkedIn Creative Lab and sound-off figures | https://storykit.io/blog/linkedin-video-ads-best-practices ; https://www.factors.ai/blog/linkedin-ad-copy-best-practices | 2026-11-30 | secondary |
| 16 | Microsoft Legal: Trademark and Brand Guidelines | https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks | 2026-11-30 | summary (direct fetch returned Access Denied) |
| 17 | Microsoft: Microsoft 365 trademark guidelines FY26; partner-led marketing guidance | https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/mscle/documents/presentations/FY26_Microsoft_365_trademark_guidelines.pdf | 2026-11-30 | summary |
| 18 | Microsoft Learn: Create a partner logo (Logo Builder); Partner branding page | https://learn.microsoft.com/en-us/partner-center/benefits/mpn-logo-builder ; https://partner.microsoft.com/en-US/marketing/branding | 2026-11-30 | Learn page read; March 2024 badge guide by summary |
| 19 | Microsoft Legal: Use of Microsoft Copyrighted Content | https://www.microsoft.com/en-us/legal/intellectualproperty/copyright/permissions | 2026-11-30 | read |
| 20 | EUR-Lex: Directive 2006/114/EC misleading and comparative advertising | https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX:32006L0114 | 2026-11-30 | summary |
| 21 | EUR-Lex: Directive 2005/29/EC (UCPD), Annex I | https://eur-lex.europa.eu/LexUriServ/LexUriServ.do?uri=CELEX%3A32005L0029%3Aen%3AHTML | 2026-11-30 | summary |
| 22 | Stichting Reclame Code: Nederlandse Reclame Code (art. 8, art. 13, Bijlage 1) | https://www.reclamecode.nl/nederlandse-reclame-code/algemeen-deel/ | 2026-11-30 | summary |

## Not verified

- No primary page was read in full except Microsoft's copyright permission page and the Partner Center Logo Builder page; everything else is a search-engine summary or a third-party blog.
- Microsoft's Trademark and Brand Guidelines page returned Access Denied to a direct fetch; the footnote wording and the "less prominent than your own brand" rule come from summaries.
- The Microsoft partner co-marketing PDF (partner-led marketing) and the March 2024 badge guide were not read; the FY27 badge changes are from a third-party source and unchecked.
- Whether Microsoft's screenshot terms apply to a reseller video under an ASAPCLOUD partner agreement is unknown; ask the partner manager or legal.
- LinkedIn's 17% logo-in-2-seconds CTR lift, the 80% sound-off figure and the 54% cost-per-completed-view figure are secondary and unconfirmed at source.
- Meta Ads Guide and TikTok Ads Manager spec pages were not read; safe zones are from third-party measurements and Meta's figures may have changed.
- Meta's creative best practices for sound-off, hook timing and captions were not found at all.
- The YouTube spec numbers for resolution by ratio come from third-party summaries.
- Wistia and Vidyard engagement and completion figures are vendor platform data (self-selected customers), and their formulas differ.
- No primary evidence was found for benefit-first versus feature-first framing, the best number of CTAs, or logo and proof effectiveness in B2B video.
- No B2B-specific hype-style benchmark exists in what I read; the pacing figures are from tiny practitioner samples.
- Dutch Reclame Code article numbers for testimonials and customer logos were not located; I found no explicit permission rule for customer logos and quotes, so the permission requirement is a recommendation.
- UCPD is consumer-facing; whether the Dutch Reclame Code or Directive 2006/114/EC (B2B) governs AI Workbench ads to businesses was not confirmed.
- Nothing here is legal advice; a Dutch advertising lawyer should review comparative claims and the customer-permission template.
