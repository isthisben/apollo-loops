# Make a captioned film from a tape

The image stays still. Each line of sound is drawn from the actual audio, with the current sample at the center. The clock follows time since launch. When the edit skips ahead, the clock briefly shows the size of the jump.

Use Node 22+, npm, FFmpeg with libx264 and AAC, and FFprobe. Run from this folder inside the listening repository. The first command installs the pinned packages. All editing and rendering after that are local.

```sh
npm ci
npm run doctor
npm run check
npm run stills -- main
npm run draft -- main
npm run render -- main
npm run render
npm run render -- answer
npm run render -- softball
npm run render -- stereo
```

Open the new directory in `out/` for each run. A render includes the MP4, a poster, WebVTT subtitles, the exact edit list with input hashes, and a technical report. Drafts are half size. Recheck a render with `npm run verify -- out/<run>/film.mp4`.

## Five moments

[main.config.json](main.config.json) is a 75-second cut of five finds. Every introductory card has a short label and one line of context. Its audio comes from the same scene. The cards use low room tone. The edit includes one separately documented [radio reply](public/return/odyssey.json) outside the listening catalog. See [the edit notes](SOURCES.md) for all jumps and sources. Most stereo pairs are created from two mono MP3s as needed.

For your own synchronized WAV and transcript, [export a local project](../REMIX.md#your-own-tapes), then run `npm run render -- --local ../work/second-cut`. This uses a supplied photo, a mono voice track and your timed text. Use JPEG files and assets you have permission to share.

## Change the edit

Copy `film.config.json` to `my-cut.config.json` and change its `id` to `my-cut`. After editing the ranges, photos and captions, run `npm run stills -- my-cut` and `npm run render -- my-cut`. The built-in word comparisons cover the five included films. Add your ID to [the tape test](tests/tape.test.mjs) to check your own cut.

- [The minus sign](film.config.json) cuts together two parts of one discussion. [The answer](answer.config.json) follows the correction to its resolution. [Hey, Ed.](softball.config.json) joins three calls. [Two conversations](stereo.config.json) uses one uninterrupted pair. Pass the same name to `stills`, `draft` or `render`.
- Use [the search and export tool](../REMIX.md) to find a passage. Each entry in `events` selects a scene, numeric feed or published stereo pair and the start and end in **seconds from the start of the cleaned scene**. The first channel of a pair goes left. Set the event mission when changing flights. Use two output channels for a film that contains any stereo events. Mono events then play centered. Set `labels` on each stereo event to the two feed descriptions, or omit it for neutral Left and Right captions. A cut’s `jump` label is an editorial note. Keep it accurate.
- The `scenes` array sets picture times in **seconds from the start of the film**, on the 30 fps grid. Each photo is a local JPEG. Its crop gives fractional center x, center y and zoom. `lines` are [start, end, text, ear] on that same timeline. The ear defaults to 0 for mono or left. Use 1 for right. Add line breaks at natural pauses. Keep the canvas at 1080 × 1280 unless you recompose [Film.tsx](src/Film.tsx).
- Run the checks after editing. The tests compare the caption words in order against the annotated cues on each channel. Choose boundaries that preserve whole quotes. The checks cannot catch mistaken attribution, misleading cuts or poor subtitle pacing. Listen to the result.
- By default the editor reads the compact edition one level up. Set `AUDIO_ROOT` to a full listening edition containing `clips/`, `src/` and `evidence/` to use the higher bitrate audio. The shared cuts and timing are the same. Rendered hashes may differ.

[Photographs, tape links and prior work](SOURCES.md) · [Direction and cue sheet](brief.md) · [Starter notice](LICENSE)
