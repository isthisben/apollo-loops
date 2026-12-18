"""Decode Apollo AM IRIG-B and resample local mono PCM WAV tracks onto GET."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import sys
import wave

import numpy as np
from scipy import ndimage, signal
from scipy.interpolate import PchipInterpolator

MAX_SECONDS = 600
MARKERS = np.r_[0, np.arange(9, 100, 10)]


def launch_utc(value):
    launch = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if launch.utcoffset() != dt.timedelta(0):
        raise ValueError("launch must be an explicit UTC ISO timestamp")
    return launch


def get_seconds(value):
    if ":" in value:
        h, m, s = map(float, value.split(":"))
        if h < 0 or h % 1 or m < 0 or m >= 60 or m % 1 or not 0 <= s < 60:
            raise ValueError("GET must use HHH:MM:SS[.fraction]")
        value = h * 3600 + m * 60 + s
    return finite(float(value), "GET")


def finite(value, label):
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return value


def bounded(duration):
    if not 0 < finite(duration, "duration") <= MAX_SECONDS:
        raise ValueError(f"duration must be in (0, {MAX_SECONDS}] seconds")


def wav_info(path):
    with wave.open(str(path), "rb") as f:
        if f.getnchannels() != 1 or f.getsampwidth() not in (1, 2, 3, 4):
            raise ValueError(f"{path}: expected mono integer PCM WAV")
        return f.getframerate(), f.getnframes(), f.getsampwidth()


def read_pcm(path, start, stop):
    """Read exactly [start, stop) mono PCM frames, returning normalized floats and receipt."""
    rate, total, width = wav_info(path)
    if not 0 <= start < stop <= total:
        raise ValueError(f"{path}: frames {start}..{stop} outside 0..{total}")
    with wave.open(str(path), "rb") as f:
        f.setpos(start)
        raw = f.readframes(stop - start)
    if len(raw) != (stop - start) * width:
        raise ValueError(f"{path}: truncated PCM")
    if width == 1:
        samples = (np.frombuffer(raw, np.uint8).astype(float) - 128) / 128
    elif width == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        values = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16
        samples = ((values ^ 0x800000) - 0x800000) / 8388608
    else:
        samples = np.frombuffer(raw, dtype=f"<i{width}").astype(float) / 2**(8*width-1)
    return samples, rate, {
        "file": str(Path(path).resolve()), "sample_rate": rate, "sample_width": width,
        "total_frames": total, "start_frame": start, "stop_frame_exclusive": stop,
        "pcm_sha256": hashlib.sha256(raw).hexdigest(),
    }


def _utc_for_day(launch, day, hour, minute, second):
    candidates = []
    for year in range(launch.year - 1, launch.year + 2):
        date = dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(days=day-1)
        if date.year == year:
            candidates.append(date.replace(hour=hour, minute=minute, second=second))
    if not candidates:
        raise ValueError("invalid day of year")
    return min(candidates, key=lambda date: abs(date - launch))


def decode_irig(samples, rate, launch, start=0.0):
    """Return [GET seconds, tape seconds] readings from 1 kHz AM pulse-width frames."""
    x = np.asarray(samples, dtype=float)
    if x.ndim != 1 or rate < 4000 or len(x) < rate * 2 or not np.isfinite(x).all():
        raise ValueError("clock requires at least two seconds of finite mono audio at >= 4 kHz")
    y = signal.sosfiltfilt(signal.butter(3, [600, 1400], btype="bandpass",
                                       fs=rate, output="sos"), x)
    envelope = ndimage.uniform_filter1d(abs(y), max(1, round(.0013*rate)))
    hi, lo = np.percentile(envelope, [85, 20])
    if hi <= lo + 1e-10:
        return np.empty((0, 2))
    flags = ndimage.binary_opening(
        ndimage.binary_closing(envelope > (hi+lo)/2, structure=np.ones(max(1, round(.00072*rate)))),
        structure=np.ones(max(1, round(.0008*rate))),
    )
    rises = (np.flatnonzero(~flags[:-1] & flags[1:]) + 1) / rate
    falls = (np.flatnonzero(flags[:-1] & ~flags[1:]) + 1) / rate
    if len(falls) and len(rises) and falls[0] < rises[0]:
        falls = falls[1:]
    rises = rises[:len(falls)]
    if not len(rises):
        return np.empty((0, 2))
    widths = falls - rises
    symbols = np.where(widths > .0065, 2, np.where(widths > .0035, 1, 0))
    readings = []
    for i in np.flatnonzero((symbols[:-1] == 2) & (symbols[1:] == 2)) + 1:
        w = symbols[i:i+100]
        positions = rises[i:i+100]
        if len(w) != 100 or not np.array_equal(np.flatnonzero(w == 2), MARKERS):
            continue
        if np.any((np.diff(positions) < .008) | (np.diff(positions) > .012)):
            continue

        def digit(indices):
            return sum(int(w[k])*2**j for j, k in enumerate(indices))

        digits = [digit(indices) for indices in (
            range(1, 5), range(6, 9), range(10, 14), range(15, 18),
            range(20, 24), range(25, 27), range(30, 34), range(35, 39), range(40, 42))]
        if max(digits) > 9:
            continue
        su, st, mu, mt, hu, ht, du, dten, dh = digits
        second, minute, hour, day = su+10*st, mu+10*mt, hu+10*ht, du+10*dten+100*dh
        if not (second < 60 and minute < 60 and hour < 24 and 1 <= day <= 366):
            continue
        try:
            utc = _utc_for_day(launch, day, hour, minute, second)
        except ValueError:
            continue
        readings.append(((utc-launch).total_seconds(), start+rises[i]))
    return np.asarray(readings, dtype=float).reshape(-1, 2)


def fit_clock(readings, max_gap=15, rate_min=.94, rate_max=1.06):
    """Select longest physically continuous sequence, reject inconsistent readings."""
    a = np.asarray(readings, dtype=float)
    if a.ndim != 2 or a.shape[1] != 2 or len(a) < 3 or not np.isfinite(a).all():
        raise ValueError("need at least three finite IRIG readings")
    if not (0 < rate_min < rate_max and max_gap >= 1):
        raise ValueError("invalid clock fit limits")
    a = a[np.argsort(a[:, 1])]
    lengths = np.ones(len(a), dtype=int)
    prev = np.full(len(a), -1, dtype=int)
    # A clock may drift locally. Match markers by elapsed time, not one global line.
    for i, (get, tape) in enumerate(a):
        left = np.searchsorted(a[:, 1], tape-max_gap*rate_max-.02)
        j = np.arange(left, i)
        dg = get-a[j, 0]
        dp = tape-a[j, 1]
        valid = j[(dg >= 1) & (dg <= max_gap) &
                  (dp >= rate_min*dg-.02) & (dp <= rate_max*dg+.02)]
        if len(valid):
            k = valid[np.argmax(lengths[valid])]
            lengths[i] = lengths[k]+1
            prev[i] = k
    k = int(np.argmax(lengths))
    chosen = []
    while k >= 0:
        chosen.append(k)
        k = prev[k]
    chosen.reverse()
    if len(chosen) < 3 or len(chosen) <= len(a)/2:
        raise ValueError("no dominant continuous IRIG sequence; narrow the interval or inspect the clock")
    anchors = a[chosen]
    rates = np.diff(anchors[:, 1]) / np.diff(anchors[:, 0])
    report = {
        "readings": len(a), "accepted": len(anchors), "rejected": len(a)-len(anchors),
        "get_range": anchors[:, 0][[0, -1]].tolist(),
        "tape_range": anchors[:, 1][[0, -1]].tolist(),
        "max_gap_seconds": float(np.max(np.diff(anchors[:, 0]))),
        "tape_seconds_per_get_second_range": [float(np.min(rates)), float(np.max(rates))],
    }
    return anchors, report


def create_clock(path, launch, start, duration, max_gap=15, source_url=None):
    bounded(duration)
    rate, _, _ = wav_info(path)
    begin = round(finite(start, "start")*rate)
    data, rate, receipt = read_pcm(path, begin, begin+round(duration*rate))
    readings = decode_irig(data, rate, launch, begin/rate)
    anchors, report = fit_clock(readings, max_gap=max_gap)
    receipt["source_url"] = source_url
    return {"format": "apollo-tape-clock-v1", "launch_utc": launch.isoformat(),
            "clock_source": receipt, "fit": report, "anchors": anchors.tolist()}


def clock_curve(clock):
    if clock.get("format") != "apollo-tape-clock-v1":
        raise ValueError("unsupported clock file format")
    a = np.asarray(clock["anchors"], dtype=float)
    if (a.ndim != 2 or a.shape[1] != 2 or len(a) < 3 or not np.isfinite(a).all()
            or np.any(np.diff(a, axis=0) <= 0)):
        raise ValueError("invalid clock anchors")
    return PchipInterpolator(a[:, 0], a[:, 1], extrapolate=False)


def align_audio(clock, path, get, duration, rate=16000, offset=0.0):
    """Positive offset samples later in the voice WAV, in tape seconds."""
    bounded(duration)
    finite(get, "GET")
    finite(offset, "track offset")
    if not isinstance(rate, int) or not 4000 <= rate <= 48000:
        raise ValueError("output rate must be an integer in 4000..48000 Hz")
    f = clock_curve(clock)
    source_rate, total, _ = wav_info(path)
    frames = round(duration*rate)
    if frames < 1:
        raise ValueError("voice clip has no full samples")
    last_time = get+(frames-1)/rate
    ends = f([get, last_time])+offset
    if not np.isfinite(ends).all():
        raise ValueError("requested GET interval is outside accepted clock anchors")
    if ends[0] < 0 or ends[1]*source_rate > total-1+1e-6:
        raise ValueError(f"{path}: requested interval outside voice frames")
    start = max(0, math.floor(ends[0]*source_rate)-max(64, source_rate//10))
    stop = min(total, math.ceil(ends[1]*source_rate)+max(64, source_rate//10))
    x, _, receipt = read_pcm(path, start, stop)
    # Conservative anti-alias cutoff accounts for the highest local tape speed.
    max_speed = float(np.max(f.derivative()(np.linspace(get, last_time, max(2, round(duration*20))))))
    cutoff = min(.45*source_rate, .45*rate/max_speed)
    if len(x) < 64:
        raise ValueError("voice interval too short for filter")
    x = signal.sosfiltfilt(signal.butter(6, cutoff, btype="lowpass", fs=source_rate, output="sos"), x)
    positions = (f(get+np.arange(frames)/rate)+offset)*source_rate-start
    output = np.interp(positions, np.arange(len(x)), x)
    return output, receipt


def measure_lag(reference, target, rate, max_lag=2.0):
    """Return target delay in GET seconds and normalized correlation evidence."""
    a, b = np.asarray(reference, float), np.asarray(target, float)
    finite(max_lag, "maximum lag")
    n = round(max_lag*rate)
    if (a.ndim != 1 or b.ndim != 1 or len(a) != len(b) or n < 1
            or len(a)-2*n < rate or rate < 4000
            or not np.isfinite(a).all() or not np.isfinite(b).all()):
        raise ValueError("lag requires equal finite mono signals, >=1 second beyond both lag margins")
    sos = signal.butter(3, [200, min(3200, .45*rate)], btype="bandpass", fs=rate, output="sos")
    target = signal.sosfiltfilt(sos, b)
    query = signal.sosfiltfilt(sos, a)[n:-n]
    query -= query.mean()
    energy = float(query@query)
    if energy < 1e-10:
        raise ValueError("reference has insufficient shared audio")
    k = len(query)
    sums = np.r_[0., np.cumsum(target)]
    squares = np.r_[0., np.cumsum(target**2)]
    local_energy = np.maximum(0, squares[k:]-squares[:-k]-(sums[k:]-sums[:-k])**2/k)
    dot = signal.correlate(target, query, mode="valid", method="fft")
    scores = dot/np.sqrt(np.maximum(1e-20, local_energy*energy))
    best = int(np.argmax(abs(scores)))
    alternative = abs(scores).copy()
    margin = max(1, round(.05*rate))
    alternative[max(0,best-margin):best+margin+1] = 0
    score = float(scores[best])
    runner_up = float(alternative.max())
    return {"target_delay_get_seconds": (best-n)/rate, "correlation": score,
            "alternative_abs_correlation": runner_up, "at_search_boundary": best in (0, 2*n),
            "candidate_reliable": bool(abs(score) >= .35 and abs(score)-runner_up >= .08 and best not in (0, 2*n))}


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write("\n")


def write_pcm(path, samples, rate):
    with Path(path).open("xb") as file:
        with wave.open(file, "wb") as w:
            w.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            w.writeframes(np.rint(np.clip(samples, -1, 32767/32768)*32768).astype("<i2").tobytes())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    clock = sub.add_parser("clock", help="decode a bounded clock WAV interval")
    clock.add_argument("wav", type=Path)
    clock.add_argument("--launch", required=True, type=launch_utc)
    clock.add_argument("--start", required=True, type=float, help="WAV seconds")
    clock.add_argument("--duration", required=True, type=float)
    clock.add_argument("--max-gap", default=15, type=float, help="maximum interpolated GET gap")
    clock.add_argument("--source-url")
    clock.add_argument("--out", required=True, type=Path)
    align = sub.add_parser("align", help="resample matched voice WAVs to one GET interval")
    align.add_argument("clock", type=Path)
    align.add_argument("--get", required=True, type=get_seconds)
    align.add_argument("--duration", required=True, type=float)
    align.add_argument("--rate", default=16000, type=int)
    align.add_argument("--track", nargs=3, metavar=("INPUT", "OFFSET", "OUTPUT"), action="append", required=True)
    lag = sub.add_parser("lag", help="estimate shared-audio relative delay on equal GET cuts")
    lag.add_argument("reference", type=Path)
    lag.add_argument("target", type=Path)
    lag.add_argument("--max-lag", type=float, default=2)
    args = parser.parse_args(argv)
    try:
        if args.action == "clock":
            value = create_clock(args.wav, args.launch, args.start, args.duration, args.max_gap, args.source_url)
            write_json(args.out, value)
            print(json.dumps(value["fit"]))
        elif args.action == "align":
            clock = json.loads(args.clock.read_text())
            outputs = [Path(p) for _, _, p in args.track]
            receipts = [p.with_suffix(p.suffix+".json") for p in outputs]
            all_outputs = outputs+receipts
            if len(set(p.resolve() for p in all_outputs)) != len(all_outputs) or any(p.exists() for p in all_outputs):
                raise ValueError("output and receipt paths must be distinct and new")
            for (source, offset, _), output, receipt_path in zip(args.track, outputs, receipts):
                offset = float(offset)
                data, receipt = align_audio(clock, source, args.get, args.duration, args.rate, offset)
                write_pcm(output, data, args.rate)
                result = {"format": "apollo-tape-render-v1", "clock": str(args.clock.resolve()),
                          "clock_sha256": hashlib.sha256(args.clock.read_bytes()).hexdigest(),
                          "voice_source": receipt, "get_start": args.get, "duration": args.duration,
                          "offset_tape_seconds": offset, "output_rate": args.rate,
                          "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest()}
                write_json(receipt_path, result)
                print(f"{output}: {len(data)} frames; receipt {receipt_path}")
        else:
            rate, count, _ = wav_info(args.reference)
            r2, n2, _ = wav_info(args.target)
            bounded(count/rate)
            if (rate, count) != (r2, n2):
                raise ValueError("lag WAVs must have equal sample rates and frame counts")
            a, _, _ = read_pcm(args.reference, 0, count)
            b, _, _ = read_pcm(args.target, 0, count)
            print(json.dumps(measure_lag(a, b, rate, args.max_lag), indent=2))
    except (ValueError, KeyError, TypeError, OSError, wave.Error) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
