# blood-audio-metadata

An audio metadata and audio properties reader library written in [Blood](https://github.com/anomalyco/blood) (package name: `audio-metadata`, namespace: `audio_metadata`).

> **Attribution:** This library is a Blood port of the reading side of [lofty-rs](https://github.com/Serial-ATA/lofty-rs). Tag writing is deferred for a future release.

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

## Usage

### Reading from a file path

```blood
let file = audio_metadata.read_from_path("song.flac")?
let props = file.properties

if file.primary_tag() is .Some(tag) {
    let title = tag.title()
    let artist = tag.artist()
    let album = tag.album()
    let track = tag.track()
    let year = tag.year()
}
```

### Reading from bytes with content-based detection

```blood
let file = audio_metadata.read_from_bytes(raw_bytes)?
```

### Custom parse options

```blood
let opts = audio_metadata.ParseOptions.new()
    .with_read_properties(false)
    .with_read_cover_art(false)
    .with_parsing_mode(.Strict)

let file = audio_metadata.Probe.open("track.mp3")?
    .with_options(opts)
    .guess_file_type()
    .read()?
```

## Development

```sh
blood check
blood test
blood lint
```

## Credits

Ported from [Serial-ATA/lofty-rs](https://github.com/Serial-ATA/lofty-rs) (dual-licensed MIT / Apache-2.0). Test audio fixtures are drawn from `lofty-rs`.
