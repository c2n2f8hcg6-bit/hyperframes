"""Builds index.html for the WE ON GO training edit on the song's beat grid.

Run: python3 build.py   (then `npx hyperframes check`)
Every cut, ramp and title is placed in beats, so retiming = change BPM / T0 here.
"""

import json

BPM = 131.0
B = 60.0 / BPM  # one beat, s
BAR = 4 * B
TAP = 0.9  # the play tap in the control-centre intro; the song starts here
T0 = TAP + (15.859 - 14.027)  # first downbeat after the tap (song file starts on a beat)


def bar(n, beat=0.0):
    """time of bar n (1-based montage bars), plus beats"""
    return round(T0 + (n - 1) * BAR + beat * B, 3)


DROP = bar(9)  # the song comes back in: the snatch catch
END = bar(11)  # proud shot ends, end card starts
TOTAL = round(bar(12, 2), 3)


def lane_consumed(points, dur, steps=4000):
    """seconds of source a rate lane plays over [0, dur] (linear between points)"""
    tot = 0.0
    dt = dur / steps
    for i in range(steps):
        t = (i + 0.5) * dt
        for (t0, v0), (t1, v1) in zip(points, points[1:]):
            if t0 <= t <= t1:
                v = v0 + (v1 - v0) * (t - t0) / (t1 - t0) if t1 > t0 else v1
                break
        else:
            v = points[-1][1]
        tot += v * dt
    return tot


def automation(points):
    return json.dumps(
        {"version": 1, "lanes": [{"target": "rate", "points": [{"t": round(t, 3), "v": v} for t, v in points]}]}
    )


# ---------------- shots ----------------
# id, plate, start, end, media-start, rate lane (clip seconds) or constant rate, plate length
PLATES = {
    "p_walk": 3.6, "p_bagA": 6.93, "p_bagB": 7.43, "p_pull": 7.93, "p_squat": 7.43,
    "p_dips": 7.98, "p_snatch": 7.63, "p_face": 1.8, "p_head": 4.58,
}
shots = []


def shot(sid, plate, start, end, ms, lane):
    dur = round(end - start, 3)
    if isinstance(lane, (int, float)):
        lane = [(0, lane), (dur, lane)]
    used = lane_consumed(lane, dur)
    assert ms + used <= PLATES[plate] - 0.02, (sid, ms + used, PLATES[plate])
    shots.append(dict(id=sid, plate=plate, start=round(start, 3), dur=dur, ms=round(ms, 3), lane=lane))
    return dur


shot("v0", "p_walk", 0, T0, 0.3, 1.0)  # intro under the control centre
d = bar(2) - bar(1)
shot("v1", "p_bagA", bar(1), bar(2), 2.9, [(0, 1.0), (0.32, 1.0), (0.45, 0.3), (1.05, 0.3), (1.2, 1.7), (d, 1.7)])
d = bar(3) - bar(2)
shot("v2", "p_dips", bar(2), bar(3), 3.3, [(0, 1.0), (0.3, 1.0), (0.42, 0.3), (1.0, 0.3), (1.15, 1.6), (d, 1.6)])
d = bar(4) - bar(3)
shot("v3", "p_pull", bar(3), bar(4), 0.45, [(0, 1.4), (0.55, 1.4), (0.7, 0.3), (1.25, 0.3), (1.35, 1.6), (d, 1.6)])
d = bar(5) - bar(4)
shot("v4", "p_squat", bar(4), bar(5), 0.45, [(0, 1.3), (0.55, 1.3), (0.72, 0.28), (1.3, 0.28), (1.45, 1.5), (d, 1.5)])
# velocity bar: one shot a beat
for i, (plate, ms) in enumerate([("p_bagB", 5.05), ("p_pull", 3.1), ("p_dips", 0.9), ("p_bagA", 4.3)]):
    shot(f"v5{'abcd'[i]}", plate, bar(5, i), bar(5, i + 1), ms, 1.3)
d = bar(7) - bar(6)
shot("v6", "p_dips", bar(6), bar(7), 0.8, [(0, 1.1), (0.4, 1.1), (0.55, 0.35), (1.2, 0.35), (1.35, 1.4), (d, 1.4)])
shot("v7", "p_squat", bar(7), bar(7, 2), 4.7, 1.4)

# snatch: solve the media start so the catch (plate 3.8 s) lands exactly on the drop
SNATCH_IN = bar(7, 2)
catch_t = DROP - SNATCH_IN
sn_lane = [(0, 1.25), (1.05, 1.25), (1.3, 0.38), (catch_t, 0.38), (catch_t + 0.25, 0.55), (END - SNATCH_IN, 0.5)]
ms_sn = round(3.8 - lane_consumed(sn_lane, catch_t), 3)
shot("v8", "p_snatch", SNATCH_IN, END, ms_sn, sn_lane)
shot("v9", "p_head", END, bar(12, 2) if False else END + 2 * BAR, 0.6, 0.72)
PROUD_END = END + 2 * BAR
CARD_END = round(PROUD_END + 1.5 * BAR, 3)
TOTAL = CARD_END

# ---------------- html ----------------
def video(s, z):
    auto = ""
    if len({v for _, v in s["lane"]}) > 1:
        auto = f"\n          data-automation='{automation(s['lane'])}'"
    else:
        auto = f'\n          data-playback-rate="{s["lane"][0][1]}"'
    audio = 'data-has-audio="true"\n          data-volume="0.7"' if s["id"] == "v0" else "muted"
    return f"""      <div class="cam" id="cam_{s['id']}" style="z-index: {z}">
        <video
          id="{s['id']}"
          class="clip"
          src="assets/plates/{s['plate']}.mp4"
          data-start="{s['start']}"
          data-duration="{s['dur']}"
          data-media-start="{s['ms']}"
          data-track-index="0"{auto}
          {audio}
          playsinline
        ></video>
      </div>"""


videos = "\n".join(video(s, i + 1) for i, s in enumerate(shots))


def kin(kid, start, dur, top, lines):
    ls = "\n".join(f'        <div class="ln {cls}" style="font-size: {fs}px">{txt}</div>' for txt, cls, fs in lines)
    return f"""      <div id="{kid}" class="clip kin" data-start="{round(start,3)}" data-duration="{round(dur,3)}" data-track-index="1" style="top: {top}px">
{ls}
      </div>"""


def line(lid, start, dur, words):
    ws = "".join(f'<span class="w">{w}</span>' for w in words.split())
    return f'      <div id="{lid}" class="clip line" data-start="{round(start,3)}" data-duration="{round(dur,3)}" data-track-index="1">{ws}</div>'


texts = "\n".join(
    [
        kin("k1", bar(1), BAR - 0.05, 420, [("Lock", "solid", 270), ("in.", "outline", 270)]),
        kin("k2", bar(2), BAR - 0.05, 430, [("Disci", "solid", 215), ("pline", "outline", 215)]),
        line("t3", bar(3), BAR - 0.05, "over"),
        kin("k4", bar(4), BAR - 0.05, 450, [("Moti", "solid", 190), ("vation.", "outline", 190)]),
        kin("k5", bar(5), BAR - 0.05, 420, [("F*ck", "red", 240), ("limits.", "outline red-o", 190)]),
        line("t6", bar(6), BAR - 0.05, "when it hurts,"),
        line("t7", bar(7), BAR - 0.05, "one more rep."),
        kin("hero", bar(8), END - bar(8) - 0.3, 360, [("Never", "solid", 235), ("give", "outline", 235), ("up.", "solid", 235)]),
        kin("k9", END + 0.1, 2 * BAR - 0.2, 430, [("Never let", "solid", 125), ("the dream", "outline", 125), ("die.", "red", 230)]),
    ]
)

SFX = [
    ("sfxTap", "click-soft.mp3", TAP - 0.03, 0.4, 0, 0.8),
    ("sfxDropIn", "whoosh-cinematic.mp3", T0 - 0.37, 1.3, 2.2, 0.6),
    ("sfxWhip1", "whoosh-short.mp3", bar(2) - 0.18, 0.57, 0, 0.5),
    ("sfxWhip2", "whoosh.mp3", bar(3) - 0.18, 0.57, 0, 0.45),
    ("sfxWhip3", "whoosh-short.mp3", bar(6) - 0.18, 0.57, 0, 0.45),
    ("sfxRiser", "riser.mp3", DROP - 3.98, 3.95, 0, 0.55),
    ("sfxPayoff", "impact-bass-1.mp3", DROP - 0.045, 2.0, 0, 0.9),
    ("sfxEnd", "impact-bass-2.mp3", PROUD_END - 0.36, 2.59, 0, 0.45),
]
sfx = "\n".join(
    f'      <audio id="{i}" class="clip" src="assets/sfx/{f}" data-start="{round(s,3)}" data-duration="{d}"'
    + (f' data-media-start="{ms}"' if ms else "")
    + f' data-track-index="{3 + k % 2}" data-volume="{v}"></audio>'
    for k, (i, f, s, d, ms, v) in enumerate(SFX)
)

# ---------------- motion ----------------
js = []
A = js.append
for s in shots:  # every wrapper starts neutral
    pass
A(f'gsap.set(".cam", {{ scale: 1, x: 0, y: 0, rotation: 0 }});')
A('gsap.set("#flash", { opacity: 0 });')
A('gsap.set(["#barTop", "#barBot"], { scaleY: 1 });')
# intro: slow creep in under the glass
A(f'tl.fromTo("#cam_v0", {{ scale: 1.08 }}, {{ scale: 1.16, duration: {round(T0 - 0.3, 3)}, ease: "none" }}, 0);')
A(f'tl.to("#cam_v0", {{ scale: 1.6, duration: 0.3, ease: "power3.in" }}, {round(T0 - 0.3, 3)});')
# bar 1 bag: punch-in, impact shake on the slowed punch
A(f'tl.fromTo("#cam_v1", {{ scale: 1.45 }}, {{ scale: 1.1, duration: 0.35, ease: "expo.out" }}, {bar(1)});')
A(f'shake("#cam_v1", {round(bar(1) + 0.5, 3)}, 16, 5, 0.045);')
A(f'tl.to("#cam_v1", {{ scale: 1.2, duration: 0.25, ease: "expo.out" }}, {round(bar(1) + 1.2, 3)});')
# bar 2 face: whip in from the right, slow push
A(f'tl.fromTo("#cam_v2", {{ x: 520, scale: 1.12 }}, {{ x: 0, duration: 0.28, ease: "expo.out" }}, {bar(2)});')
A(f'tl.to("#cam_v2", {{ scale: 1.24, duration: 0.7, ease: "power2.inOut" }}, {round(bar(2) + 0.35, 3)});')
A(f'shake("#cam_v2", {round(bar(2) + 1.1, 3)}, 14, 5, 0.045);')
# bar 3 pull: vertical whip up, push in while he hangs at the top
A(f'tl.fromTo("#cam_v3", {{ y: 760, scale: 1.1 }}, {{ y: 0, duration: 0.3, ease: "expo.out" }}, {bar(3)});')
A(f'tl.to("#cam_v3", {{ scale: 1.26, duration: 0.6, ease: "power2.inOut" }}, {round(bar(3) + 0.65, 3)});')
# bar 4 squat: zoom through out of the pull-up
A(f'tl.to("#cam_v3", {{ scale: 1.9, duration: 0.2, ease: "power3.in" }}, {round(bar(4) - 0.2, 3)});')
A(f'tl.fromTo("#cam_v4", {{ scale: 1.75 }}, {{ scale: 1.05, duration: 0.42, ease: "expo.out" }}, {bar(4)});')
A(f'tl.to("#cam_v4", {{ scale: 1.16, duration: 0.6, ease: "power2.inOut" }}, {round(bar(4) + 0.7, 3)});')
A(f'shake("#cam_v4", {round(bar(4) + 1.4, 3)}, 10, 4, 0.045);')
# bar 5 velocity: punch-in on every beat, alternating tilt
for i in range(4):
    rot = 2 if i % 2 else -2
    A(f'tl.fromTo("#cam_v5{"abcd"[i]}", {{ scale: 1.28, rotation: {rot} }}, {{ scale: 1.06, rotation: 0, duration: 0.3, ease: "expo.out" }}, {bar(5, i)});')
    A(f'tl.fromTo("#flash", {{ opacity: 0.35 }}, {{ opacity: 0, duration: 0.12, ease: "power2.out", immediateRender: false }}, {bar(5, i)});')
# bar 6 dips: whip from left, push through the slow dip
A(f'tl.fromTo("#cam_v6", {{ x: -540, scale: 1.12 }}, {{ x: 0, duration: 0.28, ease: "expo.out" }}, {bar(6)});')
A(f'tl.to("#cam_v6", {{ scale: 1.25, duration: 0.7, ease: "power2.inOut" }}, {round(bar(6) + 0.5, 3)});')
A(f'shake("#cam_v6", {round(bar(6) + 1.3, 3)}, 10, 4, 0.045);')
# bar 7 squat rep 2: punch
A(f'tl.fromTo("#cam_v7", {{ scale: 1.35 }}, {{ scale: 1.08, duration: 0.3, ease: "expo.out" }}, {bar(7)});')
# snatch: pull out through the slow motion, bars squeeze; drop = flash, shake, bars open
A(f'gsap.set("#cam_v8", {{ transformOrigin: "50% 8%" }});')
A(f'tl.fromTo("#cam_v8", {{ scale: 1.3 }}, {{ scale: 1.04, duration: {round(catch_t, 3)}, ease: "power2.inOut" }}, {SNATCH_IN});')
A(f'tl.to(["#barTop", "#barBot"], {{ scaleY: 1.35, duration: 1.0, ease: "power2.inOut" }}, {round(SNATCH_IN + 1.1, 3)});')
A(f'tl.fromTo("#flash", {{ opacity: 0 }}, {{ opacity: 0.9, duration: 0.04, ease: "none", immediateRender: false }}, {round(DROP - 0.02, 3)});')
A(f'tl.to("#flash", {{ opacity: 0, duration: 0.5, ease: "power2.out" }}, {round(DROP + 0.03, 3)});')
A(f'tl.to(["#barTop", "#barBot"], {{ scaleY: 0, duration: 0.22, ease: "expo.out" }}, {DROP});')
A(f'tl.to("#cam_v8", {{ scale: 1.14, duration: 0.25, ease: "expo.out" }}, {DROP});')
A(f'shake("#cam_v8", {round(DROP + 0.01, 3)}, 24, 7, 0.045);')
A(f'tl.to("#cam_v8", {{ scale: 1.0, duration: 2.2, ease: "power2.out" }}, {round(DROP + 0.4, 3)});')
A(f'tl.to(["#barTop", "#barBot"], {{ scaleY: 1, duration: 0.6, ease: "power2.inOut" }}, {round(DROP + 2 * B * 4 - 0.8, 3)});')
# proud: slow push, then dip to the card
A(f'tl.fromTo("#cam_v9", {{ scale: 1.0 }}, {{ scale: 1.14, duration: {round(2 * BAR, 3)}, ease: "power1.inOut" }}, {END});')
A(f'tl.to("#dip", {{ opacity: 1, duration: 0.4, ease: "power2.in" }}, {round(PROUD_END - 0.4, 3)});')
# titles
A(f'kinIn("#k1", [{bar(1)}, {bar(1, 1)}], {round(bar(2) - 0.22, 3)});')
A(f'kinIn("#k2", [{bar(2, 0.3)}, {bar(2, 1.3)}], {round(bar(3) - 0.22, 3)});')
A(f'words("#t3", {bar(3, 0.2)}, {round(bar(4) - 0.22, 3)});')
A(f'kinIn("#k4", [{bar(4)}, {bar(4, 1)}], {round(bar(5) - 0.22, 3)});')
A(f'kinIn("#k5", [{bar(5)}, {bar(5, 2)}], {round(bar(6) - 0.22, 3)});')
A(f'words("#t6", {bar(6, 0.2)}, {round(bar(7) - 0.22, 3)});')
A(f'words("#t7", {bar(7, 0.1)}, {round(bar(8) - 0.22, 3)});')
A(f'kinOnly("#hero .ln:nth-child(1)", {bar(8)});')
A(f'kinOnly("#hero .ln:nth-child(2)", {bar(8, 2)});')
A(f'tl.fromTo("#hero .ln:nth-child(3)", {{ opacity: 0, scale: 1.6, transformOrigin: "0% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "expo.out" }}, {DROP});')
A(f'tl.to("#hero .ln", {{ opacity: 0, filter: "blur(12px)", duration: 0.2, ease: "power2.in", stagger: 0.04 }}, {round(END - 0.3, 3)});')
A(f'kinIn("#k9", [{round(END + 0.1, 3)}, {bar(11, 2)}, {bar(12)}], {round(PROUD_END - 0.4, 3)});')
A(f'tl.fromTo("#script .sw", {{ opacity: 0, filter: "blur(10px)", clipPath: "inset(0% 100% 0% 0%)" }}, {{ opacity: 1, filter: "blur(0px)", clipPath: "inset(0% 0% 0% 0%)", duration: 0.7, ease: "power2.out", stagger: 0.3 }}, {round(PROUD_END + 0.05, 3)});')
A(f'tl.fromTo("#endRule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.6, ease: "expo.out" }}, {round(PROUD_END + 1.1, 3)});')

motion = "\n      ".join(js)

tpl = open("index.template.tpl").read()
out = (
    tpl.replace("%%TOTAL%%", str(TOTAL))
    .replace("%%T0%%", str(round(T0, 3)))
    .replace("%%TAP%%", str(TAP))
    .replace("%%SONG_DUR%%", str(round(TOTAL - TAP, 3)))
    .replace("%%VIDEOS%%", videos)
    .replace("%%TEXTS%%", texts)
    .replace("%%SFX%%", sfx)
    .replace("%%CARD_START%%", str(round(PROUD_END, 3)))
    .replace("%%CARD_DUR%%", str(round(TOTAL - PROUD_END, 3)))
    .replace("%%MOTION%%", motion)
)
open("index.html", "w").write(out)
print("T0", round(T0, 3), "DROP", DROP, "END", END, "PROUD_END", round(PROUD_END, 3), "TOTAL", TOTAL, "snatch ms", ms_sn)
