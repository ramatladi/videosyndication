#!/usr/bin/env python3
"""Writes bem022 (video), bem022_s and bem022_s2 (Shorts), 31 Dec 2026. Run from the repo root."""
import json

NAR = {"id": "nar", "name": "Narrator", "kind": "narrator", "voice": {"id": "am_michael", "pitch": 0, "tempo": 1.06}}
HAPPY = {"eye": "happy", "mouth": "smile"}
GRIN = {"eye": "happy", "brows": "raised", "mouth": "smile"}
SHOCK = {"eye": "big", "brows": "raised", "mouth": "flat"}
GLUM = {"brows": "worried", "mouth": "frown"}
FLAT = {"mouth": "flat"}
TIRED = {"eye": "sleepy", "brows": "worried", "mouth": "flat"}


def base(slug, ident, fmt, title, scene, target, song, offset, bpm, dilemma, ytitle, desc, tags):
    v = fmt == 'video'
    return {"engine": "cast", "brand": "bem", "desk": False, "min_seconds": 25, "music": "file", "music_bed": 0.2, "fps": 25,
            "id": ident, "slug": slug, "format": fmt, "title": title, "scene": scene, "target_seconds": target,
            "intro_seconds": 1.0 if v else 0.6, "outro_seconds": 2.8 if v else 2.4, "ident_seconds": 1.1 if v else 0.9,
            "outro_card_seconds": 2.0 if v else 1.8, "music_file": f"out/{song}.master.wav", "music_offset": offset, "music_bpm": bpm,
            "dilemma": dilemma, "youtube_title": ytitle, "description": desc, "tags": tags}


def L(text, **kw):
    d = {"spk": "nar", "text": text}; d.update(kw); return d


# ---------- Short 1: the coupon binder ----------
# ---------- Short 1: No-Spend January ----------
s1 = base("bem022_s", 9052, "short", "No-Spend January", "sib_flat", 78, "mtr024", 32, 124,
          "the letter of the rule (no money changes hands, so trading everything counts) vs the spirit of the rule (the point is to want less)",
          "My sister did No-Spend January. She never stopped shopping 🔁 #shorts",
          "Tilda and her brother Ambrose both try a No-Spend January: thirty-one days, not one dollar. Tilda keeps the rule by trading. Ambrose keeps it by wanting less.\n"
          "Moral: not spending money isn't the same as not shopping. Sometimes the best deal is wanting less.\n"
          "Music: \"Basalt Lantern\" by Saltglass Society (Mirage Tropical Records)\n\n#memes #comedy #cartoon #nospend #shorts",
          ["memes", "funny cartoon", "no spend january", "saving money", "siblings", "swap meet", "new year", "shorts"])
s1["cast"] = [NAR,
    {"id": "tilda", "name": "Tilda", "kind": "human", "color": "#f1c27d", "hair": {"style": "long", "color": "#d84315"},
     "top": {"color": "#fdd835", "pattern": "stripes", "pattern_color": "#7e57c2"}, "bottom": "#37474f",
     "accessories": ["beanie:#43a047"]},
    {"id": "ambrose", "name": "Ambrose", "kind": "human", "color": "#8d5524", "hair": {"style": "short", "color": "#1a1a1a"},
     "top": {"color": "#00897b", "pattern": "hoodie", "pattern_color": "#4db6ac"}, "bottom": "#263238",
     "accessories": ["glasses:#ff7043"]}]
s1["lines"] = [
    L("Tilda and her brother Ambrose both started a No-Spend January. Thirty-one days, not one single dollar.",
      scene="sib_flat", cast=["tilda", "ambrose"], shot="W", face={"tilda": GRIN, "ambrose": HAPPY}, after="ding"),
    L("Tilda believes a rule is a rule. As long as no money changes hands, she's winning.",
      shot="tilda", acts={"tilda": "hips"}, face={"tilda": GRIN}),
    L("Ambrose believes the whole point is to stop wanting more stuff.",
      shot="ambrose", acts={"ambrose": "think"}, face={"ambrose": HAPPY}),
    L("On day two, Tilda took her bike to the swap market, and traded it for a pair of skates. Ambrose came along to carry things.",
      scene="swap_market", shot="W", props={"tilda": "skates", "ambrose": "containers"}, face={"tilda": GRIN, "ambrose": SHOCK}, after="boing"),
    L("By day nine, the skates had become a houseplant.",
      shot="W", props={"tilda": "houseplant", "ambrose": "containers"}, face={"tilda": GRIN, "ambrose": FLAT}),
    L("By day twenty, the houseplant had become a very nice jacket. Ambrose had stopped carrying things, and gone home.",
      cast=["tilda"], shot="W", frame=[150, 930], at={"tilda": 205}, props={"tilda": "jacket"}, face={"tilda": HAPPY}),
    L("Every trade ended in a victory dance, and by week three, the whole swap market was dancing with her.",
      scene="swap_market_dance", cast=["tilda"], shot="W", frame=[150, 930], at={"tilda": 205}, face={"tilda": HAPPY}, dance=10),
    L("Ambrose spent the rest of the month at home with a pot of tea, wanting nothing. He had never felt so rich.",
      scene="sib_flat_nobike", cast=["ambrose"], shot="W", frame=[150, 930], at={"ambrose": 875}, props={"ambrose": "mug"}, face={"ambrose": HAPPY}),
    L("On day thirty-one, Tilda came home from her final trade. The jacket, for a unicycle. Tilda cannot ride a unicycle.",
      scene="sib_flat_uni", cast=["tilda", "ambrose"], shot="W", face={"tilda": GRIN, "ambrose": SHOCK}, after="ding"),
    L("Zero dollars spent. Thirty-one days of shopping.",
      shot="TWO", who=["tilda", "ambrose"], face={"tilda": GRIN, "ambrose": FLAT}, after="rimshot"),
]

# ---------- Video: the year up front ----------
v = base("bem022", 9051, "video", "A Year Up Front", "stair_hall", 100, "mtr025", 36, 126,
         "pay up front for commitment (if it costs a lot, you'll show up) vs start small with what you have (the best gym is the one you already own)",
         "My neighbor paid a year up front at the fancy gym. I bought a jump rope 🏋️",
         "On New Year's Eve, Rocco pays for a whole year at the fanciest gym in town. His neighbor Coral buys a jump rope. Then January the first arrives.\n"
         "Moral: what a plan costs doesn't decide whether you stick with it. Starting with what you have often does.\n"
         "Music: \"Lilac Promenade\" by Les Nuits Pastel (Mirage Tropical Records)\n\n#memes #comedy #cartoon #newyear #fitness",
         ["memes", "funny cartoon", "new year", "gym", "resolutions", "neighbors", "fitness", "january", "animation"])
v["cast"] = [NAR,
    {"id": "rocco", "name": "Rocco", "kind": "human", "color": "#ffdbac", "hair": {"style": "bald", "color": "#6d4c41"},
     "top": {"color": "#e53935", "pattern": "stripes", "pattern_color": "#ffffff"}, "bottom": "#212121",
     "accessories": ["beard:#6d4c41", "cap:#212121"]},
    {"id": "coral", "name": "Coral", "kind": "human", "color": "#c68642", "hair": {"style": "bun", "color": "#3e2723"},
     "top": {"color": "#9ccc65", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#33691e",
     "accessories": ["scarf:#7e57c2"]}]
v["lines"] = [
    L("On New Year's Eve, Rocco paid for a whole year at the fanciest gym in town, up front. His neighbor Coral bought a jump rope.",
      scene="stair_hall", cast=["coral", "rocco"], shot="W", props={"rocco": "phone", "coral": "rope"}, face={"rocco": GRIN, "coral": HAPPY}, after="ding"),
    L("Rocco believes that if something costs a lot, you show up. Nobody wastes eleven hundred dollars.",
      shot="rocco", acts={"rocco": "arms_up"}, face={"rocco": GRIN}),
    L("Coral believes the best gym is the one you already have. Hers fits in a coat pocket.",
      shot="coral", props={"coral": "rope"}, face={"coral": HAPPY}),
    L("On January the first, Rocco arrived at six in the morning. So did the rest of the town.",
      scene="jan_gym", cast=["rocco"], shot="W", at={"rocco": 930}, face={"rocco": SHOCK}, after="boing"),
    L("Every treadmill had somebody on it, and a line of people waiting behind them.",
      shot="W", at={"rocco": 930}, acts={"rocco": "facepalm"}, face={"rocco": GLUM}),
    L("Rocco put his name down for a treadmill. There was a waiting list for the waiting list.",
      shot="W", at={"rocco": 930}, acts={"rocco": "think"}, face={"rocco": FLAT}),
    L("Forty minutes later, one finally came free. It was time to go to work.",
      shot="W", at={"rocco": 930}, acts={"rocco": "shrug"}, face={"rocco": TIRED}, after="rimshot"),
    L("Outside, Coral was skipping in the parking lot, because it was free, and nobody else was in it.",
      scene="gym_lot", cast=["coral"], shot="W", at={"coral": 150}, props={"coral": "rope"}, skip=["coral"], face={"coral": HAPPY}),
    L("Rocco stormed out to complain to somebody. The only somebody was Coral. She handed him her spare rope.",
      cast=["coral", "rocco"], shot="W", at={"coral": 150, "rocco": 930}, props={"coral": "rope", "rocco": "rope"}, skip=["coral"], face={"coral": GRIN, "rocco": SHOCK}),
    L("The skipping found a beat, and the beat turned into a dance. It was Rocco's first real workout of the year.",
      shot="W", at={"coral": 40, "rocco": 1040}, props={"coral": "rope", "rocco": "rope"}, face={"coral": HAPPY, "rocco": HAPPY}, dance=15),
    L("Now, every morning, Rocco drives to the fanciest gym in town, parks, and skips next to Coral.",
      shot="W", at={"coral": 150, "rocco": 930}, props={"coral": "rope", "rocco": "rope"}, skip=["coral", "rocco"], face={"coral": HAPPY, "rocco": GRIN}),
    L("He paid for a whole year at that gym. He spends it in the parking lot.",
      shot="TWO", who=["coral", "rocco"], at={"coral": 150, "rocco": 930}, props={"rocco": "rope"}, acts={"coral": "hips"}, face={"coral": GRIN, "rocco": FLAT}, after="rimshot"),
]

# ---------- Short 2: the official midnight ----------
s2 = base("bem022_s2", 9053, "short", "The Official Midnight", "nye_den", 72, "mtr026", 30, 121,
          "doing it officially (midnight is when the ball drops on TV, not one second before) vs being together (midnight is when everyone you love is ready to cheer)",
          "My husband only counts down with the TV. Our TV was 30 seconds late 🕛 #shorts",
          "Percival only counts down to the New Year with the ball on TV, the official way. His wife Delia thinks midnight is whenever everyone you love is ready to cheer. This year they host the party.\n"
          "Moral: being official is nice. Being there with your people is nicer.\n"
          "Music: \"Opaline Harbour\" by Aurelle Vane (Mirage Tropical Records)\n\n#memes #comedy #cartoon #newyearseve #shorts",
          ["memes", "funny cartoon", "new years eve", "countdown", "midnight", "couple", "party", "shorts"])
s2["cast"] = [NAR,
    {"id": "percival", "name": "Percival", "kind": "human", "color": "#ffdbac", "hair": {"style": "short", "color": "#8d6e63"},
     "top": {"color": "#78909c", "pattern": "suit", "pattern_color": "#eceff1"}, "bottom": "#37474f",
     "accessories": ["tie:#1e88e5", "mustache:#8d6e63"]},
    {"id": "delia", "name": "Delia", "kind": "human", "color": "#8d5524", "hair": {"style": "afro", "color": "#212121"},
     "top": {"color": "#c2185b", "pattern": "dots", "pattern_color": "#ffd54f"}, "bottom": "#4a148c",
     "accessories": ["bow:#ffd54f"]}]
FR = [150, 930]
s2["lines"] = [
    L("Percival does New Year's by the book. Midnight is when the ball drops on TV, and not one second before.",
      scene="nye_den", cast=["percival", "delia"], shot="W", acts={"percival": "point"}, face={"percival": FLAT, "delia": HAPPY}, after="ding"),
    L("Percival believes a countdown should be official. Midnight is midnight.",
      shot="percival", acts={"percival": "cross"}, face={"percival": FLAT}),
    L("His wife Delia believes midnight is whenever everybody you love is ready to cheer.",
      shot="delia", acts={"delia": "hips"}, face={"delia": GRIN}),
    L("This year they hosted the party. At a minute to twelve, fireworks lit up outside, and every guest ran out to the balcony.",
      scene="nye_den_fw", shot="W", frame=[150, 1250], acts={"delia": "point"}, face={"delia": GRIN, "percival": SHOCK}, after="boing"),
    L("Delia and the guests counted down with the fireworks, and cheered.",
      scene="nye_balcony", cast=["delia"], shot="W", frame=FR, at={"delia": 205}, acts={"delia": "arms_up"}, face={"delia": HAPPY}),
    L("Percival stayed with the TV. The TV was thirty seconds behind. He refused to start early.",
      scene="nye_den_alone", cast=["percival"], shot="W", frame=FR, at={"percival": 205}, acts={"percival": "cross"}, face={"percival": FLAT}),
    L("Thirty seconds later, Percival had the most official midnight in the building. All by himself, with a party horn.",
      shot="W", frame=FR, at={"percival": 205}, props={"percival": "noisemaker"}, face={"percival": GRIN}, after="boing"),
    L("So Delia rewound the TV, brought everybody back inside, and they all did midnight one more time, the official way. Then the whole room danced.",
      scene="nye_den_party", cast=["percival", "delia"], shot="W", face={"percival": HAPPY, "delia": HAPPY}, dance=10),
    L("Percival's resolution for next year: a faster TV.",
      shot="TWO", who=["percival", "delia"], acts={"percival": "think"}, face={"delia": GRIN, "percival": FLAT}, after="rimshot"),
]

for spec in (v, s1, s2):
    json.dump(spec, open(f"bem/specs/{spec['slug']}.json", "w"), indent=1, ensure_ascii=False)
    print(spec['slug'], len(spec['youtube_title']), spec['youtube_title'])
