"""Read-only checks for chapter timelines and two voiceovers sharing a video stream."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def frame(value):
    require(type(value) is int and value >= 0, f"Expected a nonnegative integer frame index, got {value!r}")
    return value


def timeline(film, fps, source=None, cues=None):
    require(isinstance(film, dict), "Film must be an object")
    for field in ("cuts", "gaps", "captions"):
        require(isinstance(film.get(field), list), f"{field} must be a list")
    if source is not None:
        require(isinstance(source, dict) and isinstance(source.get("gaps"), list),
                "Source gaps must be a list")
    if cues is not None:
        require(isinstance(cues, list), "Sound effects must be a list")
    total = frame(film["duration"])
    require(total > 0 and fps > 0, "Frame count and frame rate must be positive")
    end = 0
    for cut in sorted(film["cuts"], key=lambda c: c["from"]):
        a = frame(cut["from"])
        b = a + frame(cut["duration"])
        require(a < b <= total, f"Empty or out-of-bounds shot [{a},{b})")
        require(a <= end, f"Missing footage [{end},{a})")
        end = max(b, end)
    require(end == total, f"Missing footage at the end [{end},{total})")
    gaps = []
    for a, n in film["gaps"]:
        a, n = frame(a), frame(n)
        require(n > 0 and a+n <= total and (not gaps or a >= sum(gaps[-1])),
                f"Invalid or overlapping pause {a} + {n}")
        gaps.append((a, n))
    if source is not None:
        shift = 0
        declared = []
        for row in source["gaps"]:
            t = Fraction(str(row["source_second"]))
            require(t >= 0, "Negative source time")
            start = int(t * fps + Fraction(1, 2)) + shift
            n = frame(row["duration_frames"])
            require(frame(row["output_frame"]) == start,
                    f"Source time {t}s requires a pause at frame {start}")
            declared.append((start, n))
            shift += n
        require(declared == gaps, "Source pauses do not match the edit")

    def check_range(a, b, label):
        require(a < b <= total, f"{label} has an invalid interval [{a},{b})")
        for g, n in gaps:
            require(b <= g or a >= g+n, f"{label} [{a},{b}) overlaps pause [{g},{g+n})")

    prev = 0
    for a, b, line in film["captions"]:
        a, b = frame(a), frame(b)
        require(a >= prev, f"Overlapping or out-of-order captions at frame {a}")
        require(isinstance(line, str) and line.strip(), f"Empty caption at frame {a}")
        check_range(a, b, "Caption")
        prev = b
    for cue in cues or []:
        require(isinstance(cue, dict), "Expected an object for each sound cue")
        a = frame(cue["frame"])
        check_range(a, a + frame(cue.get("duration_frames", 1)), "Sound effect")
    return total


def output(*cmd):
    return subprocess.check_output(cmd, stdin=subprocess.DEVNULL, text=True, encoding="utf-8")


def probe(path, frames, fps):
    path = str(Path(path).resolve(strict=True))
    streams = json.loads(output("ffprobe", "-v", "error", "-of", "json", "-show_entries",
                               "stream=codec_type,width,height,avg_frame_rate,nb_frames,duration",
                               path))["streams"]
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    require(v and a, f"{path} missing audio or video stream")
    require(Fraction(v["avg_frame_rate"]) == fps, f"{path} incorrect frame rate")
    count = v.get("nb_frames", "N/A")
    if count == "N/A":
        count = output("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                       "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path).strip()
    require(int(count) == frames, f"{path} has {count} frames, expected {frames}")
    for stream in (v, a):
        require(abs(Fraction(stream["duration"]) * fps - frames) <= 1,
                f"{path} {stream['codec_type']} differs by more than one frame")

    def digest(selector):
        return output("ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", selector,
                      "-c", "copy", "-f", "hash", "-hash", "sha256", "-").strip()
    return (v["width"], v["height"], digest("0:v:0")), digest("0:a:0")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("film")
    ap.add_argument("--fps", type=Fraction, default=Fraction(60))
    ap.add_argument("--gaps")
    ap.add_argument("--sfx")
    ap.add_argument("--pair", nargs=2, metavar=("VOICE_A", "VOICE_B"))
    ap.add_argument("--json", action="store_true", help="Print one JSON report after all checks pass")
    args = ap.parse_args()
    film = read(args.film)
    cues = read(args.sfx) if args.sfx else None
    source = read(args.gaps) if args.gaps else None
    require(not args.gaps or source is not None, "Source gaps must be an object")
    require(not args.sfx or cues is not None, "Sound effects must be a list")
    count = timeline(film, args.fps, source, cues)
    result = dict(frames=count, fps=str(args.fps), shots=len(film["cuts"]),
                  captions=len(film["captions"]), pauses=len(film["gaps"]),
                  pause_frames=sum(n for _, n in film["gaps"]),
                  sound_effects=len(cues) if cues is not None else None,
                  picture_match=None)
    if args.pair:
        (v1, a1), (v2, a2) = [probe(p, count, args.fps) for p in args.pair]
        require(v1 == v2, "Different frame sizes or video streams. Check whether both cuts should share a picture master.")
        require(a1 != a2, "Identical audio streams. Check the selected voiceovers.")
        result["picture_match"] = True
    if args.json:
        print(json.dumps(result))
        return
    print(f"Timeline passed with {count} frames, {len(film['cuts'])} shots, "
          f"{len(film['captions'])} captions, {len(film['gaps'])} pauses")
    if cues is not None:
        print(f"Checked {len(cues)} sound effects, {sum('duration_frames' not in c for c in cues)} with start times only")
    if args.pair:
        print(f"Picture match passed at {v1[0]}×{v1[1]} with distinct audio streams")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, IndexError, ValueError, ZeroDivisionError,
            subprocess.CalledProcessError) as exc:
        sys.exit(f"Invalid input or failed check — {exc}")
