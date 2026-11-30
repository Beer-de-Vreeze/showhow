# Suno and ElevenLabs as opt-in audio sources for showhow

Date checked: 2026-11-30.
Scope: official terms and docs first, press only where marked (secondary).
Nothing was installed, called or paid for.
Both vendors changed terms in the last three months (Suno 2026-09-03, ElevenLabs 2026-10-09), so re-read before shipping.
This is research, not legal advice.

## Summary

| Source | Client's commercial ad? | Plan | Integration path | Biggest red flag |
|---|---|---|---|---|
| Suno music | Conditional | Pro or Premier (or Platinum), and only a file obtained through a counted download | Official Suno MCP server (OAuth, uses the user's credits); fallback: user generates on suno.com and passes the file in | No copyright guarantee, active label litigation, Suno may use submissions for training, enterprise users must contact sales |
| ElevenLabs voice (TTS, own-voice clone) | Yes | Any paid plan | Python SDK (`pip install elevenlabs`), key in `ELEVENLABS_API_KEY` | Script goes to a third party; zero retention is Enterprise only; clones need the speaker's explicit consent |
| ElevenLabs music | Conditional | Starter+ for API; Scale or Business for a company; Enterprise Music for film, TV, radio | `elevenlabs.music.compose(...)` or the CLI, `force_instrumental=True` | No TV or radio below Enterprise Music; "Individual Use Only" on Starter to Pro; free plan needs attribution and has no downloads |
| ElevenLabs sound effects | Yes (paid) | Any paid plan | `POST /v1/sound-generation`, model `eleven_text_to_sound_v3` | No per-plan SFX terms page found, only the general paid-versus-free split; v2 model removed 2027-03-01 |

Free default stays exactly as today: Kokoro voice, bundled and Incompetech music, Kenney SFX.
None of the paid sources should ever run without the user asking for it by name.

## 1. Suno

### Is there an official API?

- There is no public self-serve REST API or developer console.
  Press and vendor pages (secondary) say Suno only has an invite-only partner program; no pricing or docs are published.
- There is an official Suno MCP server at `https://api.suno.com/mcp`, documented by Suno itself.
  Sign-in is OAuth in the browser, there is no API key, songs use the user's own credits and land in the user's library [S1][S2].
- Claude Code setup: `claude mcp add --transport http suno https://api.suno.com/mcp`, then `/mcp` in a session to sign in [S1][S2].
- The MCP server is the realistic automated path, and it is first-party.
- Third-party "Suno API" wrappers (sunoapi.org, Kie.ai and similar) are not affiliated with Suno.
  Suno's terms forbid obtaining Output by any channel other than a Suno download channel, and name recording and stream ripping as prohibited [S3].
  Do not use wrappers.

### Terms that matter (Terms of Service, effective 2026-09-03) [S3]

| Topic | What the terms say |
|---|---|
| Free or Basic | Output may be used only for lawful, personal, non-commercial purposes. The pricing page lists "no commercial rights" for Free [S4]. |
| Pro and Premier | Suno assigns Output it owns to the user, subject to the Terms. Suno gives no warranty that any copyright vests in an Output [S3]. |
| Commercial use | Allowed only for Output the user obtained as a permitted Download, within the plan's monthly download allocation. Output not downloaded through an approved channel may not be exploited commercially [S3]. |
| Permanence | Commercial rights in a Download are perpetual and survive cancellation or exhausted allotments [S3]. |
| Watermark | The user must not remove or circumvent any fingerprint, watermark or metadata Suno adds. Suno may add one that records tier and download status [S3]. |
| Attribution | The Terms contain no credit requirement for the user. Suno may publicly say an Output was generated via Suno [S3]. |
| Enterprise | "If you are an enterprise user, you must contact sales" [S3]. Whether an agency or consultancy counts is not defined. |
| Training and privacy | The user grants Suno rights to use Submissions to create Output and to train and improve the Service [S3]. For an instrumental the Submission is a style prompt, so keep client names and confidential copy out of it. |
| Plans (pricing page) | Pro: 2,500 song credits and 20 downloads a month. Premier: 10,000 credits and 60 downloads. Platinum: 120 downloads. Free: no monthly downloads, no commercial rights [S4]. |

Press reports (secondary) add:

- Download caps took effect 2026-09-03: Free 7 lifetime (non-commercial), Pro 20, Premier 60 a month [S5][S6].
- Suno settled with Warner Music Group in November 2025 and launched licensed v6, v6-wild and v6-mini on 2026-09-09; older models were retired [S5][S6].
- Universal and Sony are still in litigation, with a second suit filed 2026-09-18 aimed at v6; GEMA won a first-instance case in Munich in July 2026 [S5].
- "Licensed" is not absolute: Suno said v6 mixes licensed partner data with user data [S5].

I read the Terms text directly; the litigation and caps detail comes from press and was not checked against court filings.

### Instrumental, length, stems

Taken from the bitwize repo's mapping of the official MCP tools (see section 5), not from a Suno spec page; treat as secondary until tested:

- `audio-create` has an `instrumental` argument, a `duration` in seconds (15 to 360, a hard cap) and a `negative_style` argument [R1].
- One call makes two songs and costs 10 song credits; stems cost 10 credits (vocals plus instrumental) or 50 (twelve stems) [R1].
- The first download of a song costs one download credit; later downloads of the same song are free [R1].
- WAV is 16-bit 48 kHz stereo; MP3 is about 184 kbps; links last one hour [R1].
- Stem separation is a Pro-and-up feature on the pricing page [S4].

### Realistic opt-in flow

1. The user says "use Suno" and confirms they have a Pro, Premier or Platinum account.
2. Preferred: Suno MCP connected.
   The skill builds an instrumental prompt, shows credit cost, waits for a go-ahead, generates two takes, and the user listens in the browser (free) and picks one.
3. Fallback with no MCP: the skill writes the style prompt and the exact settings (instrumental on, length), the user generates on suno.com, downloads via Suno's own button, and passes the file path in.
4. Either way the skill never downloads without the user's yes, because each first download spends a counted credit.

## 2. ElevenLabs

### Text to speech

| Item | Finding |
|---|---|
| Models | Eleven v4 (highest quality, 90+ languages, 100,000 character limit), v4 Turbo (about 100 ms median latency), v3 (70+ languages, 5,000 limit), Multilingual v2 (29 languages, 10,000 limit, most stable for long form), Flash v2.5 (32 languages, 40,000 limit, about 75 to 100 ms) [E1][E2]. |
| Price | API: $0.08 per 1K characters for v4, v3 and Multilingual v2; $0.04 for v4 Turbo and Flash/Turbo [E3]. A 60 second narration is about 900 characters, so roughly $0.04 to $0.08. Self-serve plans deduct credits at a plan-specific rate [E3]. |
| Latency | Medians are for real-time use and exclude network time [E2]. For rendering a video, latency does not matter; Multilingual v2 or v4 is the quality pick. |
| Word timestamps | `POST /v1/text-to-speech/{voice_id}/with-timestamps` returns `alignment` with `characters`, `character_start_times_seconds` and `character_end_times_seconds`, plus the same for the normalized text [E4]. These are character level, not word level, so words must be rebuilt by splitting on whitespace. |
| Pronunciation | Pronunciation dictionaries exist (alias and phoneme rules); not re-read this session. |
| Dutch and German | Covered by v4, v3, Multilingual v2 and Flash v2.5 language lists [E1][E2]. This closes the gap the voice research found for Kokoro. |

#### Cloning and consent

- Instant Voice Cloning works from under two minutes of audio on most plans; Professional Voice Cloning needs Creator or above and uses voice-captcha to verify the voice is the speaker's own [E5].
- The Prohibited Use Policy bans cloning or impersonating any living person without their explicit and informed consent [E6].
- Showhow rule if offered: only the user's own voice or a person who gave written consent, consent note saved in `work/`, never a public figure, and an AI-voice disclosure in the video description.
- Voice Library voices carry their own addendum; the addendum URL I tried returned 404, so use premade or own-cloned voices unless the user has checked it.

#### Ownership, commercial use, retention

- Terms of Service (updated 2026-10-09): Free Users may use the Services only for non-commercial purposes; Paid Users may use them commercially; the user retains rights in Output [E7].
- The user grants ElevenLabs a license to use Content to provide and improve the Services; training use can be opted out in the account "Data use" menu [E7].
- Zero Retention Mode is an Enterprise-only feature, enabled per request with `enable_logging=false`, and covers `/v1/text-to-speech/`, `/v1/sound-generation` and most music endpoints (not upload or finetunes) [E8].
- Zero retention may be refused if ElevenLabs flags a use case as high risk [E8].
- Without Enterprise, assume the script and the audio are retained.

### Music

| Item | Finding |
|---|---|
| Models | `music_v2_5` (best), `music_v2`; `music_v1` is deprecated and removed 2027-01-31 [E9]. Always set `model_id` explicitly. |
| API | `elevenlabs.music.compose(prompt=..., music_length_ms=..., model_id="music_v2_5", force_instrumental=True)`; CLI `elevenlabs music compose --music-length-ms ... --model-id music_v2_5` [E10][E11]. |
| Length | API reference allows 3,000 to 600,000 ms [E11]; the capability page says 3 seconds to 5 minutes [E9]. Assume 5 minutes. |
| Stems | `POST /v1/music/stem-separation` exists [E12]. |
| Price | $0.15 per minute via the API [E3]. |
| Output | MP3 44.1 kHz 128 to 192 kbps or WAV; lossless WAV or 192 kbps only on Pro and above [E9][E13]. |
| Provenance | `sign_with_c2pa` option for MP3 [E11]. ElevenLabs may mark Output as AI-generated and the Prohibited Use Policy bans removing watermarks or provenance signals to disguise AI origin [E6][E13]. |
| Prompts | Prompts must not contain artist, songwriter, song, album, publisher or label names, or distinctive lyrics from a song [E13]. |

Music Commercial Rights Table (Exhibit A, Music Terms updated 2026-10-09) [E13]:

| Plan | Eligibility | Downloads per month | Streaming distribution | Attribution | API |
|---|---|---|---|---|---|
| Free | Individual use only | Not permitted | Prohibited | Required ("denote Eleven Music") | No |
| Starter | Individual use only | 30 min | Prohibited | None | Yes |
| Creator | Individual use only | 250 min | Permitted | None | Yes |
| Pro | Individual use only | 500 min | Permitted | None | Yes |
| Scale | Individuals, or entities under 10 employees | 1,500 min | Permitted | None | Yes |
| Business | Individuals, or entities under 50 employees | 4,000 min | Permitted | None | Yes |
| Enterprise Music Lite | None | Custom | Permitted | None | Yes |
| Enterprise Music | None | Custom | Permitted | None | Yes |

- Media rights on every plan except Enterprise Music: all online and offline commercial use except film, TV, radio and Studio Games.
  Enterprise Music has no exclusion [E13].
- Reading it for a client ad: an online or social ad is covered; a TV or radio ad needs Enterprise Music; an organisation of 50 or more employees needs an Enterprise plan; plans up to Pro are labelled individual use only, which an agency or employer deliverable may not satisfy.
- Music Library creation and model resale are prohibited on all non-custom plans [E13].
- Output stays attached to the plan in force when it was created [E13].

### Sound effects

- `POST /v1/sound-generation`; models `eleven_text_to_sound_v3` (new) and `eleven_text_to_sound_v2`, which is removed 2027-03-01 [E14].
- Duration 0.1 to 30 seconds, 40 credits per second when a duration is set, optional seamless looping, prompt influence control [E14].
- API price $0.12 per minute; the pricing page calls the output royalty-free [E3].
- No per-plan SFX rights table was found; the only rule I found is the Terms of Service split: free is non-commercial, paid may be commercial [E7].
- Covered by Zero Retention Mode for Enterprise [E8].

### SDK, CLI and key on Windows

- Official Python (`pip install elevenlabs`) and Node (`npm install @elevenlabs/elevenlabs-js`) libraries [E15].
- The CLI installs with Scoop on Windows (`scoop install elevenlabs`) and Homebrew on macOS [E15][E16].
- `elevenlabs auth login` opens a browser and stores the key in the OS keyring; for unattended use set `ELEVENLABS_API_KEY` in the environment [E16][E17].
- The SDK reads the same key from `ELEVENLABS_API_KEY` in the quickstart [E17].
- The CLI documentation I read centres on agents; that it has a `tts` or `sound-generation` command is not confirmed, only `music compose` is shown [E10].
- Use the Python SDK from a new optional `uv` dependency group in `skills/showhow/scripts`, so the default install stays free of it.

### Languages (videos in every language, Dutch first)

Kokoro, the current free default via `npx hyperframes tts`, has no Dutch.

| Engine | Languages | Dutch | Word timing per language |
|---|---|---|---|
| Kokoro-82M (default) | The official repo lists `lang_code` values for American and British English, Spanish, French, Hindi, Italian, Japanese, Brazilian Portuguese and Mandarin only [K1]. The voices page has sections for exactly those nine [K2]. No German. | Missing. No Dutch `lang_code` and no Dutch voice. | Not applicable; Kokoro gives audio only, so timing comes from whisper-cli. |
| ElevenLabs Multilingual v2 | 29 languages including Dutch, German, French, Spanish, Italian, Portuguese, Polish, Swedish, Danish and Ukrainian [E2]. | Listed. | Same alignment endpoint as every model [E4]. |
| ElevenLabs Flash v2.5 and Turbo v2.5 | 32 languages including `nl` [E2]. | Listed (`nl`). | Same. |
| ElevenLabs v3 and v4 families | v3: 70+ languages; v4: 90+ languages [E1][E2]. | Dutch is within the families' language lists, which I did not check line by line. | Same. |

- Pass `language_code="nl"` to enforce the language and its text normalization; the API ignores it for models that do not support the code [E4].
- Dutch quality: ElevenLabs lists Dutch but I found no official per-language quality score, so a listening test is needed; the earlier voice research already named hosted ElevenLabs as the safe Dutch fallback.
- Timestamps per language: the alignment response has no language switch and no per-language limitation in the docs I read, so I expect character timings for Dutch like any other language; confirm with one Dutch clip.
- whisper-cli (whisper.cpp) handles Dutch only with a multilingual model, not a `.en` model such as `base.en` that its README uses in examples [W1].
  The Dutch code `nl` is in whisper.cpp's language table [W2], and OpenAI Whisper itself is a multilingual model [W3].
  Which model file `scripts/install.ps1` downloads, and whether showhow passes `-l nl`, were not checked; if it ships an `.en` model, Dutch captions need a multilingual one.
- Dutch with no paid service: the earlier research found Chatterbox Multilingual (MIT, unmaintained) as the only permissive local option, plus Piper nl voices; see `docs/research/voice-and-audio.md`.
- Suno and ElevenLabs Music are instrumental beds here, so language does not matter for them.

## 3. How it plugs into showhow

Principles: opt-in by explicit user ask, never default, one flag per source, and a hard stop if the key or plan check fails.
Suggested flags: `--voice elevenlabs`, `--music suno` or `--music elevenlabs`, `--sfx elevenlabs`.

| Stage | Free default today | With opt-in | Notes |
|---|---|---|---|
| Narration | `npx hyperframes tts`, Kokoro | ElevenLabs TTS, one clip per scene, saved as WAV | Convert with ffmpeg so the rest of the chain (one clip per scene, own track) is unchanged. Re-measure loudness per clip. |
| Caption timing | whisper-cli word times from the audio | Use `with-timestamps` alignment, rebuild words by whitespace split | Keeps captions exact to the script. Fall back to whisper-cli if `alignment` is null. Keep whisper only for the mispronunciation check. |
| Music | Bundled, then Incompetech | Suno (instrumental) or ElevenLabs Music (`force_instrumental`) | Place the file in `assets/music/` and run `analyze_music_cues.py` like any custom track. |
| SFX | Bundled Kenney CC0 | ElevenLabs SFX for a sound the library lacks | Treat like the fetched-SFX rule: single accent, 0.35 or lower, listen first. Save to `assets/sfx/fetched/`. |

### Keeping the bed 20 dB under the voice

The existing rule already works for any source, because it is measured, not assumed.

1. Measure a voice clip and the music with `ffmpeg -i <file> -af ebur128 -f null -`, last `I:` value.
2. Compute the bed volume as `10 ^ ((voice - music - 20) / 20)`.
3. Generated tracks are often mastered louder than the Kokoro clips (about -22 LUFS); expect a small volume factor, so do not reuse 0.035 blindly.
4. Prefer `instrumental` and a sparse prompt ("minimal, no lead melody, no vocals") so the bed does not compete with speech.
5. ElevenLabs voice loudness is not known to me; measure it, do not copy the Kokoro figure.

### credits.txt and sources.md

Write the line to `work/sources.md` always, and to `credits.txt` where the vendor requires it.

| Source | credits.txt | work/sources.md |
|---|---|---|
| Suno | No credit required by the Terms. Optional line: `Music: generated with Suno (Pro plan), instrumental` | Model (v6 and so on), date, plan, download id or file hash, "permitted Download" noted, prompt used |
| ElevenLabs music, Free plan | Required: denote Eleven Music, for example `Music: created in collaboration with ElevenLabs` | Plan, model id, date, prompt |
| ElevenLabs music, paid | None required | Plan, model id, date, prompt, exclusion check (no TV or radio) |
| ElevenLabs voice | None required | Plan, model id, voice id, whether it is a clone and the consent note path |
| ElevenLabs SFX | None required | Plan, model id, prompt |

Add an AI-disclosure line in the video description for any synthetic voice or generated music.
Do not strip C2PA or watermarks.

### What must stay the free default

- Kokoro voice, bundled and Incompetech music, Kenney SFX, whisper alignment.
- No paid source runs when the user did not name it, and no key is ever written into the repo (read from the environment only).
- When a paid source fails (no key, wrong plan, quota, rejected prompt), say so and fall back to the free default rather than blocking the render.

## 4. Risks for a client's commercial ad

| Risk | Detail | Mitigation |
|---|---|---|
| Plan mismatch | Suno needs Pro or above; ElevenLabs Music needs Starter+ for API and a company-size match; free plans of both are non-commercial | Ask which plan, record it, block on Free |
| Media exclusions | ElevenLabs Music excludes film, TV, radio below Enterprise Music | Ask the placement; online only unless Enterprise |
| Eligibility labels | "Individual Use Only" on Starter to Pro; under 10 or 50 employees on Scale and Business; Suno enterprise-contact clause | Get the client or employer's licence owner to confirm in writing |
| No copyright guarantee | Suno disclaims that copyright vests; a client cannot count on exclusivity or a registered copyright | Say so in the delivery notes; avoid for brand-defining sonic logos |
| Litigation | Suno still faces Universal and Sony suits and a GEMA ruling (secondary) | Treat Suno as higher risk than ElevenLabs Music, which was built with label and publisher agreements per ElevenLabs |
| Lookalike output | A generated track can resemble existing music; the user must clear it | Do not name artists in prompts (ElevenLabs forbids it; Suno blocklists); listen before use |
| Privacy | Suno trains on Submissions; ElevenLabs retains content unless Enterprise Zero Retention; both are third parties | Never put client names, unreleased copy or personal data in prompts; for confidential scripts keep Kokoro |
| Voice clone | Consent, impersonation and disclosure duties | Own voice or written consent only; no public figures |
| Cost surprises | Suno 10 credits per generation (two songs), plus a counted download per released track; ElevenLabs about $0.04 to $0.08 per narrated minute, $0.15 per music minute, $0.12 per SFX minute | Show cost estimate and wait for yes before any paid call |
| Deprecations | ElevenLabs `music_v1` removed 2027-01-31, SFX v2 removed 2027-03-01; Suno retired old models on 2026-09-09 | Pin model ids explicitly and re-check at each release |
| Terms drift | Both vendors changed terms in the last three months | Store the plan and terms date in `work/sources.md` per video |

## 5. The bitwize claude-ai-music-skills repo

Repo: https://github.com/bitwize-music-studio/claude-ai-music-skills (read 2026-11-30).

What it is:

- A Claude Code plugin for album production on Suno: concept, lyrics, Suno prompts, mastering and release prep, with 63 skills and a Python MCP server [R1][R2].
- License: `LICENSE` is CC0 1.0 Universal, so ideas and text can be borrowed freely [R3].
- Platforms: macOS, Linux, WSL2 and native Windows, tested in CI per the README [R2].

How it drives Suno:

- Primary path: Suno's official MCP server (`claude mcp add --transport http suno https://api.suno.com/mcp`) [R1][R4].
- Fallback path: a clipboard flow where the plugin writes the prompt and the user pastes it into suno.com [R2][R4].
- It explicitly refuses third-party wrapper APIs, even opt-in and disabled by default, on licensing and chain-of-rights grounds [R4].
- It states "no official public API" and treats the MCP server as the sanctioned route [R4].

What showhow's Suno path should borrow:

1. Preflight: find the tools `audio-create`, `audio-wait` and `account-usage` by name rather than assuming a server prefix, read `account-usage` (plan, allowed models, credits), and trust the live tool definitions over any doc [R1].
2. Cost gate: show credit cost, wait for a go-ahead, pass an `idempotency_key` on retries so a timeout cannot charge twice [R1].
3. Prompt structure: use Custom Mode with instrumental on, a short style prompt, and a `negative_style` list; set Variety to Off so Suno does not rewrite the style [R1][R5].
4. Length: pass `duration` in seconds (15 to 360), and state tempo and density in the prompt because Auto length tends to run slower, sparser and longer [R1][R6].
5. Model choice: v6 for finished work; v6-mini is the only free model and its downloads are trial-only and non-commercial [R6].
6. Instrumental caveat: tags-only lyrics were accepted but not sung, so send no lyrics at all for a bed [R1].
7. Downloads: `audio-download` answers `requires_credit` until confirmed; browser listening is free, terminal playback costs a download credit [R1].
8. Human gate: no take is used until the user has listened; the plugin automates around the choice, not instead of it [R4].
9. Licensing note: "confirm your subscription grants commercial use before you release" and never go through a wrapper [R4].
10. Suno Sounds (`sounds-create`, about 20 second effects, Pro and up per the repo) is a possible SFX route; I did not verify it against Suno docs [R7].

Caveats:

- Its "measured" figures come from the repo author's own Premier account and are not independently verified.
- It is aimed at songs with vocals; showhow needs only an instrumental bed, so most of its lyric, pronunciation and album tooling is irrelevant.
- It adds a Python MCP server and database tooling; showhow should copy the preflight and cost-gate pattern, not the plugin.
- I read the README, FAQ, `reference/suno/mcp-api-mapping.md`, parts of `models.md` and the first lines of the `sound-effects` and `instrumental-tags` files; I did not read the `generate` skill body.

## 6. Recommendation

1. Add ElevenLabs voice and SFX first: lowest legal friction (paid plan equals commercial use), one SDK, character-level timing for captions, Dutch and German coverage.
2. Add ElevenLabs Music second, behind a plan and placement check (company size, no TV or radio).
3. Add Suno last and only through the official MCP server or a user-supplied downloaded file; show the no-copyright-guarantee and litigation notice and require a Pro, Premier or Platinum confirmation.
4. Keep every paid path behind an explicit flag, a cost estimate and a recorded plan, and fall back to the free default on any failure.
5. For a client who needs confidentiality, a clone, or TV and radio use, stop and ask the client's licence owner or use Enterprise.

## Sources

All read 2026-11-30 unless noted.
(secondary) means press, blog or a third party, not the vendor.
The WebFetch tool was unavailable this session, so pages were read with curl and text extraction.

| ID | Source | URL | Date checked |
|---|---|---|---|
| S1 | Suno MCP page | https://suno.com/mcp | 2026-11-30 |
| S2 | Suno help: connect Suno MCP (edited 2026-11-25) | https://help.suno.com/en/articles/14551425 | 2026-11-30 |
| S3 | Suno Terms of Service (effective 2026-09-03) | https://suno.com/terms | 2026-11-30 |
| S4 | Suno pricing | https://suno.com/pricing | 2026-11-30 |
| S5 | Press summary of Warner deal, v6, caps, litigation (secondary) | https://www.musicbusinessworldwide.com/suno-v6-ai-music-models-launch-in-partnership-with-wmg-bmg-and-believe/ and https://mubert.com/blog/suno-commercial-use-plans-downloads | 2026-11-30 |
| S6 | Press summary of licensed models and download caps (secondary) | https://undetectr.com/blog/suno-licensed-models-2026 | 2026-11-30 |
| E1 | ElevenLabs text to speech overview | https://elevenlabs.io/docs/overview/capabilities/text-to-speech | 2026-11-30 |
| E2 | ElevenLabs models | https://elevenlabs.io/docs/overview/models | 2026-11-30 |
| E3 | ElevenLabs API pricing | https://elevenlabs.io/pricing/api | 2026-11-30 |
| E4 | TTS with timestamps API reference | https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps | 2026-11-30 |
| E5 | ElevenLabs voices (cloning) | https://elevenlabs.io/docs/overview/capabilities/voices | 2026-11-30 |
| E6 | ElevenLabs Prohibited Use Policy | https://elevenlabs.io/use-policy | 2026-11-30 |
| E7 | ElevenLabs Terms of Service (updated 2026-10-09) | https://elevenlabs.io/terms-of-use | 2026-11-30 |
| E8 | Zero Retention Mode | https://elevenlabs.io/docs/eleven-api/resources/zero-retention-mode | 2026-11-30 |
| E9 | Eleven Music overview | https://elevenlabs.io/docs/overview/capabilities/music | 2026-11-30 |
| E10 | Music quickstart (SDK and CLI) | https://elevenlabs.io/docs/eleven-api/guides/cookbooks/music | 2026-11-30 |
| E11 | Music compose API reference | https://elevenlabs.io/docs/api-reference/music/compose | 2026-11-30 |
| E12 | Music stem separation API reference | https://elevenlabs.io/docs/api-reference/music/separate-stems | 2026-11-30 |
| E13 | ElevenLabs Music Terms and commercial rights by plan (updated 2026-10-09) | https://elevenlabs.io/music-terms | 2026-11-30 |
| E14 | Sound effects overview | https://elevenlabs.io/docs/overview/capabilities/sound-effects | 2026-11-30 |
| E15 | Libraries and SDKs | https://elevenlabs.io/docs/eleven-api/resources/libraries | 2026-11-30 |
| E16 | ElevenLabs CLI | https://elevenlabs.io/docs/eleven-agents/operate/cli | 2026-11-30 |
| E17 | ElevenAPI quickstart | https://elevenlabs.io/docs/eleven-api/quickstart | 2026-11-30 |
| K1 | Kokoro repo README (`lang_code` list) | https://github.com/hexgrad/kokoro | 2026-11-30 |
| K2 | Kokoro-82M VOICES.md (voice sections) | https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md | 2026-11-30 |
| W1 | whisper.cpp README (`.en` model examples) | https://github.com/ggml-org/whisper.cpp | 2026-11-30 |
| W2 | whisper.cpp language table (`nl`) | https://github.com/ggml-org/whisper.cpp/blob/master/src/whisper.cpp | 2026-11-30 |
| W3 | OpenAI Whisper README (multilingual models) | https://github.com/openai/whisper | 2026-11-30 |
| R1 | bitwize `reference/suno/mcp-api-mapping.md` | https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/reference/suno/mcp-api-mapping.md | 2026-11-30 |
| R2 | bitwize README | https://github.com/bitwize-music-studio/claude-ai-music-skills | 2026-11-30 |
| R3 | bitwize LICENSE (CC0 1.0) | https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/LICENSE | 2026-11-30 |
| R4 | bitwize FAQ | https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/FAQ.md | 2026-11-30 |
| R5 | bitwize `reference/suno/instrumental-tags.md` | https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/reference/suno/instrumental-tags.md | 2026-11-30 |
| R6 | bitwize `reference/suno/models.md` | https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/reference/suno/models.md | 2026-11-30 |
| R7 | bitwize `skills/sound-effects/SKILL.md` | https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/skills/sound-effects/SKILL.md | 2026-11-30 |

## What I did not verify

- Any live API call, key, plan check or generation; nothing was run against Suno or ElevenLabs.
- Suno's MCP tool arguments, credit costs and duration limits from Suno itself; they come from the bitwize repo's measurements on a Premier account.
- Suno litigation status, download caps and licensed-model claims against primary sources; press only.
- Whether an agency or consultancy counts as an "enterprise user" under Suno's terms, and whether "Individual Use Only" on ElevenLabs Starter to Pro excludes work delivered to a client.
- ElevenLabs Voice Library Addendum (404), Service-Specific Terms per-product rights for TTS and SFX, and whether free-plan TTS output needs attribution.
- ElevenLabs pronunciation dictionary behaviour, v4 word-level alignment (only character-level seen), and whether the SDK method is `convert_with_timestamps`.
- Whether the ElevenLabs CLI has TTS or SFX commands on Windows (only `music compose` shown).
- Dutch voice quality and Dutch alignment accuracy on ElevenLabs, whether v3 and v4 language lists name Dutch explicitly, and which whisper model `install.ps1` fetches.
- Real loudness of ElevenLabs voice and generated music against the 20 dB rule; measure on a sample.
- Music length cap: API reference says 10 minutes, capability page says 5 minutes.
- Suno Sounds (SFX) availability and terms, and Suno stems licensing.
- The `generate` skill body and most of the bitwize `reference/suno` files.
