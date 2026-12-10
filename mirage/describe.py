"""YouTube title, description and tags for a DJ Velvet Purple release, laid out like the most-viewed uploads on big
house/disco channels: artist - title at the top, a short hook line, subscribe call, track details, photo credit, a
"perfect for" keyword line and hashtags. The photo credit lives here only (never drawn on the video).
Nothing here may mention AI.

    python3 mirage/describe.py --title T --style afro --key "C minor" --bpm 121 --format video|short \
        --mood "one line on the mood and instruments" --photographer NAME --photo-page URL
"""
import argparse, re, json, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))

GENRE = {'disco': 'Disco', 'nudisco': 'Nu-Disco', 'afro': 'Afro House', 'deep': 'Deep House', 'melodic': 'Melodic House',
         'tropical': 'Tropical House', 'house': 'House', 'vocal': 'Vocal House', 'tech': 'Tech House', 'progressive': 'Progressive House',
         'chill': 'Chill House', 'french': 'French House', 'trance': 'Trance', 'futurebass': 'Future Bass', 'indiedance': 'Indie Dance', 'funky': 'Funky House', 'soulful': 'Soulful House', 'organic': 'Organic House',
         'amapiano': 'Amapiano', 'rnb': 'R&B', 'hiphop': 'Hip Hop'}
TAGS = {'disco': ['disco', 'discohouse', 'funkydisco'], 'nudisco': ['nudisco', 'discohouse', 'indiedance'],
        'afro': ['afrohouse', 'afrobeats', 'amapiano'], 'deep': ['deephouse', 'chillhouse', 'lofihouse'],
        'melodic': ['melodichouse', 'melodictechno', 'chillout'], 'tropical': ['tropicalhouse', 'summervibes', 'beachhouse'],
        'house': ['housemusic', 'pianohouse', 'classichouse'], 'vocal': ['vocalhouse', 'housemusic', 'soulfulhouse'],
        'tech': ['techhouse', 'clubmusic', 'minimalhouse'], 'progressive': ['progressivehouse', 'summermusic', 'edm'],
        'soulful': ['soulfulhouse', 'deephouse', 'housemusic'], 'french': ['frenchhouse', 'filterhouse', 'discohouse'],
        'trance': ['trance', 'upliftingtrance', 'progressivetrance'], 'futurebass': ['futurebass', 'chillmusic', 'melodicbass'],
        'indiedance': ['indiedance', 'nudisco', 'darkdisco'], 'amapiano': ['amapiano', 'amapianomix', 'logdrum'],
        'rnb': ['rnb', 'rnbsoul', 'slowjams'], 'hiphop': ['hiphop', 'rap', 'lovesong']}
USES = {'disco': 'sunset drives, rooftop parties and dancing at home', 'nudisco': 'late-night drives, city lights and dance floors',
        'afro': 'beach parties, workouts and sunset sessions', 'deep': 'pool days, night swims, studying and relaxing',
        'melodic': 'road trips, sunsets and focus sessions', 'tropical': 'beach days, pool parties and summer mornings',
        'house': 'rooftop afternoons, workouts and pre-party', 'vocal': 'summer parties, gym sessions and good-mood days',
        'tech': 'club nights, gym sessions and driving', 'progressive': 'festival sunsets, road trips and running',
        'soulful': 'golden-hour drives, Sunday sessions and dinner parties', 'french': 'late-night drives, house parties and dancing',
        'trance': 'festival sunsets, night drives and workouts', 'futurebass': 'sunset drives, gaming sessions and feel-good days',
        'indiedance': 'late-night drives, warehouse parties and running', 'amapiano': 'weekend braais, rooftop parties and dancing',
        'rnb': 'late nights, slow dances and quiet drives', 'hiphop': 'night drives, workouts and good-mood days'}
NOT_HOUSE = {'amapiano': ['amapiano music', 'amapiano songs'], 'rnb': ['rnb music', 'r&b love song'], 'hiphop': ['hip hop music', 'rap love song']}


# Hit format by default (Sello, 10 Dec 2026: "they must use today's hit-style titles"): per style, title references
# ("<Artist> Style/Vibes/Sounds/Rhythm") and the comparable popular artists for the "For fans of" line. They describe
# the sound only; the description says the song is original and not affiliated with them.
HIT_REFS = {
    'deep': (['Black Coffee Sounds', 'Lane 8 Vibes', 'Kerri Chandler Style', 'Disclosure Vibes'], 'Black Coffee, Lane 8, Kerri Chandler, Disclosure'),
    'melodic': (['Ben Böhmer Vibes', 'Lane 8 Style', 'RÜFÜS DU SOL Sounds', 'Tinlicker Vibes'], 'Ben Böhmer, Lane 8, RÜFÜS DU SOL, Tinlicker'),
    'progressive': (['Eric Prydz Style', 'Avicii Vibes', 'Deadmau5 Sounds'], 'Eric Prydz, Avicii, Deadmau5, Cristoph'),
    'afro': (['Black Coffee Sounds', 'Keinemusik Vibes', 'Rampa Style', 'Adam Port Vibes'], 'Black Coffee, Keinemusik, Adam Port, Rampa'),
    'house': (['David Guetta Rhythm', 'Calvin Harris Style', 'Fisher Vibes'], 'David Guetta, Calvin Harris, Fisher, Purple Disco Machine'),
    'tropical': (['Kygo Style', 'Thomas Jack Vibes', 'Matoma Sounds', 'Felix Jaehn Vibes'], 'Kygo, Thomas Jack, Matoma, Felix Jaehn'),
    'nudisco': (['Purple Disco Machine Vibes', 'Dua Lipa Groove', 'Breakbot Style'], 'Purple Disco Machine, Dua Lipa, Breakbot, Parcels'),
    'soulful': (['Black Coffee Sounds', 'Louie Vega Style', 'Disclosure Vibes'], 'Black Coffee, Louie Vega, Disclosure, Honey Dijon'),
    'indiedance': (['Bob Moses Sounds', 'Moderat Style', 'Tale Of Us Vibes'], 'Bob Moses, Moderat, Tale Of Us, Röyksopp'),
    'french': (['Daft Punk Style', 'Justice Vibes', 'Cassius Sounds'], 'Daft Punk, Justice, Cassius, Breakbot'),
    'trance': (['Armin van Buuren Style', 'Above & Beyond Vibes', 'Tiësto Sounds'], 'Armin van Buuren, Above & Beyond, Tiësto, Gareth Emery'),
    'disco': (['Purple Disco Machine Vibes', 'Nile Rodgers Groove', 'Dua Lipa Disco'], 'Purple Disco Machine, Nile Rodgers, Dua Lipa, Jessie Ware'),
    'futurebass': (['Illenium Style', 'Flume Vibes', 'San Holo Sounds'], 'Illenium, Flume, San Holo, Said The Sky'),
    'tech': (['Fisher Vibes', 'Chris Lake Style', 'John Summit Sounds'], 'Fisher, Chris Lake, John Summit, Dom Dolla'),
    'vocal': (['David Guetta Rhythm', 'Duke Dumont Vibes', 'Jax Jones Style'], 'David Guetta, Duke Dumont, Jax Jones, Joel Corry'),
    'amapiano': (['Black Coffee Sounds', 'Kabza Vibes', 'Uncle Waffles Style', 'Tyla Vibes'], 'Black Coffee, Kabza De Small, Uncle Waffles, Tyla'),
    'hiphop': (['J. Cole Flow', 'Drake Vibes', 'Kendrick Style', 'Anderson .Paak Vibes'], 'J. Cole, Drake, Kendrick Lamar, Anderson .Paak'),
    'rnb': (['SZA Style', 'Ed Sheeran Pop Vibes', 'H.E.R. Vibes', 'Jhené Aiko Style'], 'SZA, Ed Sheeran, H.E.R., Jhené Aiko'),
}
HIT_USES = {'amapiano': ['Beach Music', 'Party Music', 'Dance Music'], 'hiphop': ['Road Trip Music', 'Workout Music', 'Late Night Music'],
            'rnb': ['Late Night Music', 'Slow Dance Music', 'Chill Music'], 'tropical': ['Beach Music', 'Summer Music', 'Pool Party Music'],
            'deep': ['Late Night Music', 'Chill Music', 'Study Music'], 'melodic': ['Road Trip Music', 'Hiking Sounds', 'Sunset Music'],
            'progressive': ['Road Trip Music', 'Running Music', 'Sunset Music'], 'trance': ['Workout Music', 'Night Drive Music', 'Festival Music'],
            'tech': ['Workout Music', 'Club Music', 'Driving Music']}
THEME_SONG = [('break-up', 'Breakup Song'), ('heartbreak', 'Heartbreak Song'), ('missing', 'Missing You Song'), ('commitment', 'Wedding Song'),
              ('', 'Love Song')]


def hit_parts(style, title, theme, artist, short):
    """Default hit-style title parts (title references, uses) and the 'For fans of' artists, varied by title, <= 100 chars."""
    refs, fans = HIT_REFS.get(style, (['David Guetta Rhythm', 'Kygo Style'], 'David Guetta, Kygo, Calvin Harris'))
    h = sum(map(ord, title))
    uses_pool = HIT_USES.get(style, ['Road Trip Music', 'Beach Music', 'Party Music'])
    song = next(v for k, v in THEME_SONG if k in (theme or ''))
    for n_refs, n_uses in ((2, 2), (2, 1), (1, 2), (1, 1), (0, 1)):
        r = [refs[(h + i) % len(refs)] for i in range(n_refs)]
        u = ([uses_pool[h % len(uses_pool)]] if n_uses == 2 else []) + [song]
        t = f'{artist} - {title} | ' + (', '.join(r) + ' | ' if r else '') + ', '.join(u) + (' #shorts' if short else '')
        if len(t) <= 100: return ', '.join(r), ', '.join(u), fans
    return '', song, fans


PHOTO_TAG = {'bikini': 'bikini beach', 'fashion': 'summer fashion', 'nature': 'tropical scenery', 'couple': 'romantic couple'}
# Love-song search words per theme (every song is about a moment in a romantic relationship, Sello 29 Nov 2026)
THEME_TAGS = [('break-up', ['breakup song', 'sad love song']), ('heartbreak', ['heartbreak song', 'sad love song']),
              ('making up', ['love song', 'second chance love song']), ('jealousy', ['love song', 'relationship song']),
              ('argument', ['relationship song', 'love song']), ('missing', ['missing you song', 'long distance love song']),
              ('commitment', ['love song', 'wedding song']), ('success', ['love song', 'couple goals song']),
              ('got away', ['sad love song', 'love song']), ('rekindled', ['love song', 'old flame song']),
              ('moving on', ['moving on song', 'love song']), ('', ['love song', 'romantic song'])]


def site_of(url):
    return 'Pixabay' if 'pixabay.com' in (url or '') else ('Pexels' if 'pexels.com' in (url or '') else 'Unsplash')


def find_spec(title):
    for f in sorted(glob.glob(os.path.join(HERE, 'songs', 'mtr*.json')), reverse=True):
        try: sp = json.load(open(f))
        except Exception: continue
        if sp.get('title', '').lower() == title.lower() and sp.get('status') != 'dropped': return sp
    return None


def clean_lyrics(text):
    out = []
    for ln in (text or '').splitlines():
        ln = ln.strip()
        m = re.fullmatch(r'\[(.+?)\]', ln)
        if m: out += ['', m.group(1).title()]      # [Chorus] -> blank line + "Chorus"
        elif ln: out.append(ln)
    return '\n'.join(out).strip()


def make(title, style, key, bpm, fmt, mood, photographer, photo_page, photo_kind='bikini', artist='DJ Velvet Purple', vocals=False, spec=None,
         sounds_like=None, uses=None, fans=None):
    g = GENRE.get(style, style.title()); short = fmt == 'short'
    spec = spec or find_spec(title) or {}
    theme = spec.get('theme') or ''
    lyrics = clean_lyrics((spec.get('source') or {}).get('lyrics')) if vocals else ''
    extra = (spec.get('photo') or {}).get('extra', [])
    ttags = next(t for k, t in THEME_TAGS if k in theme)
    kind = '' if vocals else ' Instrumental'          # a sung song drops 'Instrumental' everywhere
    yt_title = f'{title} - {artist} | {g}{kind}' + (' #shorts' if short else '')
    # Hit format (Sello, 10 Dec 2026): "Act - Title | Kygo Style, Black Coffee Sounds | Road Trip Music, Love Song".
    # The references describe the sound only ("Style", "Sounds", "Vibes", "Rhythm"); never "feat." or anything that
    # suggests the named artists made or endorsed the song.
    if sounds_like is None and vocals:          # hit format is the default for every sung release
        sounds_like, uses, fans = hit_parts(style, title, theme, artist, short)
    if sounds_like:
        yt_title = f'{artist} - {title} | {sounds_like} | {uses or g}' + (' #shorts' if short else '')
    elif uses:
        yt_title = f'{artist} - {title} | {uses}' + (' #shorts' if short else '')
        assert len(yt_title) <= 100, f'title too long for YouTube ({len(yt_title)}): shorten the references or uses'
    tags = TAGS.get(style, [g.lower().replace(' ', '').replace('-', '')])
    hashtags = ' '.join('#' + t for t in tags + ([] if vocals else ['instrumental']) + ['summermix', re.sub(r'[^A-Za-z0-9]', '', artist), 'MirageTropicalRecords'] + (['shorts'] if short else []))
    text = '\n'.join([
        f'🎧 {artist} - {title} ({g}{kind})',
        '',
        mood,
        '',
    ] + ([f'🔥 Written to be a hit: a radio-ready {g} love song with a big, singable hook.',
          f'🎧 For fans of {fans}' + ' (an original Mirage Tropical Records song, not affiliated with them).', ''] if fans else []) + [
        f'🔔 Subscribe to Mirage Tropical Records for new {g.lower()} every day, and tap the bell so you never miss a drop.',
        '👍 Like, comment and share if this one hits.',
        '',
        f'🎵 Track: {title}',
        f'🎤 Artist: {artist}',
        '💿 Label: Mirage Tropical Records',
        f'🎚 Genre: {g}' + ('' if vocals else ' (Instrumental)'),
        f'🎹 Key: {key} · {bpm} BPM',
        '',
    ] + ([f'💔 About: {theme.split(" (")[0]}', ''] if theme else []) + ([f'📝 LYRICS - {title}', lyrics, ''] if lyrics else []) + [
        f'📸 Photo{"s" if extra else ""}: {photographer} on {site_of(photo_page)} - {photo_page}',
    ] + [f'📸 {e.get("photographer")} on {site_of(e.get("page"))} - {e.get("page")}' for e in extra] + [
        '',
        f'{g} for {USES.get(style, "summer days, parties and chill sessions")}. Beach vibes, summer mix, '
        f'{g.lower()} {"short" if short else "music"} 2026.',
        '',
        hashtags])
    tag_list = [g.lower(), f'{g.lower()}{" song" if vocals else " instrumental"}', f'{g.lower()} 2026', *(NOT_HOUSE[style] if style in NOT_HOUSE else ['vocal house' if vocals else 'instrumental', 'house music']), 'summer mix', 'beach vibes',
                artist, 'Mirage Tropical Records', title, f'{artist} {title}', PHOTO_TAG.get(photo_kind, 'summer vibes'), 'summer vibes', key] + (ttags + [f'{title} lyrics'] if theme or lyrics else [])
    if fans:
        tag_list += [f'{a.strip().lower()} style' for a in fans.split(',')][:4] + [f'{g.lower()} hit', 'new music 2026'] + [u.strip().lower() for u in (uses or '').split(',') if u.strip()][:3]
        assert len(text) <= 5000, f'description too long ({len(text)}): shorten the mood line'
    return {'yt_title': yt_title, 'description': text, 'tags': tag_list}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for k in ('title', 'style', 'key', 'bpm', 'mood', 'photographer', 'photo-page'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--format', choices=['video', 'short'], default='video')
    ap.add_argument('--artist', default='DJ Velvet Purple')
    ap.add_argument('--photo-kind', choices=['bikini', 'fashion', 'nature', 'couple'], default='bikini')
    ap.add_argument('--spec', help='the song spec (default: found in mirage/songs/ by title); its lyrics, theme and extra photo credits go in the text')
    ap.add_argument('--vocals', action='store_true', help='a sung song (no "Instrumental" in the text)')
    ap.add_argument('--sounds-like', help='hit format: style references for the title, e.g. "Kygo Style, Black Coffee Sounds"')
    ap.add_argument('--uses', help='hit format: listening uses for the title, e.g. "Road Trip Music, Love Song"')
    ap.add_argument('--fans', help='hit format: comparable popular artists for the "For fans of" line, e.g. "Kygo, Black Coffee"')
    a = ap.parse_args()
    print(json.dumps(make(a.title, a.style, a.key, a.bpm, a.format, a.mood, a.photographer, a.photo_page, a.photo_kind, a.artist, a.vocals, json.load(open(a.spec)) if a.spec else None,
                          a.sounds_like, a.uses, a.fans), indent=1, ensure_ascii=False))
