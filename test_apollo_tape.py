import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy import signal

import apollo_tape as t


def frame(utc):
    w = np.zeros(100, dtype=int)
    w[t.MARKERS] = 2
    day = utc.timetuple().tm_yday
    for value, indices in (
        (utc.second % 10, range(1,5)), (utc.second//10, range(6,9)),
        (utc.minute%10, range(10,14)), (utc.minute//10, range(15,18)),
        (utc.hour%10, range(20,24)), (utc.hour//10, range(25,27)),
        (day%10, range(30,34)), (day//10%10, range(35,39)), (day//100, range(40,42)),
    ):
        for bit, index in enumerate(indices):
            w[index] = (value >> bit) & 1
    return w


def synthetic_clock(utc, rate, count, speed=1):
    symbols = np.concatenate([frame(utc+dt.timedelta(seconds=i)) for i in range(count)])
    time = np.arange(round(count*rate*speed))/rate
    phase = time/speed
    pulses = np.array([.002,.005,.008])[symbols[np.minimum((phase*100).astype(int), len(symbols)-1)]]
    amplitude = np.where(phase % .01 < pulses, .9, .15)
    return amplitude*np.sin(2*np.pi*1000*phase)


class TapeTests(unittest.TestCase):
    def test_exact_end_of_voice_wav(self):
        with tempfile.TemporaryDirectory() as d:
            clock = {"format":"apollo-tape-clock-v1","anchors":[[0,0],[1,1],[2,2]]}
            source = Path(d)/"voice.wav"
            t.write_pcm(source, np.sin(2*np.pi*440*np.arange(32000)/16000)*.3, 16000)
            self.assertEqual(len(t.align_audio(clock,source,1,1,16000)[0]),16000)
            with self.assertRaises(ValueError):
                t.align_audio(clock,source,1,1,16000,.01)

    def test_irig_bcd_across_year_and_drift(self):
        launch = t.launch_utc("2000-12-31T23:59:54Z")
        a = synthetic_clock(launch, 16000, 14, 1.02)
        readings = t.decode_irig(a,16000,launch)
        anchors, report = t.fit_clock(readings)
        self.assertGreaterEqual(report["accepted"], 10)
        np.testing.assert_allclose(anchors[:,1], anchors[:,0]*1.02, atol=.002)
        self.assertIn(6, anchors[:,0])

    def test_reject_bad_readings_and_correct_drift(self):
        get = np.arange(20.)
        tape = 2 + 1.02*get
        readings = np.column_stack((get,tape))
        readings[8,0] = 80
        anchors, report = t.fit_clock(readings)
        self.assertEqual(report["rejected"], 1)
        clock = {"format":"apollo-tape-clock-v1","anchors":anchors.tolist()}
        with tempfile.TemporaryDirectory() as d:
            rate = 16000
            source = Path(d)/"voice.wav"
            pos = np.arange(25*rate)/rate
            # Voice source has +0.3 tape-second offset and same clock drift.
            t.write_pcm(source, .5*np.sin(2*np.pi*440*(pos-2.3)/1.02), rate)
            out, receipt = t.align_audio(clock,source,3,6,rate,.3)
            expected = .5*np.sin(2*np.pi*440*np.arange(len(out))/rate)
            self.assertLess(np.sqrt(np.mean((out-expected)**2)), .004)
            self.assertEqual(len(receipt["pcm_sha256"]),64)
            with self.assertRaises(ValueError):
                t.align_audio(clock,source,19,2)
            with self.assertRaises(FileExistsError):
                t.write_pcm(source,out,rate)

    def test_lag_and_ambiguity(self):
        rate = 8000
        rng = np.random.default_rng(42)
        a = signal.sosfilt(signal.butter(4,[300,2100],fs=rate,btype="bandpass",output="sos"),
                           rng.normal(size=8*rate))
        shift = 713
        b = np.r_[np.zeros(shift), -a[:-shift]]
        result = t.measure_lag(a,b,rate,.3)
        self.assertTrue(result["candidate_reliable"])
        self.assertEqual(result["target_delay_get_seconds"],shift/rate)
        self.assertLess(result["correlation"], -.99)
        with self.assertRaises(ValueError):
            t.measure_lag(np.zeros_like(a),b,rate,.3)
        sine = np.sin(np.arange(len(a))*2*np.pi*500/rate)
        self.assertFalse(t.measure_lag(sine,sine,rate,.3)["candidate_reliable"])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            t.launch_utc("1969-07-16T13:32:00")
        with self.assertRaises(ValueError):
            t.get_seconds("1:99:00")
        with self.assertRaises(ValueError):
            t.fit_clock([[0,0],[100,1],[200,2]])
        with self.assertRaises(ValueError):
            t.decode_irig(np.zeros(3000),1000,t.launch_utc("1969-07-16T13:32:00Z"))
        with self.assertRaises(ValueError):
            t.clock_curve({"format":"apollo-tape-clock-v1","anchors":[[0,0],[1,1],[2,1]]})
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"test.wav"
            t.write_pcm(p,np.zeros(8000),8000)
            with self.assertRaises(ValueError):
                t.read_pcm(p,0,8001)
            with self.assertRaises(ValueError):
                t.create_clock(p,t.launch_utc("1969-07-16T13:32:00Z"),0,601)

    def test_cli_pipeline(self):
        launch = t.launch_utc("1970-01-03T02:03:04Z")
        rate = 8000
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            t.write_pcm(p/"clock.wav",synthetic_clock(launch,rate,12),rate)
            t.write_pcm(p/"voice.wav",.2*np.sin(np.arange(rate*12)*2*np.pi*400/rate),rate)
            t.main(["clock",str(p/"clock.wav"),"--launch",launch.isoformat(),
                    "--start","0","--duration","12","--out",str(p/"clock.json")])
            t.main(["align",str(p/"clock.json"),"--get","00:00:02","--duration","4",
                    "--rate",str(rate),"--track",str(p/"voice.wav"),"0",str(p/"aligned.wav")])
            self.assertEqual(t.wav_info(p/"aligned.wav"),(rate,rate*4,2))
            receipt = json.loads((p/"aligned.wav.json").read_text())
            self.assertEqual(receipt["get_start"],2)
            self.assertEqual(receipt["offset_tape_seconds"],0)


if __name__ == "__main__":
    unittest.main()
