"""Records both takes and cuts the demo video. See README.md for the command.

    make.py [fixes] [contracts] [cut]     # no words: everything
"""
import os, shutil, subprocess, sys, time, urllib.request
from argparse import Namespace
from pathlib import Path

from reshoot import cut, web, zoom

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TAKES = ROOT / "takes"
CORRECTIONS = ROOT / "backend/data/corrections.jsonl"
CHROME = os.environ.setdefault("RESHOOT_CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")

cut.FONTS.insert(0, "C:/Windows/Fonts/segoeui.ttf")  # reshoot only knows macOS and Linux fonts
every = zoom.targets
zoom.targets = lambda *a, **k: ([], every(*a, **k)[1])  # only the zooms the storyboards ask for

play = web.play


async def play_spa(page, beats, **k):
    """The app never reloads mid-take, but this Chrome reports route changes as loads that never finish."""
    if beats:
        page.loaded.set()
        page.loaded.clear = lambda: None
    return await play(page, beats, **k)


web.play = play_spa

# The order of the video: (card, seconds) or a take
PARTS = [("intro", 4.5), "fixes", ("bridge", 4.5), "contracts", ("how", 8), ("benefits", 8.5), ("vision", 6), ("end", 6)]


def up(url):
    try:
        return urllib.request.urlopen(url, timeout=1).status == 200
    except OSError:
        return False


def record(names):
    apps = [
        ("http://127.0.0.1:8000/api/setup", [str(ROOT / "backend/.venv/Scripts/python.exe"), "-m", "uvicorn", "app.server:app", "--port", "8000"], ROOT / "backend"),
        ("http://localhost:5173/", ["node", "node_modules/vite/bin/vite.js", "--port", "5173", "--strictPort"], ROOT / "frontend"),
    ]
    before = CORRECTIONS.read_bytes() if CORRECTIONS.exists() else None
    started = []
    try:
        for url, command, cwd in apps:
            if not up(url):
                started.append(subprocess.Popen(command, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            for _ in range(60):
                if up(url):
                    break
                time.sleep(.5)
            else:
                raise SystemExit(f"{url} did not start")
        for name in names:
            web.main(Namespace(storyboard=str(HERE / f"{name}.py"), out=str(TAKES / f"{name}.mp4"), url=None, size=None, theme=None, zoom=None, mobile=False))
    finally:
        for p in started:
            p.terminate()
        # The take saves a pretend correction. It must not become an eval case.
        if before is not None:
            CORRECTIONS.write_bytes(before)
        else:
            CORRECTIONS.unlink(missing_ok=True)


def edit():
    tmp = TAKES / "parts"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    clips, cues, at = [], [], 0
    for part in PARTS:
        if isinstance(part, str):
            take = TAKES / f"{part}.mp4"
            end = cut.beats(take)["end"] + (0.9 if part == "contracts" else 0.2)
            clips.append(cut.trim(take, 0, end, tmp / f"{part}.mp4", fade_in=.3, fade_out=.3))
            cues += cut.cues(take, 0, end, at)
        else:
            name, seconds = part
            png = tmp / f"{name}.png"
            subprocess.run([CHROME, "--headless=new", "--allow-file-access-from-files", "--hide-scrollbars", "--window-size=1920,1080",
                            f"--user-data-dir={tmp / 'chrome'}", "--virtual-time-budget=2000", f"--screenshot={png}", f"{(HERE / 'cards.html').as_uri()}#{name}"], check=True, capture_output=True)
            clips.append(cut.still(png, seconds, tmp / f"{name}.mp4"))
        at += cut.duration(clips[-1])
    cut.concat(clips, TAKES / "contract-check-demo.mp4")
    cut.write_srt(cues, TAKES / "contract-check-demo.srt")
    print(f"contract-check-demo.mp4 {at:.1f}s")


if __name__ == "__main__":
    want = sys.argv[1:] or ["fixes", "contracts", "cut"]
    TAKES.mkdir(exist_ok=True)
    record([w for w in want if w != "cut"]) if set(want) - {"cut"} else None
    if "cut" in want:
        edit()
