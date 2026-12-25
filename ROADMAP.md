# Version and roadmap

This work is unreleased. Use the commit ID when reporting a result. For a future release, use semantic versioning. Reserve major changes for incompatible behavior, minor changes for compatible features and patches for compatible fixes. Record migrations and verification steps before tagging.

## Current behavior

The checker accepts integer edit frames and rational frame rates. Preserve the meanings of JSON keys, the start-inclusive and end-exclusive convention, and nonzero failure exits. Stream comparison assumes two edits share the same encoded picture stream.

## Next work

1. Add a 30000/1001 fixture with multiple pauses and verify that each source boundary is rounded only once.
2. Improve probe diagnostics for missing stream duration and variable frame rate. Test a container without a declared frame count.
3. Before packaging the guide and agent description with the MIT-licensed checker, document separate permissions for those materials.
