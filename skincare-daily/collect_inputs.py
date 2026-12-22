"""Prepare official catalog and variant image inputs for the existing human-reviewed pipeline."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.robotparser import RobotFileParser

import sk

STORE = 'https://dermalogica.co.za'
AGENT = 'SkincareCatalogue/1.0'
HOSTS = {'dermalogica.co.za', 'www.dermalogica.co.za', 'cdn.shopify.com'}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read(url, *, image=False, limit=8_000_000, waits=(5, 20)):
    """One store response. A 'slow down' answer (429/503) is waited out and asked for again, at most twice: on 17 Dec 2026
    one run lost 45 listings to HTTP errors (code not logged) and planned from a thin catalog."""
    for wait in (*waits, None):
        try:
            return read_once(url, image=image, limit=limit)
        except HTTPError as error:
            if error.code not in (429, 503) or wait is None:
                raise
            asked = str(error.headers.get('Retry-After') or '') if error.headers else ''
            time.sleep(min(60, max(wait, int(asked) if asked.isdigit() else 0)))


def read_once(url, *, image=False, limit=8_000_000):
    parts = urlsplit(url)
    if parts.scheme != 'https' or parts.netloc not in HOSTS or (not image and parts.netloc != 'dermalogica.co.za'):
        raise ValueError('Unexpected product source')
    if image and not parts.path.startswith(('/s/files/', '/cdn/shop/')):
        raise ValueError('Unrecognized product image path')
    req = Request(url, headers={'User-Agent': AGENT, 'Accept': 'image/jpeg,image/png,image/webp' if image else '*/*'})
    with build_opener(NoRedirect).open(req, timeout=25) as response:
        if image and response.headers.get_content_type() not in {'image/jpeg', 'image/png', 'image/webp'}:
            raise ValueError('Expected an image')
        data = response.read(limit + 1)
        if not 0 < len(data) <= limit:
            raise ValueError('Empty or oversized store response')
        return data


class ListingText(HTMLParser):
    """Only read the product page's main text, excluding scripts and navigation."""
    blocked = {'script', 'style', 'header', 'footer', 'nav', 'template', 'noscript', 'svg'}

    def __init__(self, fragment=False):
        super().__init__()
        self.active = fragment
        self.skip = 0
        self.words = []

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.active = True
        if tag in self.blocked:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag == 'main':
            self.active = False
        if tag in self.blocked:
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if self.active and not self.skip:
            self.words.append(data)

    @classmethod
    def extract(cls, html, **kwargs):
        parser = cls(**kwargs)
        parser.feed(html)
        parser.close()
        return ' '.join(' '.join(parser.words).split())


def listing(product):
    handle = product['handle']
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,180}', handle):
        raise ValueError('Unexpected product handle')
    variants = []
    for v in product['variants']:
        sku = str(v.get('sku') or '')
        if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}', sku):
            continue
        variants.append({'id': int(v['id']), 'title': v['title'], 'sku': sku,
                         'price': v['price'], 'available': v.get('available') is True,
                         'img': (v.get('featured_image') or {}).get('src')})
    if not any(v['available'] for v in variants):
        return None
    body = ListingText.extract(product.get('body_html') or '', fragment=True)
    text = ListingText.extract(read(STORE + '/products/' + handle).decode('utf-8'))
    if not text or product['title'].strip().lower() not in text.lower():
        raise ValueError('Product page identity could not be confirmed')
    return dict(handle=handle, title=product['title'], type=product.get('product_type'),
                tags=product['tags'], variants=variants, body=body, text=text[:9000],
                images=[dict(src=i['src'], w=i.get('width'), h=i.get('height'), variant_ids=i.get('variant_ids', []))
                        for i in product['images']])


def catalog():
    rules = RobotFileParser()
    rules.parse(read(STORE + '/robots.txt').decode('utf-8').splitlines())
    source = {}
    for page in range(1, 6):
        path = f'/products.json?limit=250&page={page}'
        if not rules.can_fetch(AGENT, STORE + path):
            raise ValueError('Store does not allow catalog reads')
        rows = json.loads(read(STORE + path, limit=20_000_000))['products']
        for product in rows:
            if product['handle'] in source:
                raise ValueError('Duplicate product in paginated feed')
            source[product['handle']] = product
        if len(rows) < 250:
            break
    else:
        raise ValueError('Incomplete catalog pagination')
    def collect(product):
        if not rules.can_fetch(AGENT, STORE + '/products/' + product['handle']):
            return None
        try:
            return listing(product)
        except (ValueError, OSError, KeyError) as error:
            print('Skipped listing:', product['handle'], type(error).__name__, getattr(error, 'code', ''))
            return None
    with ThreadPoolExecutor(max_workers=3) as workers:
        products = [p for p in workers.map(collect, source.values()) if p]
    if not products:
        raise ValueError('No current verified listings')
    print('Feed:', len(source), 'verified available listings:', len(products))
    return {'fetched': dt.datetime.now(dt.timezone.utc).isoformat(), 'products': products}


def images(item, product):
    urls = sk.image_list(product, item['sku'])
    found = []
    for index, url in enumerate(urls):
        try:
            payload = read(url + ('&' if '?' in url else '?') + 'width=1400', image=True)
            found.append(dict(url=url, sha256=hashlib.sha256(payload).hexdigest(),
                              b64=base64.b64encode(payload).decode('ascii')))
        except (ValueError, OSError):
            if index == 0:
                raise ValueError('Missing exact packshot for ' + item['sku']) from None
    if len(found) < 2:
        raise ValueError('Missing secondary images for ' + item['sku'])
    return item['sku'], found


def collect(date, media, directory):
    directory.mkdir(parents=True, exist_ok=True)
    data = catalog()
    products = {p['handle']: p for p in data['products']}
    snapshot = directory / 'catalog.json'
    snapshot.write_text(json.dumps(data))
    sk.WORK = str(directory.resolve())
    picks = sk.plan(date, str(snapshot), media)
    if not picks:
        raise ValueError('No eligible products. Keep existing quality rules.')
    with ThreadPoolExecutor(max_workers=3) as pool:
        wanted = sk.needed(picks)  # slot products plus Cape Town companions (compare / routine)
        pictures = dict(pool.map(lambda it: images(it, products[it['handle']]), wanted))
    if len(pictures) != len(wanted):
        raise ValueError('Duplicate SKU in daily plan')
    bundle = directory / 'images.json'
    bundle.write_text(json.dumps(pictures))
    print('Ready for review:', len(picks), 'slots,', sum(map(len, pictures.values())), 'photos')
    print('No video was rendered or posted.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('media')
    parser.add_argument('output', type=Path)
    parser.add_argument('--date', type=dt.date.fromisoformat)
    args = parser.parse_args()
    tomorrow = dt.datetime.now(dt.timezone(dt.timedelta(hours=2))).date() + dt.timedelta(days=1)
    collect(str(args.date or tomorrow), args.media, args.output)
