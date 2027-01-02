"""Does this film sound like the one the owner likes? The reference is the 3D toast film (owner, 2027-01-02: "I like the audio and clarity").
  python3 -m autopilot.soundref jobs/<id>/job.json        after a render; reads out/ears.json, out/voice_mix.json, timing.json
What was measured against the second film is in docs/sound-reference.md. Prints SOUND REF: PASS, or what to change."""
import json
import os
import statistics
import sys

STEADY = {"wind", "sizzle", "bubbles", "rain", "hum", "fire", "crowd", "waves", "traffic", "room"}


def check(job):
    d, o = os.path.dirname(job), os.path.join(os.path.dirname(job), "out")
    J = lambda p: json.load(open(p, encoding="utf8"))
    bad, sc = [], J(job)["scenes"]
    e, v = J(os.path.join(o, "ears.json")), J(os.path.join(o, "voice_mix.json"))
    hit = e.get("sfx_vs_voice_db")
    if hit is not None and not -17 <= hit <= -11:
        bad.append(f"effects sit {hit} dB against the voice (toast -13.8; want -17 to -11): {'raise the hits' if hit < -17 else 'lower them'}")
    low = [x["scene"] for x in v if x["voice_over_background_db"] < 16]
    if low:
        bad.append(f"less than 16 dB between voice and background in line(s) {low} (toast: never under 19)")
    if statistics.median(x["voice_over_background_db"] for x in v) < 21:
        bad.append("the background is too near the voice overall (toast: 23 dB below)")
    if os.path.exists(os.path.join(d, "timing.json")):
        t = J(os.path.join(d, "timing.json"))["scenes"]
        if not any(not s["speech"] and s["dur"] >= .9 for s in t):
            bad.append("no beat without words: give the action about 1 s alone once (toast: 1.3 s, a whoosh and a landing)")
        w = [len(s["say"].split()) for s in t if s["say"]]
        if statistics.mean(w) > 7.2:
            bad.append(f"{statistics.mean(w):.1f} words a line (toast 6.6): shorter, plainer lines")
    for i, s in enumerate(sc):
        for L in s.get("layers", []):
            c = str(L.get("path", "")) + ".cues.json"
            if s.get("say") and os.path.exists(c):
                bad += [f"{q['sfx']} runs under the words of line {i} at {q['gain']} (max .3)" for q in J(c)["cues"] if q["sfx"] in STEADY and q.get("gain", 1) > .3]
    return bad


if __name__ == "__main__":
    b = check(sys.argv[1])
    print("SOUND REF: PASS" if not b else "SOUND REF: change\n- " + "\n- ".join(b))
