"""Builds index.html: a short "one word" training film, cut to the reference reel's own hits.

Structure (from the reference): a slow detail shot, a fast montage that mixes colour and
black-and-white, one lowercase word with a period, a one-frame negative flash, then a long
calm hold. Run: python3 build.py
"""

import json

TOTAL = 14.13
WORD = "discipline."
WORD_IN, WORD_OUT = 7.35, 8.8
NEG = (8.56, 8.8)

# (plate, start, end, media-start, rate or rate-lane)
SHOTS = [
    ("p_walk", 0.0, 1.6, 0.6, 0.7),  # detail: boxing shoes stepping in, slow
    ("p_box3", 1.6, 1.97, 1.75, 1.0),  # punch lands on the bag
    ("p_dips2", 1.97, 2.27, 1.0, 1.0),
    ("p_box1", 2.27, 2.5, 2.1, 1.0),  # second hit
    ("p_pull_bw", 2.5, 3.13, 0.7, 1.0),
    ("p_squat_bw", 3.13, 3.93, 1.6, 1.0),  # out of the hole
    ("p_box2", 3.93, 4.17, 3.45, 1.0),
    ("p_dips", 4.17, 5.4, 0.8, 0.9),  # one full dip
    ("p_snatch", 5.4, 5.73, 0.3, 1.0),  # at the bar
    ("p_box2", 5.73, 6.13, 6.15, 1.0),
    ("p_pull_bw", 6.13, 6.37, 3.2, 1.0),
    ("p_dips2_bw", 6.37, 7.13, 3.0, 1.0),
    ("p_snatch", 7.13, 8.56, 2.15, 0.7),  # the pull, slowed
    ("p_snatch_neg", 8.56, 8.8, 0.2, 0.6),  # negative flash
    ("p_snatch", 8.8, TOTAL, 3.45, [(0, 0.45), (1.0, 0.45), (1.4, 0.3), (TOTAL - 8.8, 0.3)]),  # the catch, held
]
PUNCH_INS = []  # replaced by velocity-matched seams (motion doctrine)
COLOR_NOTE = {"p_pull_bw", "p_squat_bw", "p_dips2_bw", "p_snatch_neg"}

vids = []
js = ['gsap.set(".cam", { scale: 1, x: 0, y: 0 });']
for i, (plate, a, b, ms, rate) in enumerate(SHOTS):
    dur = round(b - a, 3)
    if isinstance(rate, list):
        rate_attr = "data-automation='" + json.dumps(
            {"version": 1, "lanes": [{"target": "rate", "points": [{"t": round(t, 3), "v": v} for t, v in rate]}]}
        ) + "'"
    else:
        rate_attr = f'data-playback-rate="{rate}"'
    vids.append(
        f"""      <div class="cam" id="cam{i}" style="z-index: {i + 1}">
        <video id="s{i}" class="clip" src="assets/plates/{plate}.mp4" data-start="{a}" data-duration="{dur}"
          data-media-start="{ms}" data-track-index="0" {rate_attr} muted playsinline></video>
      </div>"""
    )
    if i in PUNCH_INS:
        js.append(f'tl.fromTo("#cam{i}", {{ scale: 1.14 }}, {{ scale: 1.0, duration: {min(0.3, dur)}, ease: "expo.out" }}, {a});')

# ---- seams: motion doctrine. The current is LEFT; the payoff (8.8) is an inverse zoom (arrival).
# Every wrapper sits overscaled so a partial x-travel never shows an edge.
TRAVEL = 110  # px, ~10% of the frame width: partial travel
BASE = 1.22  # covers +-119 px of x travel at 1080 wide
cuts = [b for (_, _, b, _, _) in SHOTS[:-1]]
lens = [b - a for (_, a, b, _, _) in SHOTS]
ledger = {"fps": 30, "seams": []}
js += [f'gsap.set(".cam", {{ scale: {BASE} }});', 'gsap.set("#cam13", { scale: 1.34 });']
for k, t in enumerate(cuts):
    out, inn = k, k + 1
    d = round(min(0.3, 0.48 * lens[out], 0.48 * lens[inn]), 3)
    if abs(t - 8.8) < 0.02:  # payoff: inverse zoom-through, everything shrinks
        js.append(f'tl.fromTo("#cam{out}", {{ scale: 1.34 }}, {{ scale: {BASE}, duration: {d}, ease: "power4.in", immediateRender: false }}, {round(t - d, 3)});')
        js.append(f'tl.fromTo("#cam{inn}", {{ scale: 1.46 }}, {{ scale: 1.34, duration: {d}, ease: "power4.out", immediateRender: false }}, {t});')
        ledger["seams"].append({"id": f"s{out}->s{inn} arrival", "cut": t, "technique": "inverse zoom-through",
            "exit": {"selector": f"#s{out}", "axis": "z", "dir": -1}, "entry": {"selector": f"#s{inn}", "axis": "z", "dir": -1}})
        continue
    js.append(f'tl.fromTo("#cam{out}", {{ x: 0 }}, {{ x: -{TRAVEL}, duration: {d}, ease: "power4.in", immediateRender: false }}, {round(t - d, 3)});')
    js.append(f'tl.fromTo("#cam{inn}", {{ x: {TRAVEL} }}, {{ x: 0, duration: {d}, ease: "power4.out", immediateRender: false }}, {t});')
    ledger["seams"].append({"id": f"s{out}->s{inn}", "cut": t, "technique": "cut-the-curve LEFT",
        "exit": {"selector": f"#s{out}", "axis": "x", "dir": -1}, "entry": {"selector": f"#s{inn}", "axis": "x", "dir": -1}})
open("ledger.json", "w").write(json.dumps(ledger, indent=2))

# camera with intent inside the long shots (never fighting the seam axis)
js += [
    f'tl.fromTo("#cam0", {{ scale: {BASE} }}, {{ scale: 1.3, duration: 1.3, ease: "none", immediateRender: false }}, 0);',
    f'tl.fromTo("#cam7", {{ scale: {BASE} }}, {{ scale: 1.3, duration: 0.7, ease: "power1.inOut", immediateRender: false }}, 4.47);',
    f'tl.fromTo("#cam12", {{ scale: {BASE} }}, {{ scale: 1.3, duration: 1.1, ease: "power1.in", immediateRender: false }}, 7.43);',
    'gsap.set("#cam14", { transformOrigin: "50% 8%" });',
    # the arrival keeps shrinking after the seam (same Z sign), settling over the held catch
    f'tl.fromTo("#cam14", {{ scale: 1.34 }}, {{ scale: 1.08, duration: {round(TOTAL - 8.915, 3)}, ease: "power2.out", immediateRender: false }}, 8.915);',
    # the word: blurs in, sits still, turns to ink on the negative frame, cut away with the shot
    f'tl.fromTo("#word span", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "power2.out" }}, {WORD_IN});',
    f'tl.set("#word", {{ color: "#0a0a0a", textShadow: "none" }}, {NEG[0]});',
    f'tl.set("#word", {{ color: "#ffffff", textShadow: "0 2px 24px rgba(0,0,0,0.45)" }}, {NEG[1]});',
    f'tl.to("#fade", {{ opacity: 1, duration: 0.45, ease: "power2.in" }}, {round(TOTAL - 0.45, 3)});',
]

html = f"""<!doctype html>
<html lang="en" data-composition-variables='[{{"id":"word","type":"string","label":"Word","default":"{WORD}"}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #050505; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #050505; }}
      .cam {{ position: absolute; inset: 0; overflow: hidden; }}
      .cam video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      .bar {{ position: absolute; left: 0; width: 1080px; height: 150px; background: #000; z-index: 40; }}
      #barTop {{ top: 0; }}
      #barBot {{ bottom: 0; }}
      #fade {{ position: absolute; inset: 0; background: #000; opacity: 0; z-index: 45; }}
      #word {{
        position: absolute; left: 120px; width: 768px; top: 900px; z-index: 50;
        text-align: center; color: #ffffff; font-family: "Inter"; font-weight: 700;
        font-size: 74px; letter-spacing: -0.01em; text-shadow: 0 2px 24px rgba(0, 0, 0, 0.45);
      }}
    </style>
  </head>
  <body>
    <!-- GENERATED by build.py: edit it, then run python3 build.py -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-motion-blur="on">
{chr(10).join(vids)}
      <div class="bar" id="barTop"></div>
      <div class="bar" id="barBot"></div>
      <div id="fade"></div>
      <div id="word" class="clip" data-start="{WORD_IN}" data-duration="{round(WORD_OUT - WORD_IN, 3)}" data-track-index="1"><span data-var-text="word">{WORD}</span></div>
      <audio id="sound" class="clip" src="assets/music/sound.m4a" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(html)
print("shots", len(SHOTS), "total", TOTAL)
