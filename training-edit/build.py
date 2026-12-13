"""Builds index.html for the WE ON GO training edit on the song's beat grid.

Run: python3 build.py   (then `npx hyperframes check`)
Every cut, ramp and title is placed in beats, so retiming = change BPM / T0 here.
"""

import json

BPM = 131.0
B = 60.0 / BPM  # one beat, s
BAR = 4 * B
TAP = 0.9  # the play tap in the control-centre intro; the song starts here
SONG_IN = 1.10  # where the song file starts in the screen recording
T0 = TAP + (1.2 + BAR - SONG_IN)  # the second downbeat of the song: montage bar 1


def bar(n, beat=0.0):
    """time of bar n (1-based montage bars), plus beats"""
    return round(T0 + (n - 1) * BAR + beat * B, 3)


DROP = bar(16)  # the song comes back in (30.5 s in the recording): the snatch catch
END = bar(18)  # snatch hold ends, proud shot starts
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
    "p_dips": 7.98, "p_dips2": 6.2, "p_box1": 10.0, "p_box2": 10.0, "p_box3": 10.0, "p_snatch": 7.63, "p_face": 1.8, "p_head": 4.58,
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
# two bars an exercise, near real speed, so whole sets of reps and combos play out
shot("v1", "p_box3", bar(1), bar(3), 1.6, 1.0)  # punch combos on the bag, bag in frame
shot("v2", "p_dips", bar(3), bar(5), 0.25, 1.0)  # dips, several reps
shot("v3", "p_pull", bar(5), bar(7), 0.2, 1.1)  # pull-up set
shot("v35", "p_box1", bar(7), bar(8), 1.4, 0.6)  # slow-motion combo into the bag
shot("v4", "p_squat", bar(8), bar(10), 0.3, 0.9)  # squat reps
shot("v5", "p_box2", bar(10), bar(12), 6.0, 1.0)  # second round on the bag
shot("v6", "p_dips2", bar(12), bar(14), 0.2, 1.0)  # later dips set

# snatch: two bars before the drop; the catch (plate 3.8 s) lands exactly on it
SNATCH_IN = bar(14)
catch_t = DROP - SNATCH_IN
sn_lane = [(0, 0.9), (2.2, 0.9), (2.55, 0.38), (catch_t, 0.38), (catch_t + 0.25, 0.5), (END - SNATCH_IN, 0.45)]
ms_sn = round(3.8 - lane_consumed(sn_lane, catch_t), 3)
shot("v8", "p_snatch", SNATCH_IN, END, ms_sn, sn_lane)
shot("v9", "p_head", END, END + 2 * BAR, 0.6, 0.72)
PROUD_END = END + 2 * BAR
TOTAL = round(PROUD_END, 3)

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
        kin("k2", bar(3), BAR - 0.05, 430, [("Disci", "solid", 215), ("pline", "outline", 215)]),
        line("t3", bar(5), BAR - 0.05, "over"),
        kin("k4", bar(6), BAR - 0.05, 450, [("Moti", "solid", 190), ("vation.", "outline", 190)]),
        kin("k5", bar(8), BAR - 0.05, 420, [("F*ck", "red", 240), ("limits.", "outline red-o", 190)]),
        line("t6", bar(10), BAR - 0.05, "when it hurts,"),
        line("t7", bar(12), BAR - 0.05, "one more rep."),
        kin("hero", bar(15), END - bar(15) - 0.3, 360, [("Never", "solid", 235), ("give", "outline", 235), ("up.", "solid", 235)]),
        kin("k9", END + 0.1, 2 * BAR - 0.2, 430, [("Never let", "solid", 125), ("the dream", "outline", 125), ("die.", "red", 230)]),
    ]
)

sfx = ""  # no sound effects: the song carries it

# ---------------- motion ----------------
# calm, cinematic camera: slow pushes and drifts, hard cuts on the bar, one zoom-through, one hit at the drop
js = []
A = js.append
A('gsap.set(".cam", { scale: 1, x: 0, y: 0, rotation: 0 });')
A('gsap.set("#flash", { opacity: 0 });')
A('gsap.set(["#barTop", "#barBot"], { scaleY: 1 });')
A(f'tl.fromTo("#cam_v0", {{ scale: 1.06 }}, {{ scale: 1.14, duration: {round(T0 - 0.35, 3)}, ease: "none" }}, 0);')
A(f'tl.to("#cam_v0", {{ scale: 1.45, duration: 0.35, ease: "power3.in" }}, {round(T0 - 0.35, 3)});')
A(f'tl.fromTo("#cam_v1", {{ scale: 1.12 }}, {{ scale: 1.0, duration: {round(2 * BAR, 3)}, ease: "power2.out" }}, {bar(1)});')
A(f'tl.fromTo("#cam_v2", {{ scale: 1.03, y: 30 }}, {{ scale: 1.15, y: 0, duration: {round(2 * BAR, 3)}, ease: "power1.inOut" }}, {bar(3)});')
A(f'tl.fromTo("#cam_v3", {{ scale: 1.02, y: 60 }}, {{ scale: 1.16, y: -20, duration: {round(2 * BAR, 3)}, ease: "power1.inOut" }}, {bar(5)});')
A(f'tl.fromTo("#cam_v35", {{ scale: 1.0 }}, {{ scale: 1.1, duration: {round(BAR - 0.22, 3)}, ease: "power1.inOut" }}, {bar(7)});')
A(f'tl.to("#cam_v35", {{ scale: 1.5, duration: 0.22, ease: "power3.in" }}, {round(bar(8) - 0.22, 3)});')
A(f'tl.fromTo("#cam_v4", {{ scale: 1.5 }}, {{ scale: 1.06, duration: 0.6, ease: "expo.out" }}, {bar(8)});')
A(f'tl.to("#cam_v4", {{ scale: 1.14, duration: {round(2 * BAR - 0.6, 3)}, ease: "none" }}, {round(bar(8) + 0.6, 3)});')
A(f'tl.fromTo("#cam_v5", {{ scale: 1.0, x: 20 }}, {{ scale: 1.1, x: -20, duration: {round(2 * BAR, 3)}, ease: "power1.inOut" }}, {bar(10)});')
A(f'tl.fromTo("#cam_v6", {{ scale: 1.04, y: -30 }}, {{ scale: 1.14, y: 10, duration: {round(2 * BAR, 3)}, ease: "power1.inOut" }}, {bar(12)});')
A('gsap.set("#cam_v8", { transformOrigin: "50% 8%" });')
A(f'tl.fromTo("#cam_v8", {{ scale: 1.25 }}, {{ scale: 1.04, duration: {round(catch_t, 3)}, ease: "power2.inOut" }}, {SNATCH_IN});')
A(f'tl.to(["#barTop", "#barBot"], {{ scaleY: 1.35, duration: 1.4, ease: "power2.inOut" }}, {round(SNATCH_IN + 2.2, 3)});')
A(f'tl.fromTo("#flash", {{ opacity: 0 }}, {{ opacity: 0.75, duration: 0.04, ease: "none", immediateRender: false }}, {round(DROP - 0.02, 3)});')
A(f'tl.to("#flash", {{ opacity: 0, duration: 0.6, ease: "power2.out" }}, {round(DROP + 0.03, 3)});')
A(f'tl.to(["#barTop", "#barBot"], {{ scaleY: 0, duration: 0.3, ease: "expo.out" }}, {DROP});')
A(f'tl.to("#cam_v8", {{ scale: 1.1, duration: 0.3, ease: "expo.out" }}, {DROP});')
A(f'shake("#cam_v8", {round(DROP + 0.01, 3)}, 14, 5, 0.05);')
A(f'tl.to("#cam_v8", {{ scale: 1.0, duration: 2.6, ease: "power2.out" }}, {round(DROP + 0.4, 3)});')
A(f'tl.to(["#barTop", "#barBot"], {{ scaleY: 1, duration: 0.8, ease: "power2.inOut" }}, {round(END - 1.0, 3)});')
A(f'tl.fromTo("#cam_v9", {{ scale: 1.0 }}, {{ scale: 1.12, duration: {round(2 * BAR, 3)}, ease: "power1.inOut" }}, {END});')
A(f'tl.to("#dip", {{ opacity: 1, duration: 0.9, ease: "power2.in" }}, {round(PROUD_END - 0.9, 3)});')
# titles
A(f'kinIn("#k1", [{bar(1)}, {bar(1, 1)}], {round(bar(2) - 0.22, 3)});')
A(f'kinIn("#k2", [{bar(3, 0.3)}, {bar(3, 1.3)}], {round(bar(4) - 0.22, 3)});')
A(f'words("#t3", {bar(5, 0.2)}, {round(bar(6) - 0.22, 3)});')
A(f'kinIn("#k4", [{bar(6)}, {bar(6, 1)}], {round(bar(7) - 0.22, 3)});')
A(f'kinIn("#k5", [{bar(8)}, {bar(8, 2)}], {round(bar(9) - 0.22, 3)});')
A(f'words("#t6", {bar(10, 0.2)}, {round(bar(11) - 0.22, 3)});')
A(f'words("#t7", {bar(12, 0.2)}, {round(bar(13) - 0.22, 3)});')
A(f'kinOnly("#hero .ln:nth-child(1)", {bar(15)});')
A(f'kinOnly("#hero .ln:nth-child(2)", {bar(15, 2)});')
A(f'tl.fromTo("#hero .ln:nth-child(3)", {{ opacity: 0, scale: 1.5, transformOrigin: "0% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "expo.out" }}, {DROP});')
A(f'tl.to("#hero .ln", {{ opacity: 0, filter: "blur(12px)", duration: 0.25, ease: "power2.in", stagger: 0.04 }}, {round(END - 0.35, 3)});')
A(f'kinIn("#k9", [{round(END + 0.1, 3)}, {bar(18, 1.5)}, {bar(18, 3)}], {round(PROUD_END - 0.35, 3)});')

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
    .replace("%%MOTION%%", motion)
)
open("index.html", "w").write(out)
print("T0", round(T0, 3), "DROP", DROP, "END", END, "PROUD_END", round(PROUD_END, 3), "TOTAL", TOTAL, "snatch ms", ms_sn)
