---
name: esports-profile-edit
description: Plan or review esports documentaries and match retrospectives. Match narration to replays and interviews, align alternate voiceovers, and diagnose single-frame glitches.
---

# Editing a player profile

Start with the approved script, available footage and the voice track for the current chapter. Reuse existing project settings. Treat the numbers below as examples from past edits.

## Verify the moment

1. Keep separate fields for game time, source seconds and output frames. Recheck offsets after each broadcast pause or replay.
2. For each key shot, record season, teams, game number, player, champion, source link and part, in and out points, and a visible identifier or score. For interviews, locate the question and answer. Label quotations, paraphrases and jokes separately.
3. If a shot is missing, record the gap. A wider view of the same match can establish context, but it should never imply that an unseen action is visible.
4. Group footage by source and part across chapters. Where `max(inA, inB) < min(outA, outB)`, check for duplicate action. If a callback has editorial value, label the replay or use a different camera angle. Give the viewer time to see the setup, action and result.
5. Check player IDs, team names, champions and scores against the audio. Replay uncertain words with their surrounding sentences. Correct transcription errors while preserving the approved script.

## Align two voiceovers

Choose a reference track. Compare the first line, midpoint, major turns and final line. A previous project used 0.3 seconds as a prompt to listen again. Use the current project's tolerance. Only adjust silence when the edit allows it. Flag any change that would cut speech or alter its speed.

Use integer frames with inclusive starts and exclusive ends. For each pause, store its source second, first output frame and duration in frames. Round the original time multiplied by fps, then add the lengths of earlier pauses once.

At 60 fps, insert 150 frames at 139.95 seconds and 120 frames at 146.95 seconds. The second pause starts at frame 8,967. The next line can start at 9,087. At 48 kHz and 60 fps, each frame spans 800 samples. At fractional rates, calculate sample positions from absolute boundaries to avoid cumulative rounding.

Keep captions and effect tails clear of intentional pauses. If the cut retains crowd audio, review that track separately. Check effect starts against the first visible motion and listen for clipped peaks or masked speech.

For a shared picture master, render the silent picture once and mux each voice track separately. If one version has its own edit, validate its timeline separately.

## Reuse the visual design

Keep chapter-specific shots, captions, cues, numbers and watermarks separate from shared frames, notes and progress markers. Test earlier chapters after adding a visual variant.

A previous 1920 × 1080 layout used a 1798 × 1000 picture window near (61, 53). Keep the clock, faces, decisive action and subtitles clear of the paper frame. Use notes for context such as a date, score or source. Reduce overlays during busy fights.

Give each beat one primary movement. At 60 fps, try a six-pixel subtitle rise over ten frames or a 22-frame overlap at a cut. Preserve elapsed time when changing frame rates. Overlapping source clips still need continuous output coverage.

## Investigate a flash

- Save the failing frame range and frame rate. Compare the frame edges, picture center and stable note area. Step through five frames on either side of the fault. Check the same source crop, timing and speed before attributing a flash to the edit.
- Change one variable at a time. Check layer order, file paths, loading and boundary frames. In an earlier chapter, a 420-frame regression sample went from 13 flagged frames to zero. The full 17,793-frame chapter was then reviewed. Those are historical observations, not benchmarks for a new edit.
- Decode the delivery file. Inspect the opening, closing, transitions and densest sections. Check timestamps, unexpected repeats, black frames, audio tails and version labels. Listen to dialogue on both sides of each pause.
- Reuse unchanged renders. Include asset version, source range, playback speed, template and export settings in cache keys. Keep temporary files separate from original media.

## Run the optional checks

Use Python 3.10 or later. Run only the checks that are missing for the current revision.

```sh
python scripts/check_cut.py examples/film.json --fps 60 --gaps examples/gaps.json --sfx examples/sfx.json
```

- `film.json` has a frame count in `duration`, shots in `cuts` with `from` and `duration`, captions as start/end/text triples, and gaps as start/length pairs.
- `--gaps` reads a `gaps` array with `source_second`, `output_frame` and `duration_frames`. The checker verifies the cumulative shift.
- `--sfx` reads cue objects with `frame`. Supply `duration_frames` to check tails as well.
- `--pair original.mp4 alternate.mp4` requires FFmpeg and ffprobe. It checks stream identity, frame counts, frame rates and duration. A difference between audio streams still requires a listening check.
