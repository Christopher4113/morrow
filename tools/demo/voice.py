"""Cuts the voiced video from takes/voice.mp3 and the takes make.py recorded.

The voice is never sped up or slowed down. Each line is pinned to a moment in a take, and the still part of the
shot before the next line is held longer, or trimmed, to fit. A new recording needs new times in PLAN.
"""
import wave
from array import array

from make import TAKES, cut

W, F = "fixes", "contracts"
GAP = .55  # seconds of quiet between lines

# (card, voice from, to, subtitles) or (take, beat, offset, voice from, to, (beat, offset) of a still moment, subtitles)
# Subtitles are (voice time, words). Offsets move the pin from the start of its beat.
PLAN = [
    ("intro", 1.25, 7.98, [(1.3, "Hi, I'm Christopher. So I was playtesting Morrow's application form"), (4.84, "and I found three problems, so I rebuilt those steps and fixed them.")]),
    (W, "steps", 0, 8.68, 18.35, ("steps-click", -.05), [(8.76, "The first is that the later steps in the sidebar look clickable,"), (12.1, "but nothing happens when you click them."), (14.2, "Now every step responds, and if it's locked, it tells you what's missing.")]),
    (W, "pick", .9, 19.3, 26.9, ("address-fixed", -.05), [(19.36, "The second one is that there were two identical address blocks with no visible headings,"), (23.85, "so if you filled in the first one, you got errors on the second.")]),
    (W, "address-fixed", 0, 27.15, 31.55, ("back", -.05), [(27.2, "Now there's one clearly labeled address,"), (29.36, "and the mailing address only shows up if you need it.")]),
    (W, "back", .2, 32.33, 36.5, ("back-fixed", -.1), [(32.4, "And the third is that the Back to portal link disappeared if you open the form directly.")]),
    (W, "back-fixed", 0, 36.68, 38.35, ("back-click", -.05), [(36.76, "Now if you're signed in, it's always there.")]),
    ("bridge", 38.95, 45.52, [(39.0, "I also built something new."), (40.5, "Morrow gives clients a free contract review within one business day, and this does the first pass.")]),
    (F, "open", .3, 46.08, 49.28, ("sample", -.05), [(46.15, "So say a client has a contract to sign.")]),
    (F, "sample", 0, 49.4, 54.92, ("check", -.1), [(49.46, "You drop in a PDF or paste the text,"), (51.7, "and it reads the contract and compares it with their actual policies.")]),
    (F, "result", 0, 55.45, 59.3, ("gap", -.05), [(55.54, "Here we found five things that are met, four gaps, and two that need an advisor.")]),
    (F, "gap", 0, 59.5, 64.25, ("quote", -.05), [(59.58, "Like here, the contract asks for a five million dollar umbrella, and the client only has two.")]),
    (F, "quote", 0, 64.95, 69.78, ("advisor", -.05), [(65.03, "And every finding points to the exact words in the contract, so you can check it yourself.")]),
    (F, "advisor", 0, 70.36, 72.35, ("correct", -.05), [(70.44, "If it's not sure, it goes to a person.")]),
    (F, "correct", 0, 72.45, 76.3, ("email", -.05), [(72.53, "Advisors can also correct it, and each correction gets saved as a test case.")]),
    (F, "email", 0, 77.27, 81.75, ("end", -.05), [(77.34, "It also drafts the request to the carrier, and nothing gets sent on its own.")]),
    ("how", 82.05, 91.4, [(82.16, "The way it works is that the AI only reads the contract."), (85.7, "Plain code checks every quote and does the comparison,"), (88.72, "so the AI never decides if a client is covered.")]),
    ("benefits", 92.18, 100.15, [(92.26, "For Morrow, this means advisors start from a marked up draft instead of a blank page,"), (96.8, "and clients see their gaps before they sign, and not after a claim.")]),
    ("vision", 100.55, 109.0, [(100.64, "You're building an AI native brokerage, and I think this is one piece of it."), (105.38, "The software does the legwork, and your advisors make the hard calls.")]),
    ("end", 109.2, 115.15, [(109.28, "This is just a prototype, but I'd love to flesh it out,"), (111.9, "actually build it, and integrate it into your product."), (114.33, "Thanks for watching!")]),
]
CLEAN = "highpass=f=75,afftdn=nr=10:nf=-60:tn=1,acompressor=threshold=-45dB:ratio=2.5:attack=8:release=120"


def main():
    tmp = TAKES / "voiced"
    tmp.mkdir(exist_ok=True)
    clean = tmp / "clean.wav"
    cut.ff("-i", TAKES / "voice.mp3", "-af", CLEAN + ",loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", 48000, "-ac", 1, "-c:a", "pcm_s16le", clean)

    clips, lines, at = [], [], 0
    def add(name, seconds, *args):
        nonlocal at
        clips.append(tmp / f"{len(clips):02}-{name}.mp4")
        cut.ff(*args, "-t", f"{seconds:.3f}", *cut.ENC, clips[-1])
        at += cut.duration(clips[-1])

    for i, p in enumerate(PLAN):
        if len(p) == 4:
            name, a, b, words = p
            lines.append((at + .5, a, b, words))
            seconds = .5 + b - a + (2 if name == "end" else .5)
            fades = f"fade=in:d=0.3,fade=out:st={seconds - .3}:d=0.3"
            add(name, seconds, "-loop", 1, "-framerate", 60, "-i", TAKES / f"parts/{name}.png", "-vf", fades + ",format=yuv420p")
            continue
        take, beat, offset, a, b, (still, back), words = p
        src, beats = TAKES / f"{take}.mp4", cut.beats(TAKES / f"{take}.mp4")
        first, last = PLAN[i - 1][0] != take, PLAN[i + 1][0] != take
        start = 0 if first else beats[beat] + offset
        end = beats["end"] + .2 if last else beats[PLAN[i + 1][1]] + PLAN[i + 1][2]
        lead = beats[beat] + offset - start
        lines.append((at + lead, a, b, words))
        hold = beats[still] + back
        extra = lead + b - a + GAP - (end - start)          # how much longer (or shorter) this shot must be
        extra = max(extra, -1.2)                              # trim only the still part, and not much of it
        before = hold + min(extra, 0)
        fade = (",fade=in:d=0.3" if first else "") + (f",fade=out:st={end - start + extra - .3:.3f}:d=0.3" if last else "")
        graph = (f"[0:v]fps=60,split[a][b];[a]trim={start}:{before},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={max(extra, 0)}[x];"
                 f"[b]trim={hold}:{end},setpts=PTS-STARTPTS[y];[x][y]concat=n=2:v=1{fade}[v]")
        add(beat, end - start + extra, "-i", src, "-filter_complex", graph, "-map", "[v]")
        print(f"{beat:14} held {extra:+.2f}s, quiet after {end - start + extra - lead - (b - a):.2f}s")

    silent = cut.concat(clips, tmp / "silent.mp4")
    with wave.open(str(clean)) as w:
        rate, said = w.getframerate(), array("h", w.readframes(w.getnframes()))
    track, ramp = array("h", bytes(2 * int(cut.duration(silent) * rate))), rate // 40
    for t, a, b, _ in lines:
        piece = said[int(a * rate):int(b * rate)]
        for k in range(ramp):  # a 25 ms fade at each end, so no line starts or stops with a click
            piece[k] = piece[k] * k // ramp
            piece[-1 - k] = piece[-1 - k] * k // ramp
        track[int(t * rate):int(t * rate) + len(piece)] = piece
    with wave.open(str(tmp / "track.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(track.tobytes())
    out = TAKES / "contract-check-demo-voiced.mp4"
    cut.ff("-i", silent, "-i", tmp / "track.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)

    stamp = lambda s: f"{int(s // 3600):02}:{int(s // 60 % 60):02}:{int(s % 60):02},{int(s % 1 * 1000):03}"
    cues = [(t + v - a, t + (words[j + 1][0] if j + 1 < len(words) else b) - a, s) for t, a, b, words in lines for j, (v, s) in enumerate(words)]
    out.with_suffix(".srt").write_text("\n".join(f"{n}\n{stamp(x)} --> {stamp(y)}\n{s}\n" for n, (x, y, s) in enumerate(cues, 1)), encoding="utf-8")
    print(f"{out.name} {cut.duration(out):.1f}s")


if __name__ == "__main__":
    main()
