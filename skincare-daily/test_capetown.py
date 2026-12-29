import unittest
import capetown as CT


class CapeTownFormats(unittest.TestCase):
    def test_short_and_video_never_share_a_format(self):
        import datetime as dt
        for n in range(30):
            d = str(dt.date(2026, 12, 14) + dt.timedelta(n))
            self.assertNotEqual(CT.fmt_for(d, 'short'), CT.fmt_for(d, 'video'))

    def test_store_links_and_disclosure(self):
        self.assertEqual(CT.store_url('x-y'), 'https://dermatology.capetown/p/x-y/')
        self.assertEqual(CT.store_url('x-y', 'na'), 'https://dermatology.capetown/namibia/p/x-y/')
        self.assertNotRegex(CT.DISCLOSURE.lower(), 'commission|affiliate')
        self.assertIn('not Dermalogica', CT.DISCLOSURE)

    def test_descriptions_never_name_the_operating_company(self):
        base = {'lead': 'Lead', 'product_name': 'X', 'product_url': 'https://dermatology.capetown/p/x/', 'facts': ['Fact'],
                'listing_url': 'https://dermalogica.co.za/products/x', 'checked': '2026-12-30', 'hashtags': '#skincare',
                'domain': CT.CT, 'credential_line': True}
        for market in ('za', 'na'):
            text = CT.description(dict(base, market=market), '0:00 Start')
            self.assertIn(CT.DISCLOSURE, text)
            self.assertNotRegex(text.lower(), r'royal[\s-]?rs|conglomerate')

    def test_skincare_sources_never_name_the_operating_company(self):
        import pathlib, re
        root = pathlib.Path(__file__).resolve().parent.parent
        files = [f for d in ('skincare-daily', 'skincare-launch') for f in (root / d).rglob('*')
                 if f.suffix in ('.py', '.json') and not f.name.startswith('test_')]
        self.assertGreater(len(files), 10)
        self.assertEqual([str(f) for f in files if re.search(r'royal[\s-]?rs|conglomerate', f.read_text(), re.I)], [])

    def test_style_is_stable_per_item_and_varies(self):
        self.assertEqual(CT.style_for('capetown-a', False), CT.style_for('capetown-a', False))
        looks = {tuple(map(str, CT.style_for(f'capetown-{i}', False).values())) for i in range(20)}
        self.assertGreater(len(looks), 10)
        self.assertTrue(all(CT.style_for(f's{i}', True)['product_alignment'] is None for i in range(10)))

    def test_night_products_stay_out_of_morning_routines(self):
        import sk
        def p(title, how): return {'title': title, 'body': '', 'text': f'View full details benefits Smooths skin how to use {how} ingredients Water'}
        self.assertTrue(CT.night_only(sk, p('dynamic skin retinol serum', 'Apply nightly.')))
        self.assertTrue(CT.night_only(sk, p('plain serum', 'Use nightly, before bed.')))
        self.assertFalse(CT.night_only(sk, p('circular hydration serum', 'Smooth over face and neck morning and night.')))


if __name__ == '__main__':
    unittest.main()
