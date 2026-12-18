# The other loops

An open-source toolkit for searching, synchronizing and clipping Apollo Mission Control tapes. Decode the time signal on one track, correct tape speed on the others, and hear what two desks were saying at the same second. Export a captioned film or take the WAV, subtitles and source receipts into your own editor.

[**Open the live explorer**](https://isthisben.github.io/apollo-loops/) · [Try a real landing tape](#from-tape-to-captioned-video) · [Listen to 15 finds](FINDINGS.md) · [Work with another reel](TAPES.md) · [Python API](REMIX.md) · [Edit the films](film/README.md)

## Listen

Open [index.html](index.html) after downloading the project. Search for **softball**, **liftoff plan** or **two hours**. Select a line to play it. Switching channels keeps your place. The ten featured stereo comparisons play directly from disk. For all 184 without a folder prompt, serve the repository root locally and open [the player](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

[What to hear first](FINDINGS.md) · [Moon liftoff arithmetic](https://isthisben.github.io/apollo-loops/#asc-support/20/46.6) · [The oxygen gauge](https://isthisben.github.io/apollo-loops/#stir-talk/17/23.62) · [Seven amps](https://isthisben.github.io/apollo-loops/#seven/50/7.18) · [One conversation per ear](https://isthisben.github.io/apollo-loops/#gone/mix-16-19/42.8) · [Reentry](https://isthisben.github.io/apollo-loops/#thanks/16/6.93)

## Search and cut

These commands work offline on the included Apollo 11 and 13 collection. Search needs Python 3.10+. Export needs FFmpeg.

```sh
python3 loops.py search "liftoff plan" --mission 11
python3 loops.py search "two hours" --channel 19 --json
python3 loops.py export gone mix-16-19 --start 42 --end 53 --to headphones
```

Open `headphones/audio.wav`. Each ear carries a separate conversation. The folder also contains WebVTT, one SRT per channel and a JSON record tracing each selection back to samples in the original recorder WAV. The example uses compressed local copies. [Recover the source PCM](#verify-and-reproduce) when fidelity matters.

## From tape to captioned video

Start with two **55-second** pieces of a real Apollo 11 recorder, a clock signal and the guidance loop at touchdown. [example.py](example.py) requests 9.7 MB from the Internet Archive, checks both PCM hashes, decodes the clock, resamples the voice track and adds timed quotes from the included transcript. The first four commands build the audio, captions, receipts and an editable film project.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-tapes.txt
python example.py
python clip.py search work/landing/words.json "fantastic"
```

To make the MP4, install Node 22+, npm, FFmpeg and FFprobe, then run these commands from the repository root.

```sh
cd film
npm ci
npm run render -- --local ../work/landing/clip
```

The renderer prints a fresh directory in `film/out/`. It contains the MP4, poster, captions and a verification report. To render the five-moment compilation instead, run `npm run render -- main` from `film/`. [Film notes and sources](film/SOURCES.md).

## Bring another recording

| Step | Tool | Result |
|---|---|---|
| 1. Find matching WAVs | [NASA Audio Collection](https://archive.org/details/nasaaudiocollection) and recorder track sheets | One amplitude-modulated IRIG-B timing track and one or more voice tracks from the same timebase |
| 2. Decode the clock | [apollo_tape.py clock](TAPES.md) | UTC and ground elapsed time (GET) mapped to measured tape positions |
| 3. Fix speed and sync | [apollo_tape.py align and lag](TAPES.md#measure-shared-audio-delay) | Aligned mono WAVs, source hashes and an optional shared-speech delay estimate |
| 4. Search the speech | [clip.py search](REMIX.md#your-own-tapes) | Timed matches in a supplied transcript, including local Whisper JSON |
| 5. Cut and caption | [clip.py export](REMIX.md#your-own-tapes) and [film/](film/README.md) | Audio, VTT, SRT, source receipt and optional MP4 with a real waveform |

The recorder tools accept an explicit UTC launch time. Other missions need compatible PCM WAVs, a usable clock and their own track mapping. Each pass reads up to ten minutes at a chosen position. The example is verified on Apollo 11 recorder T884. No universal Apollo archive format is assumed. The toolkit accepts your own timed transcript. It does not include speech models or launch a transcription job.

**Found something?** Share the mission, time since launch, feed number, what you hear and a source link. Include a few seconds on either side. If the words are uncertain, mark the gap.

## Inside this edition

The website includes 294 cleaned mono MP3s at 16 kb/s and ten featured pairs at 48 kb/s stereo, about 30.4 MB combined. The remaining 174 pairs are built in memory from the mono files. Under `file://`, select the extracted `clips` folder once if prompted. The hosted player only requests files it needs. The 16-second film epilogue has its own [source receipt](film/public/return/odyssey.json). It is outside the 98 catalogued excerpts. WAVs, MP4s, models and working files stay outside Git.

## What was measured

- **23,532 nonblank channel-minutes** (392 h 12 min) across 16 intervals, covering all 48 selectable positions in each primary window. Exact duplicate files within a window were removed. The same voice can still reach several feeds.
- **159 h 54 min 06 s** of estimated speech. 45,448 local Whisper requests covered 327 h 39 min 11 s including context and pauses. These are machine passes. Listening and word checks focused on shortlisted passages.
- **105 original WAVs** checked separately around descent and the accident, including four timecode tracks. Their 66 h 02 min of non-clock audio overlap the broad screen.
- **15 findings, 98 continuous excerpts and 1,535 selected transcript cues.** 294 source cuts from 47 archive WAVs, 294 restored copies and 184 synchronized stereo pairs. All 609,515,252 source PCM bytes matched fresh archive requests.

These recordings were already public. The annotations credit earlier listeners and distinguish published episodes from newly assembled comparisons. No claim is made that a passage has never been heard. GET means time since launch. Treat cues as approximate, and use the exact sample ranges to settle what is on a recording. Unclear words are marked `[unintelligible]`.

## Verify and reproduce

From this directory with Python 3.10 or later, the first two commands need only the standard library. The last downloads and verifies only the original byte ranges for one excerpt, about 16 MB. Existing correct WAVs are preserved.

```sh
python3 evidence/verify.py
python3 evidence/recount.py
python3 evidence/verify.py --restore-raw --scene gone
```

To verify remote samples without saving them, use `--remote`. To obtain all 294 original cuts, omit `--scene gone` from the last command, about 610 MB. [Sources](evidence/sources.csv) and [receipts](evidence/receipts.json) identify every original filename, byte interval and hash. [Transcript](evidence/transcript.csv) gives cue positions and comparison results.

Rebuild the cleaned audio from the restored WAVs with NumPy, SciPy and an FFmpeg executable containing libmp3lame. No speech model is needed. The output folder must be new.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy scipy
python evidence/rebuild.py --scene gone --to rebuilt
```

This rebuild produces one MP3 per feed plus the ten featured stereo files when their scenes are selected. For all 98 scenes, restore all raw cuts first, then omit `--scene gone` and use a fresh destination. The reference build used Python 3.13.14, NumPy 2.5.5, SciPy 1.18.1 and FFmpeg 9.0. The comparison checks aligned samples, restored samples and encoded files independently. Different numerical libraries or MP3 encoder builds can change hashes. Source PCM should always match. The [screening ledger](evidence/coverage.csv) records the wider search. These scripts reproduce the counts and selected audio. They do not rerun the exploratory search or turn automatic speech recognition into quotations.

## Static hosting

This folder is the repository root. Serve it unchanged, with `index.html` at the root and no build command. GitHub Pages can serve the branch root. `.nojekyll` is included. All internal paths are relative. Listening requires no backend, API key or remote assets. No WAVs, raw tapes, speech models or working caches are needed for hosting.

The prebuilt pages are included. To check the editable HTML, CSS, player logic and story data in `src/` against them, use the same virtual environment as above.

```sh
python -m pip install -r requirements-build.txt
python build.py --check
```

Run `python build.py` to regenerate the four HTML pages after edits. To run the offline suite with FFmpeg on the path, use `python -B -m unittest -v` in the repository root and `npm run check` in `film/` after installing the dependencies above. The audio and research ledgers remain unchanged. The supplied `SHA256SUMS.txt` describes this release. Checksums will differ after intentional edits.

## Sources and attribution

Recordings by NASA, preserved in the [Internet Archive NASA Audio Collection](https://archive.org/details/nasaaudiocollection). The [Apollo 11](https://archive.org/details/Apollo11Audio/) and [Apollo 13](https://archive.org/details/Apollo13Audio) listings were the starting points. The actual recorder items have separate file URLs. [Apollo in Real Time](https://apolloinrealtime.org/) supplied the public schedules, reference audio and transcript indexes. Historical context and earlier listener credits appear with each [finding](FINDINGS.md). This is an independent listening edition. It is unaffiliated with NASA and the archive hosts.

## Reuse

The original software in this repository is available under the [MIT License](LICENSE), including the player, Python tools and film code. Keep the [starter notice](film/LICENSE) with the adapted film tools. Third-party dependencies retain their own licenses.

The software license does not cover recordings, photographs, transcriptions, editorial notes or third-party materials. See the [recording sources](evidence/sources.csv), [image credits](film/SOURCES.md) and [NASA media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) before reusing those materials. Please credit prior listeners and link to the original recording.
