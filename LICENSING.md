# Licensing and attribution

Copyright (c) 2026 1665740435-Mantou

The copyright holder licenses the original project code in the files listed below under the [MIT License](LICENSES/MIT.txt), subject to the exclusions on this page. This includes earlier and newly added code, whether written directly or with AI assistance, to the extent the holder has the right to license it.

The list applies even where a file has no SPDX header. A listed file can contain excluded material. Include the MIT copyright and permission notice with copies or substantial portions of the covered code. Preserve all existing notices.

## Covered source files

Paths are relative to the repository root. Only the listed paths are included.

### Timeline and stream checker

- [`scripts/check_cut.py`](scripts/check_cut.py)

### Command-line tests

- [`tests/test_cli.py`](tests/test_cli.py)

## Scope limits

Files outside the list receive no new license here. This includes the documentation, repository metadata, CI workflows and JSON configuration. Third-party and unverified external code, dependencies, data and fixtures, identity marks, fonts, artwork, images, audio, video and other media are excluded even when embedded in a listed file. MIT covers the test logic. Test inputs and generated media stay outside the grant.

Imports, builds and bundled copies do not extend this grant. Existing licenses and copyright notices continue to apply. No trademark or endorsement rights are granted.

## Editing materials and inputs

The grant covers the checker and its test code, including the stream checks. The editing guide `SKILL.md`, the agent description `agents/openai.yaml` and all four JSON inputs under `examples/` (`film.json`, `gaps.json`, `pickup.json` and `sfx.json`) are outside the source list.

Example captions, timing data, generated test clips and audio samples remain separate. No footage, voice, performance, likeness, player identity, game branding or font rights are granted.

## External tools

The checker uses the Python standard library. The optional stream comparison invokes a separately installed FFmpeg and ffprobe. Their licenses and codec configuration belong to the selected distribution. The integration test creates and removes temporary constant-color pictures and synthetic sample values.
