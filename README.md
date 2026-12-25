# Esports Editing Skill

**A replay verification and editing workflow for League of Legends player profiles.**

**[Source license and exclusions](LICENSING.md)** — MIT covers the Python checker and its tests. The editing guide, agent metadata, example data and media are outside this grant.

## Check a one-second edit

Use Python 3.10 or newer from this directory. Timeline checks use the standard library. Replace `python` with `py -3` on Windows or `python3` where appropriate.

```
python scripts/check_cut.py examples/pickup.json --fps 30 --json
python -m unittest discover -s tests -v
```

[The pickup](examples/pickup.json) has 30 frames, two overlapping shots for a dissolve, and a pause covering frames 12, 13 and 14. The second caption can start at frame 15. The JSON report gives `pause_frames` as 3. An omitted audio comparison leaves `picture_match` null.

Give `--fps` an integer or fraction such as `30000/1001`. All frame ranges include the start and exclude the end. On success, `--json` writes one report to stdout. Input or media validation failures write a diagnostic to stderr and return 1. Install FFmpeg and ffprobe on PATH to exercise the stream test. That test skips when either tool is missing.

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

## Project notes

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Version and roadmap](ROADMAP.md) · [Licensing and attribution](LICENSING.md)
