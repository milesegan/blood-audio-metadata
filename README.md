# blood-audio-metadata

A library for reading audio properties and reading, writing, and removing tags in [Blood](https://github.com/anomalyco/blood) (package name: `audio-metadata`, namespace: `audio_metadata`).

> **Attribution:** This library is a Blood port of [lofty-rs](https://github.com/Serial-ATA/lofty-rs).

## Supported Formats

| File Format | Metadata Format(s) |
|---|---|
| AAC (ADTS) | `ID3v2`, `ID3v1` |
| AIFF / AIFC | `ID3v2`, `AIFF Text Chunks` |
| APE (Monkey's Audio) | `APE`, `ID3v2`, `ID3v1` |
| FLAC | `Vorbis Comments`, `ID3v2` |
| MP4 / M4A (AAC, ALAC, ALS, FLAC) | `iTunes-style ilst` |
| MPEG (MP1, MP2, MP3) | `ID3v2`, `ID3v1`, `APE` |
| Musepack (SV4–SV8) | `APE`, `ID3v2`, `ID3v1` |
| Ogg Opus | `Vorbis Comments` |
| Ogg Speex | `Vorbis Comments` |
| Ogg Vorbis | `Vorbis Comments` |
| WAV (RIFF) | `ID3v2`, `RIFF INFO` |
| WavPack | `APE`, `ID3v1` |

All listed combinations support writing except legacy ID3v2 on APE, FLAC, and Musepack, and ID3v1 on Musepack. These can be read and removed. Check `file_type.tag_support(tag_type).is_writable()` before adding a tag.

## Usage

### Reading from a file path

```blood
let file = audio_metadata.open("song.flac")?
let props = file.properties

if file.primary_tag() is .Some(tag) {
    let title = tag.title()
    let artist = tag.artist()
    let album = tag.album()
    let track = tag.track()
    let year = tag.year()
}
```

Text accessors such as `title()` and `text(.Composer)` return `Option<view str>`. Use `.to_owned()` on the unwrapped view to keep a string after the tag changes. `texts(key)` collects owned strings. `binary(key)` borrows the first binary value, while `to_bytes(key)` copies the first value, encoding text and locators as UTF-8.

### Reading from bytes with content-based detection

```blood
let file = audio_metadata.read(raw_bytes)?
```

Both readers return an `AudioFile` with `Properties` and tags. Use `open_with(path, options)` or `read_with(bytes, options)` for custom settings. For a known container, use `read_as(bytes, .Mpeg, options)`. To identify the format alone, use `detect(bytes)` or `detect_with_limit(bytes, max_junk_bytes)`. Path reads use the extension when available and inspect the content for ambiguous Ogg files.

### Editing and saving tags

Use `edit` to update the primary tag or create it if missing. Use `edit_as` to select a specific writable tag type.

```blood
audio_metadata.edit("song.flac") { tag =>
    tag.set_title("New title")
    tag.set_artist("New artist")
    tag.set_track(3)
    tag.set_year(2024)?
    tag.remove(.Comment)
}?

audio_metadata.edit_as("song.mp3", .Id3v1) { tag =>
    tag.set_title("Legacy title")
}?
```

An edit reads the file once, detects the container from its bytes with the extension as a fallback, and passes a mutable tag to the callback. Edits use strict parsing to avoid overwriting metadata skipped by a best-effort read. A file that opens successfully may therefore fail to edit. A callback failure propagates to the caller. Failed callbacks, encoding errors, and unchanged tags leave the original bytes untouched. Changing `tag.tag_type` inside the callback fails with `ChangedTagType`.

Use `set_album`, `set_genre`, `set_comment`, `set_track_total`, `set_disc`, and `set_disc_total` for other common fields. `set_date(timestamp)?` validates the timestamp before it replaces the recording date and clears any separate year. `set_year(year)?` replaces the whole date with a four-digit year and rejects values above 9999.

`set_text` replaces every value for a key. Use `push_text` to append a value and `push_picture` to add artwork. For an independently constructed tag, `tag.save(path)?` replaces the selected tag in a file. To keep an owned copy of an existing tag, use `.to_owned()` on the view returned by `primary_tag()` after unwrapping it.

Path operations require `std.sys.Fs`. Saving reads the entire file and atomically replaces the regular file at that path using a sibling temporary file. Symlinks are rejected. Other hard links still point to the previous file.

### Writing and removing tags in memory

```blood
let tag = audio_metadata.Tag.new(.Id3v2)
tag.set_title("First track")
tag.set_track(1)
tag.set_track_total(12)
let updated = tag.write(mp3_bytes)?
let without_legacy = audio_metadata.TagType.Id3v1.remove_from_bytes(updated)?
```

Use `tag.write_as(data, file_type)` for an explicit container and `TagType.remove_from_path(path)` on a specific tag type for file removal. An empty tag also removes that type. Ogg retains its mandatory vendor packet.

Each write replaces the **entire selected tag** and keeps other tag types. Fields the generic reader cannot represent, and artwork skipped by parse options, will be lost when replacing that tag. Writers emit ID3v2.4, APEv2, or the container's native metadata. ID3v1 uses fixed-width Latin-1 fields and truncates long text. MP4 writing supports unfragmented files with iTunes metadata. Replacing or removing an APE tag with read-only items returns an error. Duplicate values that conflict in a single-value field may also return an error.

### Handling failures

In-memory operations can fail with `audio_metadata.Error`. Path operations also propagate `std.sys.IoError` unchanged. Match the failure directly and propagate other cases with `_ => ?`.

```blood
let recognized = try {
    let _ = audio_metadata.open(path)?
    true
} catch {
    audio_metadata.Error.UnknownFormat => false
    _ => ?
}
```

`UnsupportedTag` carries the file and tag types for an unsupported combination. `UnsupportedContent` means the writer cannot represent or replace the supplied content.

### Custom parse options

```blood
let opts = audio_metadata.ReadOptions {
    properties: false,
    cover_art: false,
    mode: .Strict,
}
let file = audio_metadata.open_with("track.mp3", opts)?
```

### Format-specific readers

Each container format lives in a flat, non-stuttering namespace (`audio_metadata.<format>.File`, `.Properties`, `.read`; `audio_metadata.ogg` groups Vorbis, Opus, and Speex via `read_vorbis`, `read_opus`, and `read_speex`):

```blood
let flac = audio_metadata.flac.read(raw_bytes, audio_metadata.ReadOptions {})?
let wav = audio_metadata.wav.read(wav_bytes, audio_metadata.ReadOptions {})?
```

## API and layout

Start with the `audio_metadata` namespace for reading files, editing tags, and saving changes. Use the format-specific namespaces when you need native frames, atoms, or codec properties. The helpers in `audio_metadata.internal` can change between releases.

| Location | Responsibility |
|---|---|
| `lib.blood`, `write.blood` | Public read and write entry points, format dispatch, and atomic saves |
| `file.blood`, `probe.blood`, `properties.blood`, `options.blood`, `error.blood` | File types, detection, audio properties, parse options, and errors |
| `metadata/` | Generic tags, items, field mappings, pictures, timestamps, and ratings |
| `formats/` | Container readers, audio properties, and file rewriting. WAV and AIFF share chunk handling in `chunks.blood`. Formats with leading or trailing tags share `stream.blood`. |
| `tags/` | Readers and encoders for ID3v1, ID3v2, APE, MP4 ilst, and Vorbis comments |
| `internal/` | Byte cursors, text decoding, arithmetic, and Lyrics3 detection |
| `tests/` | Per-format reading, writing, and regression tests, shared fixture helpers, and cross-format tests |

For example, `tags/mp4_ilst/write.blood` encodes the metadata. `formats/mp4/write.blood` puts it into the file and adjusts audio chunk offsets. Both use private functions in `audio_metadata` so the public writer can call them without exposing encoding helpers.

## Development

Run `make check` from the package root (requires Blood and Python 3). This is the default verification command. It runs the compiler checks, lint with naming checks enabled, and the test suite with both guard orientations. Any compiler or lint warning fails the command.

Blood 0.0.23 runs lint separately from `blood check`. Use `make check` for the complete warning policy. The library has no ambient host capabilities. Callers supply filesystem access for path reads and writes, and tests have filesystem access for fixtures.

## Credits

Ported from [Serial-ATA/lofty-rs](https://github.com/Serial-ATA/lofty-rs) (dual-licensed MIT / Apache-2.0). Test audio fixtures are drawn from `lofty-rs`.
