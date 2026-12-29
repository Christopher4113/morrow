# Demo video

Rebuilds `takes/contract-check-demo.mp4` and its `.srt` from the real app. Windows only as written.

Once: `uv tool install "reshoot[browser]==0.3.13"` and `winget install Gyan.FFmpeg`. Google Chrome is also needed, and the app must already be set up (see the main README), with a Groq key.

From the repo root, in PowerShell:

```
$env:PYTHONUTF8 = 1; & "$env:APPDATA\uv\tools\reshoot\Scripts\python.exe" tools\demo\make.py
```

Add `cut` at the end to change only the cards or the order, or `fixes` or `contracts` to record one take again.

- `fixes.py`, `contracts.py`: what happens in each take, with captions and zooms
- `cards.html`: the title cards
- `voice.py`: run it the same way after `make.py` to add the voiceover in `takes/voice.mp3`. It writes `takes/contract-check-demo-voiced.mp4` and its `.srt`. The times in `PLAN` belong to one recording, so a new one needs new times
- `make.py`: starts the app, records, cuts, and removes the pretend correction the take saves
