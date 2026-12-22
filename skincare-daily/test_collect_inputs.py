import unittest
from unittest.mock import patch
import collect_inputs as c


class StoreTests(unittest.TestCase):
    def test_main_only(self):
        sample = '<nav>advert</nav><main>Product A<script>junk</script><b>Details</b></main>footer'
        self.assertEqual(c.ListingText.extract(sample), 'Product A Details')
        self.assertEqual(c.ListingText.extract('<b>One</b> two', fragment=True), 'One two')

    def test_wrong_source_rejected(self):
        for url in ('http://dermalogica.co.za/products/item', 'https://example.com/a.jpg',
                    'https://cdn.shopify.com/outside/sku.png'):
            with self.assertRaises(ValueError):
                c.read(url, image=True)

    def test_busy_store_is_retried_but_not_forever(self):
        busy = c.HTTPError('u', 429, 'busy', {'Retry-After': '7'}, None)
        with patch.object(c.time, 'sleep') as nap, patch.object(c, 'read_once', side_effect=[busy, b'ok']):
            self.assertEqual(c.read('u'), b'ok'); nap.assert_called_once_with(7)
        with patch.object(c.time, 'sleep'), patch.object(c, 'read_once', side_effect=[busy] * 3) as tries:
            with self.assertRaises(c.HTTPError): c.read('u')
            self.assertEqual(tries.call_count, 3)
        gone = c.HTTPError('u', 404, 'gone', {}, None)
        with patch.object(c, 'read_once', side_effect=gone) as tries:
            with self.assertRaises(c.HTTPError): c.read('u')
            self.assertEqual(tries.call_count, 1)

    def test_missing_packshot_cannot_promote_lifestyle_photo(self):
        with patch.object(c.sk, 'image_list', return_value=['packshot', 'photo']), \
                patch.object(c, 'read', side_effect=[OSError(), b'photo']):
            with self.assertRaisesRegex(ValueError, 'exact packshot'):
                c.images({'sku': '123'}, {})

    def test_variant_identity_and_product_description(self):
        product = {'handle': 'product-a', 'title': 'Product A', 'body_html': '<p>Original facts</p>',
                   'tags': [], 'variants': [{'id': 2, 'title': '5 ml', 'available': True, 'price': '100',
                                             'sku': '123', 'featured_image': {'src': 'packshot'}}], 'images': []}
        with patch.object(c, 'read', return_value=b'<main>Product A Details</main>'):
            listing = c.listing(product)
            self.assertEqual(listing['variants'][0]['img'], 'packshot')
            self.assertEqual(listing['body'], 'Original facts')
        with patch.object(c, 'read', return_value=b'<main>Some other product</main>'):
            with self.assertRaises(ValueError):
                c.listing(product)
