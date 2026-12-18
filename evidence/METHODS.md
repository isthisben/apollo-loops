# How the recordings were checked

[Open the player](../index.html) · [Ten short listens](../FINDINGS.md) · [Prior reporting](CROSSCHECKS.md)

The archive is public. The work here is locating specific conversations, aligning separate recordings, testing what appears on more than one circuit, and providing the unprocessed samples behind the quotations. A recorder position can contain several voices, a room microphone, a phone call or another loop. A repeated transmission is one source even when it turns up in several ears.

## Verify the first comparison

Open [EECOM and RETRO at 0:42](../index.html#gone/mix-16-19/42). At about 056:42:29 the left channel asks when pressure will be lost. Two seconds later a voice on the right talks about a two-hour limit. These are simultaneous conversations with different addressees. Select either feed alone and compare with its untreated version. In the text, the first number is the start of the selected words. In the player the link includes a short lead-in.

From the folder containing `index.html`, Python 3.10 or later can check this comparison without installing any packages.

```sh
python3 evidence/verify.py --scene gone
python3 evidence/verify.py --scene gone --remote
python3 evidence/recount.py
```

The first command checks local files. The second asks the Internet Archive only for the corresponding PCM byte ranges and checks the HTTP 206 response, Content-Range, byte count and SHA-256. Add `--restore-raw` to save exact WAV excerpts if you have the compact edition. The third command recomputes counts from the published ledgers. Remove `--scene gone` for the whole edition. The full remote check transfers about 610 MB plus HTTP overhead. No archive login or transcription service is required.

For every clip, [sources.csv](sources.csv) gives a zero-based sample interval with an exclusive stop, an inclusive byte interval, the full WAV URL and the original name. [receipts.json](receipts.json) also retains the WAV data-chunk offset, source sample rate, clock positions and separate digests. The first PCM byte is `header + 2 × i0`, the last is `header + 2 × i1 − 1`. Original cuts contain the exact mono 16-bit samples with a new short WAV header. A checksum of the WAV container therefore differs from the PCM checksum. The SHA-1 for each *whole* original file comes from archive metadata. Only the cited ranges were fetched and hashed again. [Range responses](range-checks.csv) record those checks.

## Three different measures of coverage

| Work | Amount | What it measures |
|:---|---:|:---|
| Time on the mission clocks | 11 h 06 min | Sum of 16 disjoint intervals on two missions |
| Initial audio | 401 h 35 min | 526 position-by-window rows before exclusions |
| Distinct nonblank audio | **392 h 12 min** | 519 retained rows, one minute on one feed counts once |
| Detector-positive frames | 159 h 54 min 06 s | Voice activity estimates, rounded to the nearest second |
| Broad Whisper input | 327 h 39 min 11 s | Union of the padded model requests within each window and distinct channel |
| Separate recorder check | 66 h 02 min | 101 non-clock tracks across the two central events, already overlapping the broad screen |
| Delivered listening time | 1 h 08 min 38 s | Union of the selected intervals on each mission clock |
| Delivered track time | 3 h 39 min 49 s | Union within each original WAV, excluding extra MP3 and stereo copies |

The headline is **23,532 channel-minutes screened**. Four rows were digital silence. Five repeated an earlier file hash in the same window, including two silent rows. That makes seven exclusions. The remaining channels can still contain common speech. No count is a count of individual people or hours listened to by a human.

[Coverage](coverage.csv) records the source, byte range and screening hash for each position. [Counts](counts.json) and [edition totals](edition.json) separate the machine passes from what is in the player. An empty or hard-to-read position can still count as nonblank if its signal contains analog tape hiss.

## Exactly which intervals

All stops are exclusive. The first position count includes blanks and duplicates. The second excludes them. The last column is approximate detector-positive time across the retained channels.

| Apollo | GET start | GET stop | Minutes | Positions | Audio minutes | Speech minutes |
|:---|:---|:---|---:|---:|---:|---:|
| 11 | 101:55:00 | 102:58:00 | 63 | 48 → 48 | 3,024 | 1,083.9 |
| 11 | 102:58:00 | 103:42:00 | 44 | 28 → 28 | 1,232 | 576.4 |
| 11 | 109:06:00 | 109:27:00 | 21 | 35 → 35 | 735 | 259.6 |
| 11 | 112:51:00 | 113:25:00 | 34 | 20 → 20 | 680 | 319.9 |
| 11 | 117:19:00 | 117:52:00 | 33 | 19 → 19 | 627 | 110.5 |
| 11 | 118:49:00 | 118:56:00 | 7 | 15 → 15 | 105 | 25.3 |
| 11 | 118:56:00 | 119:26:00 | 30 | 48 → 48 | 1,440 | 323.0 |
| 11 | 119:26:00 | 120:07:00 | 41 | 16 → 16 | 656 | 244.2 |
| 11 | 120:07:00 | 120:41:00 | 34 | 15 → 15 | 510 | 272.4 |
| 11 | 124:10:00 | 124:30:00 | 20 | 48 → 48 | 960 | 302.2 |
| 11 | 127:48:00 | 128:20:00 | 32 | 48 → 48 | 1,536 | 423.2 |
| 13 | 046:37:00 | 047:16:00 | 39 | 23 → 23 | 897 | 203.2 |
| 13 | 055:40:00 | 057:20:00 | 100 | 48 → 45 | 4,500 | 2,078.9 |
| 13 | 057:20:00 | 058:46:00 | 86 | 40 → 39 | 3,354 | 1,905.5 |
| 13 | 058:46:00 | 059:45:00 | 59 | 48 → 45 | 2,655 | 1,316.3 |
| 13 | 142:35:00 | 142:58:00 | 23 | 27 → 27 | 621 | 149.4 |

## Which recordings are these?

The two starting collections were [Apollo11Audio](https://archive.org/details/Apollo11Audio/) and [Apollo13Audio](https://archive.org/details/Apollo13Audio). Their file lists contained 93 and 183 WAVs. The selected multitrack files have separate identifiers in the [NASA Audio Collection](https://archive.org/details/nasaaudiocollection). The actual file served by each archive item is the citation. The Apollo in Real Time player supplies [Apollo 11](https://apolloinrealtime.org/11/) and [Apollo 13](https://apolloinrealtime.org/13/) playback positions, time ranges, speech indexes and low-rate audio used to find candidates.

The historical recorders had 30 tracks each. Some positions were for timecode, annotation or inaccessible circuits. There are 48 selectable positions on each mission in the player lists used here. The broad landing and accident windows covered every listed position. For Apollo 11 position 03, the landing MP3 was unavailable. A section of its original WAV was mapped at approximately 1.0208 file seconds per mission second for activity screening. Its coverage hash refers to a local derivative. No published quote relies on that approximation.

The archive track sheets are also available as reduced local copies for offline reference.

| Mission | Recorder 1 | Recorder 2 |
|:---|:---|:---|
| Apollo 11 | [Local](11-hr1.jpg) · [Archive](https://archive.org/download/A11_T884_HR1U_CH21_18-39-15_01-56-57-2015-09-17Recording.wav/Historical_Recorder_1_Tracksheet.JPG) | [Local](11-hr2.jpg) · [Archive](https://archive.org/download/A11_T884_HR1U_CH21_18-39-15_01-56-57-2015-09-17Recording.wav/Historical_Recorder_2_Tracksheet.JPG) |
| Apollo 13 | [Local](13-hr1.jpg) · [Archive](https://archive.org/download/A13_T708_HR1L_CH16.wav/Historical_Recorder_1_Tracksheet.jpg) | [Local](13-hr2.jpg) · [Archive](https://archive.org/download/A13_T708_HR1L_CH16.wav/Historical_Recorder_2_Tracksheet.jpg) |

The slot is the player position, with 30 added on the second recorder. A raw recorder channel counts from 1 on each bank. On Apollo 13 reel T708, slots 17 and 18 contain the same playback audio. The offset continues through the later slots. Player 29 matches WAV channel 28, for example. The Internet Archive item name can differ again. The Procedures file for slot 05 sits in an item ending in `T927_HR1U_CH27.wav`. Check the URL path after the item identifier. Slot 10 in the tape-preservation story is the original Network (L) channel, absent from the player menu. Track labels describe the recording path. They do not identify a speaker.

## How speech was found

1. **Look for leads.** Search the automatic indexes, then compare nearby language across channels and against the public timeline. Compare patches and shared speech before considering a parallel conversation. Read the prior-coverage notes for each finding. Neither keyword matches nor software transcriptions get automatic quotation marks.
2. **Measure activity.** Retrieve bounded MP3 byte ranges with a decoding margin, check returned intervals and MPEG frames, and decode at 8 kHz. Use Silero VAD with ONNX Runtime. Count 32 ms frames with probability above 0.50, clipped to the nominal window. Limited block gain helps with quieter channels. Tones and damaged tape can trigger false positives. Low speech can be missed.
3. **Transcribe for screening.** The broad pass used local MLX Whisper small.en in English, with temperature zero and no previous-text conditioning. [Input windows](asr-windows.csv) list all 45,448 requests. The gross request duration was 1,264,355 seconds. Clip at the window boundaries and merge overlaps on each distinct feed to get 1,179,551 seconds. Context, pauses and background program audio make this much longer than the detector-positive time.
4. **Return to the originals.** For the 16-minute Apollo 11 descent sample and 62-minute Apollo 13 emergency sample, 526 bounded PCM reads, including handles, covered 105 WAVs. Of those, four time tracks were decoded separately. The other 101 included four annotation tracks. Two digital blanks on Apollo 13 contributed no detected speech. [Original files](native-tracks.csv) · [Reads and digests](native-ranges.csv) · [Waveform matches](native-matches.csv) · [Summary](native-summary.json).
5. **Check for common feeds.** In each half-second with at least 128 ms detected speech, compare a filtered waveform with CAPCOM and Flight over a ±3 second lag search. Of 244,565 qualifying bins, 158,651 reached an absolute normalized correlation of 0.52 with at least one reference. The other 85,914 were candidates, including noise and mistracked copies. They seeded 6,743 padded, overlapping large-v3-turbo requests. [Channel scores](shared-audio.csv) · [Compressed bin ledger](shared-windows.csv.gz) · [ASR inputs](native-asr.csv).
6. **Check for speech underneath.** On 85 tracks with usable reference matches, estimate shared sounds at measured delays and attenuate their time-frequency bins. Preserve the observed phase. Run activity detection again. Look where the original matched a reference or fell below the activity threshold. This led to 7,551 additional large-v3-turbo inputs. These overlap previous passes. [Mask diagnostics](foreground.csv) · [Inputs](foreground-asr.csv) · [Counts](foreground-summary.json).
7. **Listen to each selection.** Check the audio against independent decodes of the aligned signal with medium.en and the restored signal with large-v3-turbo and large-v3. There were 294 checks per treatment and 49 additional passes on reference-suppressed signals. [Input hashes](asr-checks.csv) cover the analysis WAVs, including their headers. Word timings guided repeated listening to the underlying recordings. Model agreement can reproduce the same error. These are edited, audio-checked excerpts, without independent human certification.

## How the clocks meet

Track 1 of each recorder carries IRIG-B, a modulated time signal. Decode the pulse widths and the day, hour, minute and second from the 1 kHz carrier. Subtract launch time, day 197 at 13:32 UTC for Apollo 11 and day 101 at 19:13 UTC for Apollo 13. Reject invalid marker sequences, implausible dates and outliers. [Clock readings](clock.csv) and [fits](clock-summary.csv) cover the central events. Compare with the public recorder schedules for [11](https://apolloinrealtime.org/11/MOCRviz/data/tape_ranges.csv) and [13](https://apolloinrealtime.org/13/MOCRviz/data/tape_ranges.csv).

The two Apollo 11 landing transfers advance at about 1.02092 and 1.01144 WAV seconds per elapsed second. A single cut at nominal real time drifts. Fit a shape-preserving cubic curve through decoded time marks, compare spectral energy envelopes with corrected reference audio, then check common voices to account for track delays. [Time map](timemap.json) preserves the per-second positions for the 64 Apollo 11 cuts. For Apollo 13, the measured rate on both accident reels is effectively one. The two clocks differ by about 0.686 seconds after allowance for their separate starts. Playback and head delays still matter.

A second check compares shared speech to Flight and other common feeds. [Lag probes](lag-probes.csv) summarize selected 440 ms reference windows, grouped by the strongest delays. A faint repeated voice can have a different lag from the foreground. With AFD Conference, for instance, the strong common signal with 45 is near zero while a faint copy of Flight is about 1.35 seconds away. The exact adjustments and first and last sample indices used in the clips are in the receipts. Allow a few seconds against published journals. The displayed clock is Houston recording time. It does not measure when a physical event on the spacecraft began or who knew about it first.

## What changed in the listening copies

- For Apollo 11, interpolate the clock map and resample to 16 kHz. For Apollo 13, keep the 16 kHz sample grid. Preserve all pauses and overlapping speech. No generated voices, patched words, cut-out gaps, time-compressed conversations or music.
- Reduce steady noise in 40 ms windows with 75% overlap. Estimate the background from the 16th percentile of power at each frequency, attenuate persistent tones, smooth the gain, apply slow level control and limit peaks with a soft knee. The typical passbands are 166–3700 Hz for Apollo 11 and 147–3910 Hz for Apollo 13.
- Of 294 cuts, 278 use the standard treatment. Ten blended recordings also attenuate energy shared with channels 14 and 50. Two reduce a delayed repeat. Four telephone recordings have documented time-varying gain applied to the entire feed to bring up the quieter caller. The recovered audio can still contain artifacts. Listen to the unprocessed version before quoting difficult words.
- Each stereo file pairs two aligned feeds, one per ear, at the same mission time. It has no editorial sequence or commentary. A scene can have seven feeds. Choose another pair or a single feed at the same second to compare the rest.

[Treatment table](treatment.csv) records aligned and restored float32 sample hashes. [Rebuild script](rebuild.py) recreates the listening copies from the exact WAVs, using NumPy, SciPy and FFmpeg with libmp3lame. See the [README](../README.md) for commands, version details and the difference between the two editions.
