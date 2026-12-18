import json
import tempfile
from pathlib import Path
import unittest
import wave

from clip import cut, segments


class NewTape(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.voice=self.root/'voice.wav'
        self.text=self.root/'words.json'
        with wave.open(str(self.voice),'wb') as w:
            w.setparams((1,2,16000,0,'NONE','not compressed'))
            w.writeframes(b'\x11\x00'*(16000*9))
        self.text.write_text(json.dumps({'segments':[dict(start=2,end=4,text='How’s that for you?'),
                                                     dict(start=4,end=5,text='Fantastic.')]}))

    def test_external_wav(self):
        project=self.root/'out'
        rows=cut(self.voice,self.text,2.1,8.1,project,mission=15,get=12,
                 photo=Path(__file__).parent/'film/public/stills/S69-39593.jpg')
        self.assertTrue(rows[0]['clipped'])
        self.assertTrue((project/'subtitles.vtt').read_text().startswith('WEBVTT'))
        self.assertIn('Fantastic.',(project/'subtitles.srt').read_text())
        self.assertEqual(json.loads((project/'edit.json').read_text())['get'],14.1)
        with wave.open(str(project/'audio.wav')) as w:
            self.assertEqual(w.getnframes(),96000)
        with self.assertRaises(FileExistsError):
            cut(self.voice,self.text,2.1,8.1,project,mission=15,get=12)

    def test_fractional_frame_duration(self):
        project=self.root/'project'
        cut(self.voice,self.text,0,121/30,project,mission=11,get=12,
            photo=Path(__file__).parent/'film/public/stills/S69-39593.jpg')
        edit=json.loads((project/'edit.json').read_text())
        self.assertEqual(edit['duration']*30,121)
        self.assertEqual(edit['lines'][-1][1],edit['duration'])

    def test_validation(self):
        for start,end,get in [(2,8,None),(3,12,0),(2,2,0),(1,3,0),(5,9,0)]:
            with self.assertRaises(ValueError):
                cut(self.voice,self.text,start,end,self.root/'out',mission=11,get=get)
            self.assertFalse((self.root/'out').exists())
        self.text.write_text('[{"start":1,"end":0,"text":"invalid"}]')
        with self.assertRaises(ValueError):
            list(segments(self.text))

    def test_changed_audio_after_alignment(self):
        self.voice.with_suffix('.wav.json').write_text(json.dumps({'format':'apollo-tape-render-v1','output_sha256':'mismatch'}))
        with self.assertRaisesRegex(ValueError,'no longer matches'):
            cut(self.voice,self.text,2,8,self.root/'out',mission=11)
