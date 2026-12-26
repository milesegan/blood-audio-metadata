This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).
Run `make check` before finishing. It enforces warnings as errors, runs lint and tests both guard orientations.
Run `blood lint --dead` after changing the public API. It lists public functions that nothing uses, tests included.

- The shared types and entry points are in `audio_metadata`. Each format and tag type has its own namespace, and `convert.blood` files turn its types into the shared ones. See the layout table in `README.md`.
- Tests are in the `audio_metadata` namespace too, so a `priv` helper there must not share a name with a test helper.
- An edit must keep every field it does not change, or fail. Keep a field with no shared key in `Tag.native`, make `.Strict` reads fail on anything they would drop, and add a test to `tests/lossless_tests.blood`.
- Use a refinement type where a wrong value is a caller's mistake. Keep plain integers for numbers read straight from files.
- Update `README.md` when the public API or a writer's limits change.
