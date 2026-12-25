# Contributing to the cut checker

The timeline checker is a Python 3.10+ script with no pip dependencies. Run `python -m unittest discover -s tests -v` and both README examples from this directory. Use a Python 3 launcher appropriate for your system.

## Reproduce a boundary

1. Copy `examples/pickup.json` to a temporary directory. Leave the picture cuts overlapping and move the end of the first caption from 12 to 13.
2. Run the checker with `--fps 30 --json`. The extra frame intersects the pause and must fail with an empty stdout stream. An end of 12 must still pass.
3. Add a comparable case to `tests/test_cli.py`. Include both the accepted and rejected boundary. Keep integer frame indices separate from fractional source seconds.

For media checks install FFmpeg and ffprobe and confirm the picture-match test runs. Its temporary inputs contain no recorded footage. Report any skipped test explicitly. For guide changes, distinguish checks the tool enforces from editorial decisions that require a person.

## Review and rights

Use a focused branch. Explain the observed problem, why the fix works and which checks you ran. Add only material you have permission to contribute. Identify the author, source and terms for any new file or dependency. Keep existing notices. Follow [the file-level license list](LICENSING.md) and use [private reporting](SECURITY.md) for sensitive issues.
