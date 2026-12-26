"""Offline checks of the caption strip: python3 -m unittest test_captions"""
import os, sys, tempfile, unittest
from PIL import Image
import captions
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skincare-launch'))
import feature


class Captions(unittest.TestCase):
    def test_every_word_once_in_order_and_inside_the_scene(self):
        say = 'It comes in 250 milliliters. Smooth it over the face and throat, then wait one minute before the next step.'
        cues = captions.cues(.3, 7.3, say, 48)
        self.assertEqual(say, ' '.join(text for _, _, text in cues))
        self.assertEqual((.3, 7.3), (cues[0][0], round(cues[-1][1], 6)))
        self.assertTrue(all(len(text) <= 48 for _, _, text in cues))

    def test_text_cannot_carry_styling_commands(self):
        line = captions.ass((2160, 3840), (0, 0, 100, 100), [(0, 1, r'a {\b0} b\N')]).splitlines()[-1]
        self.assertEqual(1, line.count('{'))
        self.assertEqual(1, line.count('\\'))


class SkincareStrip(unittest.TestCase):
    def frame(self, kind, size, colour):
        with tempfile.TemporaryDirectory() as folder:
            path = f'{folder}/p.png'
            picture = Image.new('RGB', size, colour)
            picture.paste((255, 0, 0), (0, 0, size[0], 12))        # a red top edge marks where the picture starts
            picture.paste((0, 0, 255), (0, size[1] // 2, size[0], size[1]))
            picture.save(path)
            video = {'format': kind, 'domain': 'skincare.joburg', 'packshot': path, 'accent': (120, 20, 60), 'channel': {},
                     'scenes': [{'image': path}] * 3}
            return feature.scene_frame(video, 1)

    def test_the_strip_of_a_short_never_touches_the_picture(self):
        for size in ((900, 900), (900, 1350), (1200, 800)):
            frame = self.frame('short', size, (90, 120, 90))
            left, top, right, bottom = frame.info['strip']
            red = [y for y in range(0, 3840, 4) if (lambda p: p[0] > 200 and p[1] < 60 and p[2] < 60)(frame.getpixel((1080, y)))]
            self.assertTrue(red and min(red) >= bottom, (size, frame.info['strip'], red[:2]))
            self.assertIn('Words', feature.caption_script(frame, 'Hello there.', 0, 1))

    def test_a_landscape_video_has_none(self):
        frame = self.frame('video', (900, 900), (90, 120, 90))
        self.assertIsNone(feature.caption_script(frame, 'Hello there.', 0, 1))


if __name__ == '__main__':
    unittest.main()
