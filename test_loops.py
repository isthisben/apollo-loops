import json
from pathlib import Path
import tempfile
import unittest
import wave

from loops import Collection, archive_position


class LoopsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.collection = Collection()

    def test_search(self):
        self.assertEqual(len(list(self.collection.search())), 1535)
        hits = list(self.collection.search("can't just figure that out", mission=11, channel='Flight Dynamics',
                                           since='119:29:18', until='119:29:21'))
        self.assertEqual([(h['scene'], h['channel']) for h in hits], [('asc-support', 20)])
        self.assertEqual(list(self.collection.search('figure that out', mission=13)), [])

    def check_export(self, scene, channel, start, end, channels):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'cut'
            self.collection.export(scene, channel, start, end, dest)
            result = json.loads((dest / 'provenance.json').read_text())
            with wave.open(str(dest / 'audio.wav')) as audio:
                self.assertEqual(audio.getnchannels(), channels)
                self.assertAlmostEqual(audio.getnframes() / audio.getframerate(), end - start, places=3)
                self.assertEqual(audio.getsampwidth(), 2)
                self.assertTrue(any(audio.readframes(audio.getnframes())))
            self.assertTrue(result['cues'])
            self.assertTrue(all(0 <= c['start'] < c['end'] <= end - start for c in result['cues']))
            self.assertEqual(len(list(dest.glob('*.srt'))), channels)
            self.assertTrue((dest / 'subtitles.vtt').read_text().startswith('WEBVTT'))
            with self.assertRaises(FileExistsError):
                self.collection.export(scene, channel, start, end, dest)
            return result

    def test_mono(self):
        result = self.check_export('asc-support', '20', 33, 53, 1)
        self.assertEqual(result['cues'][0]['start'], 0.45)
        self.assertEqual(result['get_start'], '119:29:01.000')
        track = self.collection.receipts['asc-support']['tracks'][0]
        self.assertEqual(result['tracks'][0]['selected_wav_seconds_est'], track['wav_positions'][33:54:20])
        self.assertNotAlmostEqual(archive_position(track, 33, 102), track['wav_start_seconds'] + 33, places=2)

    def test_pair(self):
        result = self.check_export('gone', 'mix-16-19', 42, 62, 2)
        self.assertEqual([(t['ear'], t['channel']) for t in result['tracks']], [('L', 16), ('R', 19)])
        self.assertTrue(result['cues'][0]['clipped'])
        self.assertEqual(result['cues'][0]['start'], 0)
        self.assertTrue(any(a['start'] < b['start'] < a['end'] and a['channel'] != b['channel']
                            for a in result['cues'] for b in result['cues']))

    def test_leading_zero_channels_and_get(self):
        hit, = self.collection.search('playing softball', mission=13, channel='05')
        self.assertEqual(hit['get_start'], '056:25:24.210')
        self.assertEqual(hit['channel'], 5)
        with tempfile.TemporaryDirectory() as tmp:
            info = self.collection.export('softball', '05', 4, 17, Path(tmp) / 'call')
            self.assertEqual(info['get_start'], '056:25:15.000')
            self.assertEqual(info['player'], 'index.html#softball/5/4')

    def test_virtual_pair(self):
        result = self.check_export('never-got', 'mix-57-50', 31, 40, 2)
        self.assertEqual([x['channel'] for x in result['tracks']], [57,50])
        self.assertEqual(len(result['input']['files']), 2)

    def test_invalid_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'cut'
            for channel, start, end in [('99', 0, 5), ('20', -1, 5), ('20', 5, 5), ('20', 0, 103), ('mix-50-20', 0, 5)]:
                with self.assertRaises(ValueError):
                    self.collection.export('asc-support', channel, start, end, dest)
                self.assertFalse(dest.exists())


if __name__ == '__main__':
    unittest.main()
