# Esports Editing Skill

**A replay verification and editing workflow for League of Legends player profiles.**

While editing a profile of Zhuo Ding, better known as **knight**, I kept coming back to one question. If the narration says the mid laner moved first, can viewers see the decision before the fight begins?

I turned that question into a [repeatable editing guide](SKILL.md) and a [Python timeline checker](scripts/check_cut.py).

## One play, three clocks

| Clock | What it tells the editor | Where timing can drift |
| --- | --- | --- |
| In-game clock | Which wave or fight to look for | A pause stops game time |
| Source video | Where to cut the broadcast | A replay changes the offset |
| Edit frame | When to place subtitles and cues | An inserted pause shifts later events |

## Try a timing error

The eight-second example follows a fictional mid-jungle rotation. At 60 fps, insert a 60-frame pause at source second 2. The next pause at source second 4 now begins at **frame 300**, because 4 × 60 + 60 = 300. The picture keeps moving through both pauses.

Run with Python 3.10 or later. The example uses only the standard library.

```sh
python scripts/check_cut.py examples/film.json --fps 60 --gaps examples/gaps.json --sfx examples/sfx.json
```

Expect 480 frames, three shots, three captions, two pauses and two sound cues. In a copy of [film.json](examples/film.json), move the first caption's end from frame 120 to 121 and run the checker on that copy. It should flag the one-frame overlap.

## Apply it to a real edit

Use this directory as the `esports-profile-edit` skill, or follow the checklist directly. When two voiceovers share one picture master, append `--pair original.mp4 alternate.mp4` with FFmpeg and ffprobe installed. Check independently edited versions separately.

The tool checks timing and media streams. I still review the actual footage for player identity, quote context, visible evidence and flashes across cuts. The repository includes no broadcast footage, interviews or voice tracks.

---

**More from my creator portfolio**

[Mawo Match Insights](https://github.com/1665740435-Mantou/mawo-lol-insights) · [Orbit Desk Lab](https://github.com/1665740435-Mantou/orbit-desk-lab) · [Golden Path](https://github.com/1665740435-Mantou/golden-path) · [Nuomi Esports News](https://github.com/1665740435-Mantou/nuomi-esports-template) · [Esports Video Studio](https://github.com/1665740435-Mantou/esports-video-studio)
