# Test asset attribution

The audio fixtures in this directory are copied from or adapted from the
[Serial-ATA/lofty-rs](https://github.com/Serial-ATA/lofty-rs) test suite.

- Upstream repository: <https://github.com/Serial-ATA/lofty-rs>
- Source revision used for this copy: `66cfb9ab50f04532f1dc99db18f71d1ca7036020`
- Upstream license: MIT OR Apache-2.0
- Copyright: Serial and lofty-rs contributors (see `LICENSE-MIT` and
  `LICENSE-APACHE` in the repository root)

Some files under `tests/assets/lofty/` come from lofty-rs's
`lofty/tests/taglib/data/` directory. Those fixtures originated in the
[TagLib](https://github.com/taglib/taglib) test suite
(`tests/data/`). TagLib is dual-licensed under LGPL-2.1 and MPL-1.1; the
upstream license texts are included in `tests/assets/licenses/`.

Some fixtures have been adapted for this Blood port (for example
`tests/assets/minimal/full_test.flac` and
`tests/assets/minimal/full_test.spx`).

## Provenance

### From `lofty/tests/files/assets/`

| Local path | Upstream path |
|---|---|
| `flac_with_id3v2.flac` | `lofty/tests/files/assets/flac_with_id3v2.flac` |
| `minimal/full_test.*` | `lofty/tests/files/assets/minimal/full_test.*` |
| `minimal/m4a_codec_aac.m4a` | `lofty/tests/files/assets/minimal/m4a_codec_aac.m4a` |
| `minimal/m4a_codec_alac.m4a` | `lofty/tests/files/assets/minimal/m4a_codec_alac.m4a` |
| `minimal/mp4_codec_als.mp4` | `lofty/tests/files/assets/minimal/mp4_codec_als.mp4` |
| `minimal/mp4_codec_flac.mp4` | `lofty/tests/files/assets/minimal/mp4_codec_flac.mp4` |
| `minimal/mpc_sv5.mpc` | `lofty/tests/files/assets/minimal/mpc_sv5.mpc` |
| `minimal/mpc_sv7.mpc` | `lofty/tests/files/assets/minimal/mpc_sv7.mpc` |
| `minimal/mpc_sv8.mpc` | `lofty/tests/files/assets/minimal/mpc_sv8.mpc` |
| `minimal/untagged.aac` | `lofty/tests/files/assets/minimal/untagged.aac` |
| `minimal/wav_format_pcm.wav` | `lofty/tests/files/assets/minimal/wav_format_pcm.wav` |
| `lofty/application_block_last.flac` | `lofty/tests/files/assets/application_block_last.flac` |
| `lofty/issue_174_waveformatextensible-ieeefloat-44100Hz-mono95060.wav` | `lofty/tests/files/assets/issue_174_waveformatextensible-ieeefloat-44100Hz-mono95060.wav` |
| `lofty/issue_499.opus` | `lofty/tests/files/assets/issue_499.opus` |
| `lofty/issue_499_vinyl_track_number.opus` | `lofty/tests/files/assets/issue_499_vinyl_track_number.opus` |
| `lofty/issue_746_extended_mdat.m4a` | `lofty/tests/files/assets/issue_746_extended_mdat.m4a` |
| `lofty/issue_816_trak_udta.m4a` | `lofty/tests/files/assets/issue_816_trak_udta.m4a` |
| `lofty/issue_82_solidus_in_tag.mp3` | `lofty/tests/files/assets/issue_82_solidus_in_tag.mp3` |
| `lofty/issue_87_duplicate_id3v2.mp3` | `lofty/tests/files/assets/issue_87_duplicate_id3v2.mp3` |
| `lofty/junk_between_id3_and_adts.aac` | `lofty/tests/files/assets/junk_between_id3_and_adts.aac` |
| `lofty/junk_between_id3_and_mp3.mp3` | `lofty/tests/files/assets/junk_between_id3_and_mp3.mp3` |
| `lofty/stream_info_last.flac` | `lofty/tests/files/assets/stream_info_last.flac` |
| `lofty/two_vorbis_comments.flac` | `lofty/tests/files/assets/two_vorbis_comments.flac` |

### From `lofty/tests/tags/assets/`

| Local path | Upstream path |
|---|---|
| `tags/bad_frame_otherwise_valid.id3v24` | `lofty/tests/tags/assets/id3v2/bad_frame_otherwise_valid.id3v24` |
| `tags/test.apev2` | `lofty/tests/tags/assets/test.apev2` |
| `tags/zero.id3v2` | `lofty/tests/tags/assets/id3v2/zero.id3v2` |

### From `lofty/tests/taglib/data/` (via lofty-rs, originally TagLib test data)

| Local path | Upstream path |
|---|---|
| `lofty/compressed_id3_frame.mp3` | `lofty/tests/taglib/data/compressed_id3_frame.mp3` |
| `lofty/covr-junk.m4a` | `lofty/tests/taglib/data/covr-junk.m4a` |
| `lofty/duplicate_tags.wav` | `lofty/tests/taglib/data/duplicate_tags.wav` |
| `lofty/ilst-is-last.m4a` | `lofty/tests/taglib/data/ilst-is-last.m4a` |
| `lofty/lowercase-fields.ogg` | `lofty/tests/taglib/data/lowercase-fields.ogg` |
| `lofty/non-full-meta.m4a` | `lofty/tests/taglib/data/non-full-meta.m4a` |
| `lofty/toc_many_children.mp3` | `lofty/tests/taglib/data/toc_many_children.mp3` |
| `lofty/zero-length-mdat.m4a` | `lofty/tests/taglib/data/zero-length-mdat.m4a` |
| `lofty/zero-size-chunk.wav` | `lofty/tests/taglib/data/zero-size-chunk.wav` |
| `lofty/zero-sized-padding.flac` | `lofty/tests/taglib/data/zero-sized-padding.flac` |
