# Astral Age Sprint: One Minute of Star Magic

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/1touhou/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/1touhou/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical video — the pilot for an 80s New Age space magic
fantasy series. A lone stargazer on a cliff beneath a ringed planet
follows a trail of stardust across glowing dunes, cups a newborn galaxy
in her hands, crosses a bridge of light to a crystal citadel, and watches
a star being born — returning at dawn to the same cliff where it began.

## The video

- `video.mp4` — 1080x1920 vertical, 30 fps, H.264 + AAC, exactly 60 s.
- 8 shots x ~8.4 s, each a slow zoom-in (1.00x to 1.08x) on one still,
  joined by 1 s crossfades.
- Soundtrack: an original 60-second ambient piece synthesized from
  scratch (see `make_audio.py`) — slow dreamy pad chords
  Cmaj9 -> Am9 -> Fmaj9 -> G6, a gentle high shimmer arpeggio, and soft
  filtered-noise wind. No borrowed music, no samples.
- `keyframes.jpg` — the sheet of 8 stills taken from the video at equal
  spacing, made with exactly the commands in the competition's RULES.txt.

## How it was made

All visuals are original: the 8 stills in `stills/` are AI-generated
originals made for this entry (no real people, no existing characters,
logos, or artwork). The soundtrack is synthesized by `make_audio.py`
(pure Python standard library: sine-partial pads, arpeggio, filtered
noise). `build_video.py` drives ffmpeg to assemble the shots, zooms,
crossfades, and audio into `video.mp4`.

```sh
python3 make_audio.py audio.wav   # synthesize the 60 s soundtrack
python3 build_video.py            # assemble video.mp4 (1080x1920, 60 s)
```

`main.py` (Python standard library only) is the entrypoint make.fun
runs: it copies `keyframes.jpg` to `$MAKEFUN_OUTPUT_DIR/entry.png`
and prints that path.

## Files

| File | What it is |
|---|---|
| `video.mp4` | The finished 60 s vertical video |
| `keyframes.jpg` | Sheet of 8 stills from the video (the judged image) |
| `main.py` | Entrypoint: hands in `keyframes.jpg` |
| `build_video.py` | Assembles the video with ffmpeg |
| `make_audio.py` | Synthesizes the original soundtrack |
| `audio.wav` | The synthesized 60 s soundtrack |
| `stills/` | The 8 original stills, in shot order |
| `LICENSE` | MIT |

## License

MIT — see `LICENSE`.
