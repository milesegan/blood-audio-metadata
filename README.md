# blood-audio-metadata

A library for reading audio properties and reading, writing, and removing tags in [Blood](https://github.com/anomalyco/blood) (package and namespace: `audio_metadata`).

> **Attribution:** This library is a Blood port of [lofty-rs](https://github.com/Serial-ATA/lofty-rs) by [Serial-ATA](https://github.com/Serial-ATA) and contributors. See [License](#license).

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

## Installation

```sh
blood pkg add https://github.com/milesegan/blood-audio-metadata.git --name=audio_metadata --branch=main --caps=.Fs
```

The `.Fs` capability is for the functions that take a path.

## Usage

Each operation takes bytes, and has a `_file` form that takes a path:

| Bytes | Path | Purpose |
|---|---|---|
| `read(data)` | `read_file(path)` | Read properties and tags |
| `edit(data) { tag => .. }` | `edit_file(path) { tag => .. }` | Change some fields and keep the rest |
| `tag.write(data)` | `tag.write_file(path)` | Replace a whole tag |
| `remove_tag(data, tag_type)` | `remove_tag_file(path, tag_type)` | Remove a tag |

### Reading

```blood
let file = audio_metadata.read_file("song.flac")?
let rate = file.properties.sample_rate

if file.primary_tag() is .Some(tag) {
    let title = tag.title()
    let composer = tag.text(.Composer)
    let artists = tag.texts(.TrackArtist)
    let year = tag.year()
}
```

Apart from `duration`, properties are `Option`s, and `.None` when the file does not state them. `title()` and `text(key)` borrow the first value from the tag, so use `.to_owned()` to keep one after the tag changes. `texts(key)` copies every value. `items()` lists all keyed values, including URLs and binary data. Pictures and ratings are in `tag.pictures` and `tag.ratings`.

Use `for_each_text` to borrow every text value of a key. Use `for_each_item` to include locators, binary values, and details such as a comment's language and description.

```blood
let artists = ""
tag.for_each_text(.TrackArtist) { artist =>
    if !artists.is_empty() { artists.push(", ") }
    artists.push(artist)
}

let english_comments: u64 = 0
tag.for_each_item(.Comment) { item =>
    if item.language == ['e', 'n', 'g'] { english_comments += 1 }
}
```

Both methods use the same key matching as `get_view`, preserve order and duplicates, and skip the callback when there are no matches. The callback borrows each value for the duration of the call. Clone any value you want to keep. A fallible callback stops traversal on its first failure and passes it back to the caller, as in `tag.for_each_text(.TrackArtist) { artist => index.add(artist)? }?`.

Give options as labels:

```blood
let file = audio_metadata.read_file("track.mp3", pictures: false, mode: .Strict)?
```

The format comes from the file's contents. The path functions use the extension when the contents have no signature. If you already know the format, call `read_as(data, file_type)`. To identify a format without reading the file, call `detect(data)`.

```blood
if audio_metadata.detect(data) is .Some(file_type) {
    let support = file_type.tag_support(.Id3v2)
    if support.is_writable() {
        // The format can store ID3v2 tags.
    }
}
```

`FileType.from_path(path)` and `FileType.from_ext(ext)` identify a format from a name, and `FileType.primary_tag_type()` gives the tag type most software uses for that format.

A file can contain more than one tag. `file.tags` lists them in file order with at most one of each type; `file.tag(tag_type)` returns a specific tag, `file.has_tag(tag_type)` checks for one, and `primary_tag()` returns the type most software uses for the format.

```blood
if file.tag(.Id3v1) is .Some(legacy) {
    let legacy_title = legacy.title()
}
```

`ReadOptions` controls what is decoded and how strictly. Pass individual fields as labels:

| Field | Default | Meaning |
|---|---|---|
| `properties` | `true` | Read audio properties |
| `tags` | `true` | Read metadata tags |
| `pictures` | `true` | Read embedded pictures as part of the tags |
| `mode` | `.BestAttempt` | `.Strict` fails on any damage; `.BestAttempt` skips unreadable fields; `.Relaxed` recovers whenever the rest stays readable |
| `max_junk_bytes` | `1024` | How far to look for the first MPEG or AAC frame |
| `max_allocation_size` | `16_777_216` | Largest single field in bytes; `0` disables the configured limit |
| `implicit_conversions` | `true` | Translate older fields such as ID3v2.3 dates and numeric genres |

`read_file` maps the file, so it loads only the parts that it needs. Some formats need a scan of the stream for the duration, which loads the whole file for raw AAC. The path must name a regular file or a symlink to one.

Nothing may write to the file during the call. On Linux, shortening it can crash the process, and Blood cannot catch that. Replacing the file by renaming another over it is safe. If something could write to the file, such as a download, read the bytes yourself. `read` does not know the extension, so use `read_as` for contents without a signature:

```blood
let file = audio_metadata.read(std.sys.Fs.read("song.flac")?)?
```

### Audio properties

`Properties` holds `duration`, `overall_bitrate`, `audio_bitrate`, `sample_rate`, `bit_depth`, `channels`, and `channel_mask`. Every field except `duration` is an `Option`, because a file may not state it; `Properties.duration_ms()` returns the duration in milliseconds.

`ChannelMask` describes which speakers the channels feed. Build one with `ChannelMask.of(speakers)`, `ChannelMask.mono()`, or `ChannelMask.stereo()`, test it with `contains(mask, speaker)`, or convert an Opus channel count with `ChannelMask.from_opus_channels(count)` and an MPEG-4 channel configuration with `ChannelMask.from_mp4_channels(code)`. The `Speaker` enum names the speaker positions.

### Pictures and ratings

Pictures live in `tag.pictures` and ratings in `tag.ratings`:

```blood
let picture = audio_metadata.Picture {
    picture_type: .CoverFront,
    mime_type: .Some(.Png),
    description: .Some("Cover"),
    data: png_bytes.to_vec()
}
tag.pictures.push(picture)
```

`Picture.mime_type` may be `.None`; writing then detects the type from the data with `MimeType.detect(data)`. `PictureInfo.from_bytes(data)` reads the dimensions and color details of a PNG or JPEG image for formats that store them. `MimeType.from_str` and `MimeType.ext` convert between MIME type names and usual extensions.

### Editing

```blood
audio_metadata.edit_file("song.flac") { tag =>
    tag.set_title("New title")
    tag.set_track(3)
    tag.set_year(2024)
    tag.set_text(.Custom { name: "MY_FIELD" }, "value")
    tag.remove(.Comment)
}?

audio_metadata.edit_file_as("song.mp3", .Id3v1) { tag =>
    tag.set_title("Legacy title")
}?
```

`edit` and `edit_file` change the file type's primary tag, or create it. The `_as` forms choose another tag type. An edit keeps the fields that you do not touch, including private ID3v2 frames and unknown MP4 atoms, within the [limits of the writers](#limits). To make sure of that, it reads the tag in `.Strict` mode, so a damaged file that `read` accepts can fail to edit.

A failure in the callback reaches the caller. When anything fails, or the callback changes nothing, the file stays as it was. Otherwise the whole file is replaced atomically. The new contents are flushed to the disk first, so a power cut leaves the destination as either the old file or the new one; a temporary file beside it may remain. Editing and writing hold both the old and the new file in memory. Symlinks are refused, and other hard links keep the old contents. The new file keeps the permissions, but not the creation date or extended attributes such as Finder tags.

`set_text` replaces every value of a key, and `push_text` adds one.

`set_track`, `set_track_total`, `set_disc` and `set_disc_total` take `std.NonZeroU32`. Positive literals work directly. For a dynamic `u32`, use `std.NonZeroU32.check(input)` and handle `.None` for zero. Each writer still checks its format’s limits.

The getters return `Option<u32>` and preserve stored zeros. Use `tag.remove(.TrackNumber)` to clear a track number or `tag.set_text(.TrackNumber, "0")` to store an explicit zero in a format that supports it.

### Custom fields

`.Custom` names a field that has no shared key. It works for ID3v2 `TXXX` frames, Vorbis comments, APE items, RIFF INFO IDs and iTunes freeform atoms. A freeform atom from another vendor is named `----:vendor:name`. Letter case is ignored. A name that does have a shared key becomes that key, so `.Custom { name: "TITLE" }` in a Vorbis comment is the same as `.TrackTitle`.

### Dates, ratings, and play counts

These types cannot hold invalid values, so setting them cannot fail:

```blood
tag.set_date(audio_metadata.Timestamp.from_date(2024, 6, 3)?)
tag.ratings.push(audio_metadata.Rating { email: .Some("me@example.org"), stars: .Some(4) })
```

`Year` is at most 9999 and `Stars` is 1 to 5. For a number known only at run time, use `Year.check(n)` or `Stars.check(n)`, which return an `Option`. `Timestamp.from_date` fails for a day that the month does not have.

`tag.date()` takes a zero month or day as unknown, so `1998-00-00` is the year 1998.

Only ID3v2 stores play counts. Vorbis comments store ratings and the email when given as `RATING:<email>`. WAV and MP4 store the stars but not who gave them. ID3v1, APE and AIFF text tags cannot hold ratings, so writing one fails.

### Replacing a whole tag

```blood
let tag = audio_metadata.Tag.new(.Id3v2)
tag.set_title("First track")
tag.set_track(1)
let updated = tag.write(mp3_bytes)?
let smaller = audio_metadata.remove_tag(updated, .Id3v1)?
```

`write` replaces the tag of the same type and keeps tags of other types. Writing an empty tag removes it, except that Ogg keeps its required vendor text. `tag.with_type(tag_type)` converts a tag so that you can copy it to another format.

### Limits

- ID3v2 tags are written as version 2.4, and APE tags as version 2.
- ID3v1 cuts long text to its fixed fields and holds only Latin-1. An edit drops a genre number that has no name.
- MP4 files must be unfragmented and use iTunes metadata.
- FLAC and Ogg picture dimensions are read from the image again, and written as zero unless it is a PNG or JPEG.
- ID3v2.2 frames that have no version 2.4 equivalent stop an edit instead of being lost.
- An ID3v2 date that is not in the standard form, such as `1998-00-00` or `2024-06-03 14:08:22`, stops an edit.
- APE tags with read-only items are refused. The writer places APE tags before a Lyrics3v2 trailer when its six-digit size points back from the footer to `LYRICSBEGIN`.
- The vendor string of FLAC and Ogg files reads as `.EncoderSoftware` when there is no `ENCODER` comment. It cannot be changed, and `with_type` leaves it out.

### Handling failures

The former `audio_metadata.Error` is split into three types. Catch a variant when you need a specific case, and use `_ => ?` to propagate everything else.

| Failure | What to do |
|---|---|
| `ReadError` | Check the input or retry a strict read in a more permissive mode. This includes unknown formats, malformed data, invalid text, dates and pictures. |
| `WriteError` | Change the edit, tag type or target path. `ValueTooLarge` means the on-disk field cannot hold the value. |
| `LimitExceeded { requested, limit }` | Skip the file or raise `max_allocation_size` when reading trusted input. Both fields are byte counts. For compressed frames, `requested` can be a lower bound. |

`read`, `read_as` and `read_file` can raise `ReadError` and `LimitExceeded`. Writers and editors can also raise `WriteError` because they validate the source before applying changes. Path operations add `std.sys.IoError`. Edits propagate the callback's own failures unchanged.

The default per-field allocation limit is 16 MiB. Zero disables the configured limit. No read mode recovers from `LimitExceeded`. The old `TooLarge` case is now either `LimitExceeded` or `WriteError.ValueTooLarge` depending on which limit was hit.

```blood
let recognized = try {
    let _ = audio_metadata.read_file(path)?
    true
} catch {
    audio_metadata.ReadError.UnknownFormat => false
    _ => ?
}
```

`UnsupportedTag` means that the format cannot store that type of tag. `UnsupportedContent` means that the tag type cannot store one of the values, and says which.

### Recovery diagnostics

Readers use `needs { audio_metadata.Diagnostics }`. Add that service to helpers that call them, alongside `std.sys.Fs` for paths. The default layer in `main` is `Diagnostics.Ignore`. In tests, provide a layer explicitly. Writers and edits handle their internal reads themselves.

```blood
provide { audio_metadata.Diagnostics.Collect } {
    let file = audio_metadata.read(data)?
    let issues = audio_metadata.DiagnosticLog.take()
}
```

`take()` drains this scope's log in encounter order. Each `Diagnostic` is either `.Skipped` for discarded data or `.Recovered` for a fallback such as preserving an invalid date as text. Both carry a `context` string and the underlying `ReadError` in `reason`. Choosing to omit pictures or tags does not produce a warning. Strict reads propagate failures directly.

For streaming reports, implement `Diagnostics.report(issue: Diagnostic)` in your own layer. The service cannot suppress failures or change the read mode.

### Format-specific readers

Each format has its own namespace with a `File`, its `Properties` and `read`. `audio_metadata.ogg` has `read_vorbis`, `read_opus` and `read_speex` instead. Use these for native frames, atoms and codec details, and convert the result when you want the shared model:

```blood
let mp3 = audio_metadata.mpeg.read(data)?
let layer = mp3.properties.layer
let file = audio_metadata.AudioFile.from_mpeg(move mp3)
```

## API and layout

Start with the `audio_metadata` namespace for reading files, editing tags, and saving changes. Use the format-specific namespaces when you need native frames, atoms, or codec properties. The helpers in `audio_metadata.internal` can change between releases.

| Location | Responsibility |
|---|---|
| `lib.blood`, `write.blood` | Public read, edit and write entry points, format dispatch, and atomic saves |
| `file.blood`, `probe.blood`, `properties.blood`, `options.blood`, `error.blood`, `diagnostics.blood` | File types, detection, audio properties, parse options, failures and recovery reports |
| `metadata/` | Generic tags, items, field mappings, pictures, timestamps, and ratings |
| `formats/` | Container readers, audio properties, conversions to the shared types, and file rewriting. WAV and AIFF share chunk handling in `chunks.blood`. Formats with leading or trailing tags share `stream.blood`. |
| `tags/` | Readers, conversions and encoders for ID3v1, ID3v2, APE, MP4 ilst, and Vorbis comments |
| `internal/` | Byte cursors, text decoding, arithmetic, Lyrics3 detection, and recovery reporting |
| `tests/` | Per-format reading, writing, and regression tests, shared fixture helpers, and cross-format tests. `lossless_tests.blood` checks that edits keep other fields. |

For example, `tags/mp4_ilst/write.blood` encodes the metadata. `formats/mp4/write.blood` puts it into the file and adjusts audio chunk offsets. Both use private functions in `audio_metadata` so the public writer can call them without exposing encoding helpers.

## Development

Run `make check` from the package root (requires Blood and Python 3). This is the default verification command. It runs the compiler checks, lint with naming checks enabled, and the test suite with both guard orientations. Any compiler or lint warning fails the command. GitHub Actions runs it on Linux (x86_64 and arm64) for every push and pull request.

The package pins Blood `0.0.30` in `package.blood`. Blood 0.0.30 runs lint separately from `blood check`; use `make check` for the complete warning policy. The path functions need `std.sys.Fs` from the caller. Nothing else touches the host.

The test suite includes seeded property and differential tests, `verify` model checks for edits, cursor parsing and save recovery, and the `std.sim.sim_fs_cut_sweep` crash-cut test in `tests/save_tests.blood`, which cuts every filesystem edge and power-loss seed of a save and checks that the destination is always the old or new file. Run `make campaign` to repeat the `@tag("campaign")` tests in release mode over an extended seed range; override it with `SEEDS=START:COUNT`. After changing the public API, run `blood lint --dead`.

Run `blood bench` to measure detection, properties-only and full reads, large ID3v2 tags, cover art, identity and single-field edits, and MP4 chunk offset updates. The benchmarks build synthetic inputs before timing starts. The regular test suite checks allocation and copy budgets independently of timing.

## License

Licensed under either of the [Apache License, Version 2.0](LICENSE-APACHE) or the [MIT license](LICENSE-MIT), at your option.

This library is a modified version of [Serial-ATA/lofty-rs](https://github.com/Serial-ATA/lofty-rs), translated from Rust to Blood and redesigned. It uses the same two licenses, and the license files keep the copyright notices of lofty-rs. The test audio files also come from lofty-rs; see [tests/assets/README.md](tests/assets/README.md) for file-level provenance and attribution, including test data that originated in [TagLib](https://github.com/taglib/taglib).
