# Build with the recordings

Search all 1,535 selected transcript cues offline with Python 3.10+ and export editing assets with FFmpeg on `PATH`. Run these commands from the repository root.

```sh
python3 loops.py search "liftoff plan" --mission 11 --channel 20
python3 loops.py search --mission 13 --since 056:42:20 --until 056:42:40 --json
python3 loops.py export asc-support 20 --start 33 --end 53 --to /tmp/apollo-liftoff
python3 loops.py export gone mix-16-19 --start 42 --end 62 --to /tmp/apollo-deadlines
```

Search filters combine and ignore case. Channel accepts a recorder slot or part of a feed label. `--since` and `--until` use mission elapsed time (GET) and match intersecting cues. Export uses corrected **scene-relative seconds**, as returned in search results and used in player links. Choose a feed or a published stereo pair from the player. The first pair slot is the left ear. Each export needs a new directory.

Each export contains:

- `audio.wav` — 16-bit PCM decoded from the local clock-corrected MP3, with the original mono or stereo channel layout. It retains the lossiness of the web preview. For original archive samples, use the verification/reconstruction steps in [README.md](README.md).
- `subtitles.vtt` — timed, feed-labeled cues, including simultaneous speech. Separate `channel-N.srt` files preserve cue timings per circuit for editors that import SRT. Subtitle time starts at zero in the cut. Display of overlapping cues depends on the editor. Cues crossing a cut boundary retain the whole quote and use clipped timing.
- `provenance.json` — scene, GET, clip hash, left/right assignments, exact full-scene archive byte receipts, estimated selected source offsets, original cue ranges and links. Feed labels identify recorded circuits, not individual speakers. The selection inherits the collection's approximate transcript timing and blended-channel limitations.

The Python library is also usable directly:

```python
from loops import Collection

collection = Collection()
for cue in collection.search("pressure", mission=13):
    print(cue["quote"], cue["player"])
collection.export("gone", "mix-16-19", 42, 62, "my-cut")
```

Run the offline checks (including baked and on-demand stereo exports) with `python3 -B -m unittest -v test_loops` and FFmpeg on `PATH`.

## Your own tapes

Start with a [synchronized mono 16-bit PCM WAV](TAPES.md) and a UTF-8 transcript timed in seconds from **that WAV’s start**. Use a standard Whisper JSON file with a `segments` array, or a list of objects like this.

```json
[
  {"start": 3.91, "end": 4.76, "text": "How’s that for you?"},
  {"start": 5.14, "end": 5.96, "text": "Fantastic."}
]
```

If you use local Whisper, transcribe after the speed correction. A typical command for an existing installation is `whisper voice.wav --language en --output_format json --output_dir work`. Check the words and timestamps against the tape. Each segment should be a short phrase. Keep times increasing and avoid overlaps on a single feed.

After running `python example.py`, use the following commands at the repository root. Replace the files, mission, interval and photo for another reel.

```sh
python clip.py search work/landing/words.json fantastic
python clip.py export work/landing/voice.wav work/landing/words.json \
  --start 3.4 --end 9.4 --mission 11 --out work/second-cut \
  --photo film/public/stills/S69-39593.jpg
cd film
npm run stills -- --local ../work/second-cut
npm run render -- --local ../work/second-cut
```

`clip.py` reads the neighboring `.wav.json` alignment receipt and verifies the input hash. For another mono 16-bit PCM file, supply `--get HHH:MM:SS` for the time at WAV zero. Cuts are 4–90 seconds and must end on a whole frame at 30 fps. Omitting `--photo` gives audio and subtitle exports only. Supply a mission-appropriate JPEG to add a film project. The renderer reads the two fixed files beside `edit.json` and verifies both hashes. Edit subtitle lines there after reviewing the proof frames. All output directories must be new.

The example uses a measured **−0.03954 tape-second** offset for T884 channel 22 only. The local rate is about 1.021. Multiplying it by the [longlanding receipt](evidence/receipts.json) correction in GET seconds (`head_lag + delay - origin`) gives the offset. The two downloaded ranges start at the same WAV position, 6,568 seconds. A new reel needs its own calibration. Example clock anchors and exact range receipts are saved in `work/landing/`. Receipts beside aligned WAVs include local paths, so review them before sharing.
