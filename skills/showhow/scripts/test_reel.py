"""Self-check for the --reel gates in plan_gates.py. Run: uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_reel.py"""
from plan_gates import check_plan, parse_plan

# 120 BPM: one beat is 0.5s, so 6 beats = 3.0s and 8 beats = 4.0s.
SCENES = [("Hook", 6, "Still screen-recording every tutorial?"), ("Promise", 6, "showhow: any topic, into video"),
          ("Benefit 1", 8, "4 kinds of video"), ("Benefit 2", 8, "Every cut on the beat"), ("CTA", 8, "npx skills add showhow")]


def plan(mode="promo", reel=True, scenes=SCENES, teaser="none", poster="16.0", secs=None, tempo="120") -> str:
    body = "".join(f"### Scene {i} - {name} - {secs[i - 1] if secs else beats * 0.5:.2f}s\nSource: code\nOn screen: {text}\nBeats: {beats}\nTransition: cut\n\n"
                   for i, (name, beats, text) in enumerate(scenes, 1))
    reel_sec = f"## Reel\n- narrate: no\n- track: work/music/bed.mp3\n- tempo: {tempo}\n- offset: 3.02\n- strong-cues: 3.0, 14.0\n- poster: {poster}\n\n" if reel else ""
    return (f"# Showhow Plan: test\n\n## Mode\n{mode} - showhow\n\n## Source\ncodebase\n\n## Style\n- Preset: release\n\n"
            f"## Audio\n- tts: kokoro\n- music: bundled\n- sfx: bundled\n\n## Product\nshowhow\n\n## Proof\nnone\n\n## CTA\nnpx skills add showhow\n\n"
            f"## Teaser\n{teaser}\n\n{reel_sec}## Storyboard\n\n{body}")


def gates(text: str) -> dict:
    return {name: (ok, msg) for name, ok, msg in check_plan(parse_plan(text))}


def main() -> None:
    g = gates(plan())
    for name in ("P-shape", "P-hook", "P-time", "P-beat", "P-hold", "P-poster", "P-words"):
        assert g[name][0], (name, g[name])
    assert "P-described" not in g and "P-teaser" not in g, g.keys()  # a voiceless reel describes nothing aloud and has no teaser
    assert "18.00s" in g["P-time"][1], g["P-time"]

    # a scene whose seconds are not its beats, which also throws the next cut off the grid
    g = gates(plan(secs=[3.0, 3.3, 4.0, 4.0, 4.0]))
    assert not g["P-beat"][0] and "scene 2" in g["P-beat"][1] and "off the beat" in g["P-beat"][1], g["P-beat"]
    # too many words on a card, and a card too short to read
    long = list(SCENES)
    long[2] = ("Benefit 1", 4, "four kinds of video from one single command")
    g = gates(plan(scenes=long))
    assert not g["P-hold"][0] and "8 words" in g["P-hold"][1] and "needs" in g["P-hold"][1], g["P-hold"]
    # a poster in a scene's entrance is not settled
    g = gates(plan(poster="6.2"))
    assert not g["P-poster"][0], g["P-poster"]
    # over the reel's hard limit
    g = gates(plan(scenes=SCENES[:2] + [("Benefit 1", 30, "4 kinds of video"), ("Benefit 2", 20, "Every cut on the beat")] + SCENES[4:]))
    assert not g["P-time"][0] and "limit 30s" in g["P-time"][1], g["P-time"]
    # parse errors: a reel on a howto, a reel with a teaser, Beats without a reel, a missing key
    for text, want in ((plan(mode="howto"), "reels are for promo and update"),
                       (plan(teaser="- Hook - 3s: Still screen-recording?"), "a reel has no teaser"),
                       (plan(reel=False), "'Beats:' lines belong to a reel"),
                       (plan(tempo=""), "needs tempo")):
        g = gates(text)
        assert not g["P-parse"][0] and want in g["P-parse"][1], (want, g["P-parse"])
    # the brag words are banned in every reel
    hyped = list(SCENES)
    hyped[1] = ("Promise", 6, "showhow will elevate your videos")
    g = gates(plan(scenes=hyped))
    assert not g["P-words"][0] and "elevate" in g["P-words"][1], g["P-words"]
    print("ok")


if __name__ == "__main__":
    main()
