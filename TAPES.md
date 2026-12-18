# Recovering a shared Apollo tape clock

`apollo_tape.py` is a local Python 3.10+ tool for amplitude-modulated IRIG-B timing tracks and the voice tracks recorded alongside them. It works on downloaded mono integer PCM RIFF WAV files (8, 16, 24 or 32 bit samples supported by Python's `wave` reader). It decodes day of year and UTC time, estimates ground elapsed time (GET), and resamples an excerpt from one or more voice WAVs to that mission clock.

Install its two dependencies and run the tests.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install numpy scipy
python -m unittest -v test_apollo_tape
```

## From downloaded WAVs to synchronized excerpts

Find the original digitized multitrack recorder files, for example [Apollo 11 recorder T884 HR1, channel 1](https://archive.org/download/A11_T884_HR1U_CH1_18-39-15_01-56-57-2015-09-17Recording.wav/A11_T884_HR1U_CH1_18-39-15_01-56-57-2015-09-17Recording.wav). Establish recorder, reel, channel, and recording origin before matching files. Channel numbers and timestamps in filenames are archive-specific. A clock track from a different recorder or reel needs its own mapping.

Download the matched clock and voice WAVs and name them locally, as in the commands below. The example uses an Apollo 11 mission epoch of 1969-07-16 13:32:00 UTC. Supply the actual UTC epoch for other flights or a different GET convention. The clock cut starts at WAV second 6410 and runs 230 seconds, with room around the desired excerpt.

```sh
python apollo_tape.py clock clock.wav \
  --launch 1969-07-16T13:32:00Z --start 6410 --duration 230 \
  --out clock.json
```

You can add `--source-url URL` to preserve the clock recording's archive URL. The clock file contains accepted GET/tape-second anchors, fit diagnostics and the SHA-256 of exactly the source PCM interval read. Inspect its GET range and largest gap before using it. `--max-gap` controls the longest permitted gap between accepted markers (default 15 seconds). If a needed interval is outside the fit, select another clock cut or inspect the raw signal. The tool will never extrapolate beyond accepted anchors.

Render multiple matched voice files on the same timeline. The offset is in **tape seconds**, positive when the corresponding voice event occurs later in its WAV than the clock mapping predicts. Start with zero only if the matched recordings plausibly share the same WAV origin.

```sh
python apollo_tape.py align clock.json --get 102:45:29 --duration 48 \
  --rate 16000 \
  --track voice1.wav 0 voice1-synced.wav \
  --track voice2.wav 0 voice2-synced.wav
```

Each output is 16-bit mono PCM. Its adjacent `.wav.json` receipt records the input PCM frame span (including filter margins), its SHA-256, clock file digest, GET, offset, output rate and output file SHA-256. Output paths and receipt paths must be new. A failed later track can leave earlier completed tracks.

For tracks from separate recorders, make a clock file for each recorder and run align separately with identical GET, duration and output rate. For a single common WAV timebase, a clock file can serve as many voice tracks as needed.

## Measure shared-audio delay

If two aligned voice cuts carry the same audible transmission, estimate relative delay.

```sh
python apollo_tape.py lag voice1-synced.wav voice2-synced.wav --max-lag 2
```

The inputs must have equal frame counts and sample rates. The tool bandpasses both, searches normalized signed correlation (allowing inverted polarity) and reports the target delay in **GET seconds**, correlation, a competing peak outside a 50 ms neighborhood, and whether the candidate passed basic confidence checks. A positive value means the target recording is delayed. Compare several cuts with audible shared speech and inspect competing peaks. Silence, periodic tones, different voices, crosstalk and relay delays can make the result misleading. A measured lag alone does not establish a tape's clock or physical source.

To correct a stable delay, add the measured GET delay multiplied by the local tape-seconds-per-GET-second rate to the target track's previous tape offset. For example, at rate 1.02, a +0.20 s GET delay adds +0.204 tape seconds. Rerender using a new destination. If the delay varies over time, estimate it locally and render shorter intervals with locally appropriate offsets. A constant offset cannot correct independent drift.

## Python API

```python
from apollo_tape import create_clock, launch_utc, align_audio, measure_lag, write_pcm

clock = create_clock("clock.wav", launch_utc("1969-07-16T13:32:00Z"), 6410, 230)
samples, source_receipt = align_audio(clock, "voice1.wav", 369929, 48, 16000, 0)
write_pcm("excerpt.wav", samples, 16000)
```

`decode_irig(samples, rate, launch, start)` accepts normalized mono samples and returns pairs of GET seconds and tape position in seconds. `fit_clock(readings, max_gap=15, rate_min=.94, rate_max=1.06)` returns accepted anchors and diagnostics. `clock_curve(clock)` returns the non-extrapolating monotonic interpolator. `read_pcm(path, start, stop)` reads a frame span. `measure_lag(reference, target, rate, max_lag)` takes equal-length waveform arrays.

## Method and limits

- The decoder filters around the 1 kHz carrier, extracts its amplitude envelope and classifies 2/5/8 ms symbols. It validates IRIG-B frame markers, pulse spacing and binary-coded decimal fields for day of year, hours, minutes and seconds. Calendar year is inferred from proximity to the UTC launch, so use only recordings within roughly half a year of the epoch. Leap-second frames and other IRIG formats are unsupported.
- The fitter selects a dominant chain of time-consistent markers, allowing gaps and rejecting elapsed-time inconsistencies with nominal tape speed. The default accepted speed range is approximately 0.94–1.06 tape seconds per GET second. It interpolates accepted markers with a shape-preserving cubic curve, retaining slow speed variations. The longest consistent sequence may exclude a disconnected portion of the tape. A systematically wrong but consistent clock cannot be identified from its own signal alone.
- Voice rendering samples the fitted positions with anti-alias filtering and linear interpolation. This assumes voice and timing tracks have the same WAV timebase apart from the supplied offset. Digital file origins, physical head spacing and signal routing can introduce further timing differences. IRIG clock precision should not be equated with the absolute timing of the transmitted speech.
- Each clock or voice cut is limited to 600 seconds. WAV positions can be arbitrarily far into a long valid RIFF WAV. Only selected PCM and filter margins are read. Memory use scales with sample rate and selected duration. Start with a short cut. RF64, compressed WAV, floating-point WAV, damaged headers, demodulated digital IRIG and unresolved tape discontinuities are outside the supported input format.
- SHA-256 receipts identify the sampled bytes and exact output. Archive identification and source metadata still require independent confirmation.

The code's original pulse extraction, tape clock mapping and normalized-correlation methods were developed in this project's Apollo tape research. The standalone toolkit was tested with synthetic AM IRIG-B across a year change, drift, corrupt readings, anti-aliased resampling, shared-audio lag, malformed input and a CLI round trip. A bounded local source check also recovered the first 30 seconds of an existing Apollo 11 T884 HR1 channel 1 PCM extract at original WAV position 6070 seconds. It yielded 14 accepted readings from GET 102:37:20 to 102:37:44, with an observed tape speed approximately 1.0195–1.0228. A second check of the existing 230-second PCM extract beginning at WAV second 6410 recovered 129 accepted markers spanning GET 102:42:54–102:46:35, including the example render interval. These checks cover one Apollo 11 recorder clock. The [small worked example](README.md#from-tape-to-captioned-video) uses measured head offsets to align channel 22 to the same recorder. A 55-second clock segment yielded 34 anchors. Its 11-second voice export agreed with the separately prepared timing of the landing excerpt to within a 10 ms energy bin. This does not establish absolute timing precision on another reel.
