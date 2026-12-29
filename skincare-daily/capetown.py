"""Dermatology Cape Town channel (@DermatologyCapeTown): formats beyond the single-product feature (Sello, 13 Dec 2026).

dermatology.capetown is now the flagship store with its own checkout (invoice, EFT, Dermalogica delivers), so this
channel mixes formats instead of one product explainer a day, and every upload sends viewers to the store's own product
pages. Each day the Short and the regular video get two different formats from a rotation:

  feature  - one product, from its listing (the original format)
  compare  - two products of the same kind side by side, each described only from its own listing
  buy      - how to order the product on dermatology.capetown, step by step (every third guide: the Namibia store)
  routine  - a three-step morning routine (cleanser, the product, SPF or serum), each step from that product's own directions
  qa       - three questions answered from the listing: what is it, who is it for, how do you use it

Rules that still hold: facts only from each product's own dermalogica.co.za listing; no "better", review, clinical or
results claims; no text on screen (narrator, wordmark and product photos only); American English; product named in the
title and spoken. The store's own terms (invoice, 3-day EFT window, delivery) come from STORE below, which mirrors
config/market-stores.json in ramatladi/xneelo-site-redesigns; update both together. Prices and the sale stay in the
description only, never in the narration (a video outlives a price).

Every upload also gets its own look and voice: accent color, backdrop treatment, product alignment and one of several
American female voices, chosen from the item's slug so the same item always renders the same way.
"""
import hashlib, re

CT = 'dermatology.capetown'
STORE = {
    'origin': 'https://dermatology.capetown',
    'checked': '2026-12-12',  # config/market-stores.json revision in xneelo-site-redesigns
    'za': {'base': '/', 'days': 'two to four working days', 'free_from': 'nine hundred and fifty rand', 'fee': 'one hundred rand',
           'days_desc': '2 to 4 working days', 'free_desc': 'R950', 'fee_desc': 'R100'},
    'na': {'base': '/namibia/', 'days': 'five to eight working days', 'free_from': 'nine hundred and fifty Namibian dollars',
           'days_desc': '5 to 8 working days', 'free_desc': 'N$950', 'fee_desc': 'N$125 in Windhoek, N$245 elsewhere'},
    'pay_days': 3,
}
# Never name the operating company in a skincare video, title or description (Sello, 30 Dec 2026).
DISCLOSURE = ('Dermatology Cape Town is an independent online store. It is not Dermalogica. When you check out, we email your invoice; once it is paid we place the order with Dermalogica '
              'South Africa on your behalf.')
NUM = {2: 'two', 3: 'three', 5: 'five', 7: 'seven'}
SHORT_ROT = ['compare', 'buy', 'qa', 'routine', 'feature']
VIDEO_ROT = ['buy', 'compare', 'routine', 'feature', 'qa']  # never the same format as the day's Short
VOICES = ['af_heart', 'af_bella', 'af_aoede', 'af_nicole', 'af_sarah', 'af_kore', 'af_nova']
ACCENTS = [(179, 138, 54), (196, 92, 28), (31, 111, 139), (122, 92, 23), (166, 62, 74), (46, 125, 96), (92, 74, 160)]
BACKDROPS = ['blur', 'duotone', 'paper']


def fmt_for(date, slot_format):
    import datetime as dt
    k = dt.date.fromisoformat(date).toordinal()
    return (SHORT_ROT if slot_format == 'short' else VIDEO_ROT)[k % 5]


def market_for(date):
    """Every third buying guide covers the Namibia store."""
    import datetime as dt
    return 'na' if (dt.date.fromisoformat(date).toordinal() // 5) % 3 == 2 else 'za'


def style_for(slug, short):
    h = int(hashlib.sha256(slug.encode()).hexdigest(), 16)
    return {'voice': VOICES[h % len(VOICES)], 'accent': list(ACCENTS[(h // 7) % len(ACCENTS)]),
            'backdrop': BACKDROPS[(h // 53) % len(BACKDROPS)],
            'product_alignment': None if short else ['left', 'right', None][(h // 311) % 3]}


def store_url(handle, market='za'):
    return f"{STORE['origin']}{STORE[market]['base']}p/{handle}/"


# ---------------------------------------------------------------- product kinds (companions)
def kind(sk, p):
    t = p['title'].lower(); c = set(sk.cats(p))
    if 'body' in t or 'body' in c: return 'body'
    if sk.parse(p)['inside'] or c & {'skin_kits_and_sets'} or re.search(r'\bkit\b|\bset\b|\bduo\b|\btrio\b', t): return 'kit'
    if 'spf' in t or 'spf' in c: return 'spf'
    if re.search(r'foliant|peel|exfoli', t) or 'exfoliants' in c: return 'exfoliant'
    if re.search(r'cleans|wash|precleanse', t) or 'cleansers' in c: return 'cleanser'
    if re.search(r'toner|mist|spray', t) or 'toners' in c: return 'toner'
    if re.search(r'\beye', t) or 'eye_treatments' in c: return 'eye'
    if re.search(r'masque|mask', t) or 'masques' in c: return 'mask'
    if re.search(r'serum|booster|oil\b|concentrate|drops', t) or c & {'facial_oils_and_serums', 'concentrated_boosters'}: return 'serum'
    if re.search(r'cream|moistur|lotion|gel|balm|jelly|hydrat', t) or 'moisturisers' in c: return 'moisturizer'
    return 'other'


KIND_WORD = {'spf': 'sunscreens', 'cleanser': 'cleansers', 'exfoliant': 'exfoliants', 'toner': 'toners', 'eye': 'eye products',
             'mask': 'masques', 'serum': 'serums', 'moisturizer': 'moisturizers', 'body': 'body products', 'kit': 'kits', 'other': 'products'}


def night_only(sk, p):
    """True when the product's own directions (or name) keep it to the evening, so it never enters a morning routine."""
    how = ' '.join(sk.parse(p)['how']).lower()
    return bool(re.search(r'\b(?:night|retinol|overnight)\b', p['title'].lower())
                or (re.search(r'\bnightly\b|\bovernight\b|before (?:going to )?bed|at night\b|\bevenings?\b', how) and not re.search(r'\bmorning\b|twice daily|\bdaytime\b', how)))


def _variant(p):
    return next((v for v in p['variants'] if v['sku'] and v['available']), None)


def _companion(sk, p, v, role):
    return {'role': role, 'handle': p['handle'], 'title': p['title'], 'sku': v['sku'], 'variant': v['title'], 'variant_id': v['id']}


FALLBACK = {'compare': ['routine', 'qa', 'buy', 'feature'], 'routine': ['compare', 'qa', 'buy', 'feature'],
            'qa': ['buy', 'feature'], 'buy': ['qa', 'feature'], 'feature': ['qa', 'buy']}


def companions(sk, item, P, taken_names, taken_skus, recent, avoid=()):
    """The day's format for this slot and the companion products it needs. Tries the rotation's format first, then its
    fallbacks, skipping formats in `avoid` (the channel's other slot that day) where it can."""
    for fmt in [item['ct_format']] + FALLBACK[item['ct_format']]:
        if fmt in avoid and fmt != 'feature': continue
        got = _companions(sk, dict(item, ct_format=fmt), P, taken_names, taken_skus, recent)
        if got: return got
    return 'feature', []


def _companions(sk, item, P, taken_names, taken_skus, recent):
    main = next(p for p in P if p['handle'] == item['handle']); mk = kind(sk, main)
    fmt = item['ct_format']
    if fmt == 'qa':
        f = sk.parse(main)
        return (fmt, []) if f['how'] and (f['recommended'] or f['benefits']) else None
    def pool(want, extra=lambda p: True):
        out = []
        for p in P:
            name = sk.clean(p['title']).lower()
            # hard: the channel's own products today and companions already chosen; soft: another channel's product today
            if p['handle'] == main['handle'] or name in taken_names['hard'] or name in sk.PACKSHOT_BAN or kind(sk, p) not in want or not extra(p):
                continue
            v = next((v for v in p['variants'] if v['sku'] and v['available'] and v['sku'] not in taken_skus), None)
            if v: out.append((name in taken_names['soft'], -min(recent.get(name, 99), 99), p['handle'], p, v))
        return [x[1:] for x in sorted(out, key=lambda x: x[:3])]
    if fmt == 'compare':
        if mk in ('kit', 'other'): return None
        c = pool({mk}, lambda p: len(sk.parse(p)['benefits']) >= 1 and sk.parse(p)['how'])
        if not c: return None
        _, _, p, v = c[0]
        return fmt, [_companion(sk, p, v, 'versus')]
    if fmt == 'routine':
        if mk in ('kit', 'body', 'cleanser', 'exfoliant', 'mask') or night_only(sk, main): return None  # the script is a morning routine
        step1 = pool({'cleanser'}, lambda p: bool(sk.parse(p)['how']))
        last = pool({'serum', 'toner'} if mk == 'spf' else {'spf'}, lambda p: bool(sk.parse(p)['how']) and not night_only(sk, p))
        if not step1 or not last: return None
        a, b = step1[0], next((x for x in last if x[1] != step1[0][1]), None)
        if not b: return None
        return fmt, [_companion(sk, a[2], a[3], 'step1'), _companion(sk, b[2], b[3], 'step2' if mk == 'spf' else 'step3')]
    return fmt, []


# ---------------------------------------------------------------- scripts
def _first(x, n=1):
    return [s for s in x if s][:n]


def _lc(s):
    return s[:1].lower() + s[1:] if s and not re.match(r'^[A-Z]{2,}', s) else s


def _scene(say, chapter, image=None, images=None, kind_='figure'):
    d = dict(type=kind_, say=say, chapter=chapter)
    if image: d['image'] = image
    if images: d['images'] = images
    return d


def _sizes(sk, p):
    return [v['title'] for v in p['variants'] if v['available'] and re.match(r'^[\d.]+\s?(?:ml|g|oz)\b', v['title'] or '', re.I)]


def _facts(sk, p):
    f = sk.parse(p)
    am = sk.american
    tag = am(f['tagline']) or (am(f['benefits'][0]) if f['benefits'] else '')
    ben = [y.strip() for x in f['benefits'] for y in re.split(r',\s+(?=[A-Z][a-z]+s\b)', am(x)) if y.strip()]
    return dict(f=f, tag=tag.rstrip('.'), desc=[am(x) for x in f['description']], ben=ben, how=[am(x) for x in f['how']],
                rec=am(f['recommended']).rstrip('.') if f['recommended'] else '', name=sk.clean(p['title']),
                sp=sk.spoken(sk.clean(p['title'])), N=sk.tcase(sk.clean(p['title'])), sizes=_sizes(sk, p))


def _clean_dir(sk, h):
    h = re.sub(r'^[A-Za-z][\w\-+ ]{2,50}:\s*', '', h)
    return h.rstrip('.') + '.'


def _credential():
    return _scene("First, dermatology dot capetown isn't run by dermatologists or doctors. This is general product information "
                  "from each product's store listing.", 'Before we start', kind_='note')


def script(sk, fmt, it, p, pics, short, comps, market, pack):
    """Scenes for one Cape Town item. comps: [(companion dict, product, [image files])]. None = format not possible."""
    a = _facts(sk, p); su = sk.say_units; W = sk.words
    pic = lambda i: pics[i % len(pics)]
    sc = []
    if fmt == 'compare':
        (cb, pb, ib), = comps; b = _facts(sk, pb); kw = KIND_WORD[kind(sk, p)]
        sc.append(_scene(f"Dermalogica {a['sp']}, or Dermalogica {b['sp']}? Two {kw}, side by side, each one in its own words.",
                         'Side by side', images=[pack, ib[0]], kind_='cover'))
        if not short: sc.append(_credential())
        for x, im in ((a, pic(1)), (b, ib[1 % len(ib)])):
            lead = x['desc'][0] if x['desc'] else (x['tag'] + '.')
            sc.append(_scene(su(f"{x['sp']}. " + W(18 if short else 55, lead, *x['desc'][1:2])), x['N'], image=im))
        if not short:
            ba, bb = a['ben'][:2], b['ben'][:2]
            if ba and bb:
                sc.append(_scene(su(f"What each one does. {a['sp']}: " + '; '.join(_lc(y.rstrip('.')) for y in ba) + f". {b['sp']}: "
                                    + '; '.join(_lc(y.rstrip('.')) for y in bb) + '.'), 'What each one does', images=[pic(2), ib[2 % len(ib)]]))
            if a['rec'] or b['rec']:
                parts = [f"The listing for {x['sp']} recommends it for {_lc(x['rec'])}." for x in (a, b) if x['rec']]
                sc.append(_scene(su(' '.join(parts)), 'Who each one is for', images=[pic(3), ib[3 % len(ib)]]))
            sc.append(_scene(su(f"How to use them. {a['sp']}: " + _lc(W(30, *a['how'])) + f" {b['sp']}: " + _lc(W(30, *b['how']))),
                             'How to use each one', images=[pic(4), ib[4 % len(ib)]]))
            if len(a['sizes']) + len(b['sizes']) >= 3:
                sz = lambda x: (' and '.join(x['sizes']) if x['sizes'] else 'one size')
                sc.append(_scene(su(f"Sizes: {a['sp']} comes in {sz(a)}; {b['sp']} in {sz(b)}."), 'Sizes', images=[pic(5), ib[5 % len(ib)]]))
        if a['tag'] and b['tag']:
            sc.append(_scene(su(f"In one line each. {a['sp']}: {_lc(a['tag'])}. {b['sp']}: {_lc(b['tag'])}. "
                                "Choose the one that matches what your skin needs."), 'Which one fits', images=[pack, ib[0]]))
        sc.append(_scene("Both are on dermatology dot capetown. The links to each are in the description.", 'Where to buy',
                         images=[pack, ib[0]], kind_='end'))
        return sc
    if fmt == 'buy':
        S = STORE[market]; na = market == 'na'
        where = 'dermatology dot capetown slash namibia' if na else 'dermatology dot capetown'
        sc.append(_scene(f"How to order Dermalogica {a['sp']} from Dermatology Cape Town{' in Namibia' if na else ''}, step by step.",
                         'How to order', kind_='cover'))
        if not short: sc.append(_credential())
        if not short and (a['tag'] or a['desc']):
            sc.append(_scene(su(f"Here's what it is. " + W(45, *(a['desc'][:2] or [a['tag'] + '.']))), 'What it is', image=pic(0)))
        sizes = a['sizes']
        size_line = (f" Pick your size: it comes in {', '.join(sizes[:-1])} and {sizes[-1]}." if len(sizes) > 1 else '')
        if short:
            sc.append(_scene(su(f"Open {where} and find {a['sp']}, or tap the link.{size_line} Add it to your cart and check out. "
                                f"Nothing is charged at checkout."), 'Steps one and two', image=pic(1)))
            sc.append(_scene(f"Your invoice arrives by email straight away. Pay by EFT within {NUM[STORE['pay_days']]} days, and we order it "
                             f"from Dermalogica in your name. Delivery takes {S['days']}.", 'Steps three and four', image=pic(2)))
        else:
            sc.append(_scene(su(f"Step one. Open {where} and search for {a['sp']}, or tap the link in the description.{size_line}"),
                             'Step 1: Find it and pick a size', image=pic(1)))
            sc.append(_scene("Step two. Add it to your cart and check out with your delivery details. Nothing is charged at checkout.",
                             'Step 2: Check out', image=pic(2)))
            sc.append(_scene(f"Step three. Your invoice arrives by email straight away. Pay it by EFT within {NUM[STORE['pay_days']]} days.", 'Step 3: Pay your invoice', image=pic(3)))
            sc.append(_scene(f"Step four. Once it's paid, we place your order with Dermalogica in your name, and the courier delivers "
                             f"in {S['days']}{', with SMS tracking' if not na else ''}.", 'Step 4: Delivery', image=pic(4)))
            sc.append(_scene(f"Delivery is free from {S['free_from']}" + (f"; below that it's {S['fee']} anywhere in South Africa."
                                                                          if not na else '. Fees for smaller orders are on the store.'),
                             'Delivery costs', image=pic(5)))
            if a['how']:
                sc.append(_scene(su("When it arrives, here's how the listing says to use it. " + W(45, *a['how'])), 'How to use it', image=pic(6)))
        sc.append(_scene(f"That's how to order Dermalogica {a['sp']}. The product link is in the description.", 'Product link', kind_='end'))
        return sc
    if fmt == 'routine':
        role = 'step3' if kind(sk, p) == 'spf' else 'step2'
        rows = sorted([(role, p, pics, a)] + [(c['role'], pp, im, _facts(sk, pp)) for c, pp, im in comps], key=lambda r: r[0])
        if len(rows) != 3: return None
        names = [r[3]['sp'] for r in rows]
        packs = [(r[2][0] if r[1] is not p else pack) for r in rows]
        sc.append(_scene(f"A three step morning routine built around Dermalogica {a['sp']}: "
                         f"{names[0]}, then {names[1]}, then {names[2]}.", 'Morning routine', kind_='cover', images=packs))
        if not short: sc.append(_credential())
        for n, (_, pp, im, x) in enumerate(rows, 1):
            if not x['how']: return None
            d = W(16 if short else 45, *x['how'])
            why = '' if short or not x['tag'] else f" In its listing's words: {_lc(x['tag'])}."
            sc.append(_scene(su(f"Step {['one', 'two', 'three'][n - 1]}: {x['sp']}. " + d + why), f"Step {n}: {x['N']}",
                             image=(im[0] if pp is not p else pic(0))))
        sc.append(_scene("All three are on dermatology dot capetown. The links are in the description.", 'Shop the routine', kind_='end', images=packs))
        return sc
    if fmt == 'qa':
        if not (a['how'] and (a['rec'] or a['ben'])): return None
        sc.append(_scene(f"Dermalogica {a['sp']}: three questions, answered from its own listing.", 'Three questions', kind_='cover'))
        if not short: sc.append(_credential())
        sc.append(_scene(su("What is it? " + W(18 if short else 60, *(a['desc'][:2] or [a['tag'] + '.']))), 'What is it?', image=pic(0)))
        who = (f"Who is it for? The listing recommends it for {_lc(a['rec'])}." if a['rec']
               else "What does it do? It " + _lc(a['ben'][0].rstrip('.')) + '.')
        if not short and a['ben'][:3] and a['rec']:
            who += ' It ' + '; it '.join(_lc(y.rstrip('.')) for y in a['ben'][:2]) + '.'
        sc.append(_scene(su(who), 'Who is it for?' if a['rec'] else 'What does it do?', image=pic(1)))
        sc.append(_scene(su("How do you use it? " + W(18 if short else 60, *a['how'])), 'How do you use it?', image=pic(2)))
        if not short and len(a['sizes']) > 1:
            sc.append(_scene(su(f"And one more: it comes in {', '.join(a['sizes'][:-1])} and {a['sizes'][-1]}."), 'Sizes', image=pic(3)))
        sc.append(_scene(f"That's Dermalogica {a['sp']}. It's on dermatology dot capetown, linked in the description.", 'Where to buy', kind_='end'))
        return sc
    return None


# ---------------------------------------------------------------- titles and search metadata
TITLES = {
    'compare': (['Dermalogica {A} vs {B} #shorts', '{A} or {B}? Dermalogica Side by Side #shorts'],
                ['Dermalogica {A} vs {B}: Which One Fits Your Routine?', 'Dermalogica {A} vs {B} Compared: Benefits, Directions, Sizes',
                 '{A} or {B}? Dermalogica {K} Side by Side', 'Dermalogica {A} vs {B}']),
    'buy': (['How to Buy Dermalogica {A} Online in {C} #shorts', 'Order Dermalogica {A} in 4 Steps ({C}) #shorts', 'Buy Dermalogica {A} Online #shorts'],
            ['How to Buy Dermalogica {A} Online in {C}, Step by Step', 'Where to Buy Dermalogica {A} in {C}: Order Online, Pay by EFT',
             'Dermalogica {A}: How to Order Online in {C}', 'How to Buy Dermalogica {A} Online']),
    'routine': (['3-Step Morning Routine with Dermalogica {A} #shorts', 'Dermalogica Morning Routine: {A} #shorts'],
                ['Dermalogica Morning Routine: {S1}, {A} and {S3}', '3-Step Dermalogica Morning Routine with {A}',
                 'Dermalogica {A} Morning Routine in 3 Steps']),
    'qa': (['Dermalogica {A}: Who Is It For? #shorts', 'Is Dermalogica {A} Right for You? #shorts', 'Dermalogica {A} Explained #shorts'],
           ['Dermalogica {A}: What It Is, Who It Is For and How to Use It', 'Is Dermalogica {A} Right for You? 3 Questions Answered',
            'Dermalogica {A} Explained: 3 Questions Answered']),
}
THUMBS = {'compare': ['Which one fits?', 'Side by side', 'This or that?'], 'buy': ['Order in 4 steps', 'How to order', 'Buy it online'],
          'routine': ['3-step morning', 'Morning routine', 'AM routine'], 'qa': ['3 questions', 'Who is it for?', 'Is it for you?'],
          'feature': ['Daily sun care pick', 'How to use it', 'What it does']}


def title_for(sk, fmt, it, a_name, comps, used, short, market, n):
    pool = TITLES[fmt][0 if short else 1]
    A = sk.tcase(a_name)
    B = sk.tcase(sk.clean(comps[0][1]['title'])) if comps else ''
    names = {c['role']: sk.tcase(sk.clean(pp['title'])) for c, pp, _ in comps}
    K = KIND_WORD[kind(sk, comps[0][1])].title() if comps else ''
    C = 'Namibia' if market == 'na' else 'South Africa'
    for j in range(len(pool)):
        t = pool[(n + j) % len(pool)].format(A=A, B=B, K=K, C=C, S1=names.get('step1', ''), S3=names.get('step3', names.get('step2', '')))
        if len(t) <= 100 and t.lower() not in used and a_name.lower() in t.lower(): return t
    return None


def tags_for(sk, fmt, a_name, comps, market):
    names = [a_name] + [sk.clean(pp['title']) for _, pp, _ in comps]
    t = []
    for nm in names:
        t += [f'dermalogica {nm}'.lower(), nm.lower()]
    if fmt == 'compare' and comps: t.insert(0, f'{a_name} vs {sk.clean(comps[0][1]["title"])}'.lower())
    t += {'buy': ['buy dermalogica online', f'how to buy dermalogica {a_name}'.lower(), f'dermalogica {"namibia" if market == "na" else "south africa"}',
                  'where to buy dermalogica', 'dermalogica online store'],
          'routine': ['morning skincare routine', 'dermalogica routine', 'skincare routine steps', 'daily spf routine'],
          'qa': [f'how to use dermalogica {a_name}'.lower(), f'is dermalogica {a_name} good for me'.lower()],
          'compare': ['dermalogica comparison', f'which dermalogica {KIND_WORD[kind(sk, comps[0][1])] if comps else "product"}'.lower()],
          'feature': [f'how to use dermalogica {a_name}'.lower()]}[fmt]
    t += ['dermalogica cape town', 'dermatology cape town', 'dermalogica south africa', 'buy dermalogica online', 'skincare cape town', 'daily sun care']
    out, total = [], 0
    for x in dict.fromkeys(re.sub(r'[<>,]', '', x).strip() for x in t if x):
        if total + len(x) + 1 > 440: continue
        out.append(x); total += len(x) + 1
    return out


def hashtags_for(sk, a_name, short):
    return f"#Dermalogica #{re.sub(r'[^A-Za-z0-9]', '', sk.american(sk.tcase(a_name)))} #DermatologyCapeTown" + (' #shorts' if short else '')


def adapt(sk, item, it, p, cat, imgs, pics, date, used_titles, n, reviewed=None, skip=()):
    """Turn a written Cape Town item into its day's format. Returns (item, problem or None)."""
    short = item['format'] == 'short'; fmt = it.get('ct_format') or 'feature'; market = it.get('ct_market', 'za')
    comps = []
    for c in it.get('companions', []):
        L = imgs.get(c['sku'], [])
        L = sk.review_selection(L, (reviewed or {}).get(c['sku']), skip)
        if len(L) < 1 or L[0]['file'] in skip: return item, f"companion {c['title']} has no reviewed packshot"
        files = [L[0]['file']] + [x['file'] for x in L[1:] if not sk.NOPE.search(x['url']) and x['file'] not in skip]
        comps.append((c, cat[c['handle']], files))
    item['ct_format'] = fmt; item['store'] = 'own'; item['market'] = market
    item.update(style_for(item['slug'], short))
    item['product_url'] = store_url(it['handle'], market)
    item['listing_url'] = f"https://dermalogica.co.za/products/{it['handle']}"
    name = item['product_name']
    if fmt != 'feature':
        sc = script(sk, fmt, it, p, pics, short, comps, market, item['packshot'])
        if not sc:
            fmt = 'feature'; item['ct_format'] = fmt; comps = []
        else:
            inside = [x for x in item['scenes'] if x.get('kicker') == "WHAT'S INSIDE"]
            if inside and fmt in ('buy', 'qa'): sc.insert(1, dict(inside[0], chapter="What's inside"))  # kit contents, from its own listing
            item['scenes'] = sc
            item['slug'] = re.sub(r'^capetown-', f'capetown-{fmt}-', item['slug'])
            item.update(style_for(item['slug'], short))
    else:
        for s in item['scenes']:
            if s['type'] == 'end': s['say'] = f"That's Dermalogica {item['spoken_name']}. It's on dermatology dot capetown, linked in the description."
    item['companions'] = [dict(c, packshot=files[0], images=files, product_name=sk.clean(pp['title']),
                               store_url=store_url(c['handle'], market), listing_url=f"https://dermalogica.co.za/products/{c['handle']}")
                          for c, pp, files in comps]
    if fmt != 'feature':
        t = title_for(sk, fmt, it, name, comps, used_titles, short, market, n)
        if t:
            used_titles.discard(item['title'].lower()); item['title'] = t; used_titles.add(t.lower())
        k = int(hashlib.sha256(item['slug'].encode()).hexdigest(), 16)
        item['thumb']['text'] = THUMBS[fmt][k % len(THUMBS[fmt])]
        item['thumb']['texts'] = THUMBS[fmt]
        item['angle'] = f'ct-{fmt}'
    item['thumb']['kicker'] = 'CAPE TOWN'
    others = ', '.join('Dermalogica ' + sk.clean(pp['title']) for _, pp, _ in comps)
    item['lead'] = {
        'feature': f"Dermalogica {name}: what it does and how to use it, from the Cape Town daily sun care desk. Buy it online at Dermatology Cape Town: {item['product_url']}",
        'compare': f"Dermalogica {name} vs {others}: what each one does, who it is for and how to use it, side by side. Shop both at Dermatology Cape Town: {item['product_url']}",
        'buy': f"How to buy Dermalogica {name} online in {'Namibia' if market == 'na' else 'South Africa'}: check out at Dermatology Cape Town, pay your invoice by EFT, and Dermalogica delivers. Order here: {item['product_url']}",
        'routine': f"A 3-step Dermalogica morning routine with {name} and {others}, each step from that product's own directions. Shop the routine: {item['product_url']}",
        'qa': f"Dermalogica {name}: what it is, who it is for and how to use it, answered from its listing. Buy it online at Dermatology Cape Town: {item['product_url']}",
    }[fmt]
    item['tags'] = tags_for(sk, fmt, name, comps, market)
    item['hashtags'] = hashtags_for(sk, name, short)
    if comps:
        item['facts'] = item['facts'][:3] + [f"{sk.clean(pp['title'])}: {_facts(sk, pp)['tag']}" for _, pp, _ in comps if _facts(sk, pp)['tag']]
    return item, None


def description(v, chapters, D=None, as_lines=False):
    """YouTube description for a Cape Town upload: search-first lead with the store link, then the store's own terms."""
    m = v.get('market', 'za'); S = STORE[m]
    lines = [v['lead'], '', DISCLOSURE, '']
    lines += ['Products in this video:', f"• Dermalogica {v['product_name']}: {v['product_url']}"]
    lines += [f"• Dermalogica {c['product_name']}: {c['store_url']}" for c in v.get('companions', [])]
    lines += ['']
    if chapters:
        lines += ['Chapters:', chapters, '']
    lines += [f'• {f}' for f in v['facts']] + ['']
    lines += ['How ordering works at Dermatology Cape Town:',
              '1. Add products to your cart and check out with your delivery details. Nothing is charged at checkout.',
              f"2. Your invoice arrives by email straight away. Pay by EFT within {STORE['pay_days']} days.",
              '3. Once paid, we place your order with Dermalogica South Africa in your name.',
              f"4. Courier delivery in {S['days_desc']}. Free delivery from {S['free_desc']}; below that {S['fee_desc']}.",
              f"Store prices are below Dermalogica's regular prices at the time of upload; the store shows the current price. "
              f"Store terms checked {STORE['checked']}.", '']
    if m == 'na':
        lines += ['Namibia store (prices in N$): https://dermatology.capetown/namibia/', '']
    else:
        lines += ['Ordering from Namibia? https://dermatology.capetown/namibia/', '']
    if v.get('credential_line'):
        lines.append(f"{v['domain']} is not run by dermatologists or doctors.")
    srcs = [v.get('listing_url')] + [c['listing_url'] for c in v.get('companions', [])]
    lines += ['General product information, not medical advice. Product details from the official product listing'
              + ('s' if len(srcs) > 1 else '') + f" ({', '.join(s for s in srcs if s)}, checked {v['checked']}).", '',
              'Shop all products: https://dermatology.capetown/', '',
              'Product images: Dermalogica South Africa store listings.', 'Narration: Kokoro text-to-speech.', '', v['hashtags']]
    return lines if as_lines else '\n'.join(lines)
