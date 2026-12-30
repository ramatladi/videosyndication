#!/usr/bin/env python3
"""Writes bem021 (video), bem021_s and bem021_s2 (Shorts), 30 Dec 2026. Run from the repo root."""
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
s1 = base("bem021_s", 9049, "short", "The Coupon Binder", "checkout_lane", 75, "mtr015", 40, 121,
          "saving every penny (a penny saved is a penny earned) vs time is money (four hours of scissors is a lot of money)",
          "My roommate took 300 coupons to the store. The register ended up owing HER 🧾 #shorts",
          "Constance clips coupons for four hours to save every single penny. Her roommate Laszlo believes time is money, and he just wants one soda.\n"
          "Moral: time and money are both worth saving. You just can't always save both at once.\n"
          "Music: \"Ember Savanna\" by Sahel Bloom (Mirage Tropical Records)\n\n#memes #comedy #cartoon #coupons #shorts",
          ["memes", "funny cartoon", "coupons", "grocery store", "saving money", "roommates", "frugal", "shorts"])
s1["cast"] = [NAR,
    {"id": "constance", "name": "Constance", "kind": "human", "color": "#8d5524", "hair": {"style": "bun", "color": "#3e2723"},
     "top": {"color": "#8e24aa", "pattern": "dots", "pattern_color": "#ffd54f"}, "bottom": "#4a148c",
     "accessories": ["glasses:#00897b", "scarf:#ff7043"]},
    {"id": "laszlo", "name": "Laszlo", "kind": "human", "color": "#ffdbac", "hair": {"style": "spiky", "color": "#5d4037"},
     "top": {"color": "#0288d1", "pattern": "stripes", "pattern_color": "#e1f5fe"}, "bottom": "#263238",
     "accessories": ["cap:#ffb300"]}]
s1["lines"] = [
    L("Constance brought three hundred coupons to the grocery store. Her roommate Laszlo just came along for the ride.",
      scene="checkout_lane", cast=["constance", "laszlo"], shot="W", props={"constance": "papers"}, face={"constance": GRIN, "laszlo": FLAT}, after="ding"),
    L("She had spent four hours that morning clipping them at the kitchen table.",
      scene="coupon_flat", shot="W", face={"constance": HAPPY, "laszlo": TIRED}),
    L("Constance believes a penny saved is a penny earned. Every single penny.",
      shot="constance", acts={"constance": "hips"}, face={"constance": GRIN}),
    L("Laszlo believes time is money. And four hours of scissors is a lot of money.",
      shot="laszlo", acts={"laszlo": "facepalm"}, face={"laszlo": GLUM}),
    L("At the checkout, Constance handed over the first coupon. Then the second. Then the next two hundred and ninety-eight.",
      scene="checkout_lane", shot="W", props={"constance": "papers"}, face={"constance": GRIN, "laszlo": SHOCK}, after="boing"),
    L("Laszlo could have walked home in twenty minutes. But it was snowing, and Constance had the car keys.",
      shot="TWO", who=["constance", "laszlo"], props={"constance": "car_key"}, face={"constance": HAPPY, "laszlo": FLAT}),
    L("The scanner beeped out a beat, and the line behind them started to sway. By minute twenty, the whole line was dancing.",
      shot="W", face={"constance": HAPPY, "laszlo": HAPPY}, dance=10),
    L("At minute forty, the register gave a little cough, and its drawer sprang open.",
      scene="checkout_lane_owed", shot="W", face={"constance": SHOCK, "laszlo": SHOCK}, after="ding"),
    L("The store owed Constance three dollars and twelve cents.",
      shot="constance", props={"constance": "cash"}, face={"constance": GRIN}),
    L("Five hours of work, and the store paid Constance three dollars and twelve cents. She's calling it a raise. Laszlo is calling a taxi.",
      shot="TWO", who=["constance", "laszlo"], props={"laszlo": "phone"}, face={"constance": GRIN, "laszlo": FLAT}, after="rimshot"),
]

# ---------- Video: use it or lose it ----------
v = base("bem021", 9048, "video", "Use It or Lose It", "ye_office", 120, "mtr022", 30, 123,
         "spend it all (an unspent budget is a budget that gets cut) vs give it back (money you don't need goes back where it came from)",
         "Our teams each had $5,000 to spend by New Year's. My coworker bought a popcorn machine 🍿",
         "Marlowe and Fitz each run a team, and each team has five thousand dollars of budget that disappears at midnight on New Year's Eve. Fitz spends it all. Marlowe gives it back.\n"
         "Moral: money you were given isn't money you have to spend. Doing the right thing can still come with cake.\n"
         "Music: \"Silver Tideline\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #officelife #work",
         ["memes", "funny cartoon", "office", "budget", "use it or lose it", "coworkers", "work life", "office party", "animation"])
v["cast"] = [NAR,
    {"id": "marlowe", "name": "Marlowe", "kind": "human", "color": "#c68642", "hair": {"style": "ponytail", "color": "#212121"},
     "top": {"color": "#5e35b1", "pattern": "suit", "pattern_color": "#d1c4e9"}, "bottom": "#311b92",
     "accessories": ["glasses:#e53935"]},
    {"id": "fitz", "name": "Fitz", "kind": "human", "color": "#f1c27d", "hair": {"style": "curly", "color": "#ef6c00"},
     "top": {"color": "#43a047", "pattern": "stripes", "pattern_color": "#fff176"}, "bottom": "#3e2723",
     "accessories": ["beard:#ef6c00", "beanie:#1e88e5"]},
    {"id": "quimby", "name": "Ms. Quimby", "kind": "human", "color": "#ffdbac", "hair": {"style": "short", "color": "#9e9e9e"},
     "top": {"color": "#00897b", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#004d40",
     "accessories": ["glasses:#3949ab", "scarf:#f06292"]}]
AT3 = {"marlowe": -200, "quimby": 300, "fitz": 1120}
v["lines"] = [
    L("Fitz has thirty-six hours to spend five thousand dollars. So does Marlowe. Only one of them is going shopping.",
      scene="ye_office", cast=["marlowe", "fitz"], shot="W", props={"fitz": "cash"}, face={"marlowe": FLAT, "fitz": GRIN}, after="ding"),
    L("It's what is left of each team's budget. Whatever isn't spent by midnight on New Year's Eve disappears, and next year's budget shrinks to match.",
      shot="W", acts={"marlowe": "think"}, face={"marlowe": FLAT, "fitz": SHOCK}),
    L("Fitz believes an unspent budget is a budget that gets cut. Spend all of it, and next year they'll give you more.",
      shot="fitz", acts={"fitz": "arms_up"}, face={"fitz": GRIN}),
    L("Marlowe believes money you don't need should go back where it came from, even if next year's budget shrinks.",
      shot="marlowe", acts={"marlowe": "cross"}, face={"marlowe": FLAT}),
    L("Before she had finished the sentence, Fitz was at the office supply warehouse.",
      scene="office_mart", cast=["fitz"], shot="W", at={"fitz": 930}, acts={"fitz": "point"}, face={"fitz": GRIN}, after="boing"),
    L("He bought forty beanbags, a disco ball, and a popcorn machine taller than he is.",
      shot="W", at={"fitz": 930}, acts={"fitz": "arms_up"}, face={"fitz": GRIN}),
    L("Marlowe called to ask what a popcorn machine had to do with work. Fitz explained that it was for morale, and morale is work.",
      shot="W", at={"fitz": 930}, props={"fitz": "phone"}, face={"fitz": GRIN}),
    L("By that evening, his team's desks had disappeared under beanbags.",
      scene="ye_office_full", cast=["marlowe", "fitz"], shot="W", face={"fitz": HAPPY, "marlowe": SHOCK}, after="rimshot"),
    L("Marlowe signed her team's five thousand dollars back over to Finance, untouched.",
      scene="finance_floor", cast=["marlowe", "quimby"], shot="W", props={"marlowe": "papers"}, face={"marlowe": HAPPY, "quimby": FLAT}),
    L("Ms. Quimby, the head of Finance, had never seen anybody give money back. She took off her glasses, and put them back on.",
      shot="quimby", face={"quimby": SHOCK}),
    L("Then Finance did what every department does with money it didn't expect. It threw a party.",
      scene="finance_party", shot="W", acts={"quimby": "arms_up"}, face={"quimby": GRIN, "marlowe": SHOCK}, after="ding"),
    L("Marlowe was the guest of honor. It turns out accountants can really dance.",
      shot="W", face={"marlowe": HAPPY, "quimby": HAPPY}, dance=14, dance_who=["marlowe", "quimby"]),
    L("Fitz brought the popcorn machine down, and it was a huge hit. Ms. Quimby asked who had paid for it.",
      scene="finance_party_pop", cast=["marlowe", "quimby", "fitz"], shot="W", at=AT3, acts={"quimby": "point"}, face={"quimby": FLAT, "fitz": SHOCK}),
    L("Technically, Finance had.",
      shot="fitz", face={"fitz": GLUM}, after="rimshot"),
    L("Both budgets ended up at the same party. Only one of them was invited.",
      shot="TWO", who=["marlowe", "fitz"], acts={"fitz": "shrug"}, face={"marlowe": GRIN, "fitz": FLAT}, after="rimshot"),
]

# ---------- Short 2: the early birthday ----------
s2 = base("bem021_s2", 9050, "short", "An Hour Early", "brunch_early", 70, "mtr023", 30, 120,
          "punctuality (being early shows people you care) vs efficiency (being early just means waiting)",
          "My girlfriend shows up an hour early to everything. Even her own surprise party 🎈 #shorts",
          "Imogen arrives an hour early to everything. Her boyfriend Barnaby arrives exactly on time, which Imogen calls late. For her birthday, he plans a surprise.\n"
          "Moral: being early is a kind of love. So is planning around somebody who always is.\n"
          "Music: \"Static Lagoon\" by Neon Tamarind (Mirage Tropical Records)\n\n#memes #comedy #cartoon #relationships #shorts",
          ["memes", "funny cartoon", "surprise party", "birthday", "always early", "couple", "relationships", "shorts"])
s2["cast"] = [NAR,
    {"id": "imogen", "name": "Imogen", "kind": "human", "color": "#e0ac69", "hair": {"style": "afro", "color": "#4e342e"},
     "top": {"color": "#fb8c00", "pattern": "stripes", "pattern_color": "#fff3e0"}, "bottom": "#5d4037",
     "accessories": ["bow:#00acc1"]},
    {"id": "barnaby", "name": "Barnaby", "kind": "human", "color": "#ffdbac", "hair": {"style": "short", "color": "#fdd835"},
     "top": {"color": "#d81b60", "pattern": "dots", "pattern_color": "#fce4ec"}, "bottom": "#37474f",
     "accessories": ["glasses:#212121"]}]
s2["lines"] = [
    L("Imogen arrives an hour early to everything. Today she was so early for brunch, the chairs were still upside down. Her boyfriend Barnaby came too, under protest.",
      scene="brunch_early", cast=["imogen", "barnaby"], shot="W", acts={"imogen": "wave"}, face={"imogen": GRIN, "barnaby": TIRED}, after="ding"),
    L("Imogen believes being early shows people you care.",
      shot="imogen", acts={"imogen": "hips"}, face={"imogen": GRIN}),
    L("Barnaby believes being early just means waiting for the people you care about.",
      shot="barnaby", acts={"barnaby": "shrug"}, face={"barnaby": FLAT}),
    L("So for her birthday, Barnaby planned a surprise party for eight o'clock, and told her dinner was at nine. He knew she'd come an hour early.",
      shot="TWO", who=["imogen", "barnaby"], acts={"barnaby": "think"}, face={"barnaby": GRIN, "imogen": HAPPY}),
    L("She knew he knew. She came at seven. Barnaby had blown up exactly one balloon.",
      scene="party_flat", shot="W", face={"barnaby": SHOCK, "imogen": GRIN}, after="boing"),
    L("So the birthday girl blew up her own balloons, and the two of them danced the streamers up around the room.",
      scene="party_flat_up", shot="W", face={"imogen": HAPPY, "barnaby": HAPPY}, dance=10),
    L("At five to eight, Barnaby ran out for candles. When he came back, twelve guests and the birthday girl jumped out and surprised him.",
      scene="party_flat_full", shot="W", props={"barnaby": "candle"}, face={"barnaby": SHOCK, "imogen": GRIN}, after="ding"),
    L("Now Barnaby tells her everything starts at midnight, and naps until half past eleven. She's there by eleven.",
      shot="TWO", who=["imogen", "barnaby"], acts={"barnaby": "facepalm"}, face={"imogen": GRIN, "barnaby": FLAT}, after="rimshot"),
]

for spec in (v, s1, s2):
    json.dump(spec, open(f"bem/specs/{spec['slug']}.json", "w"), indent=1, ensure_ascii=False)
    print(spec['slug'], len(spec['youtube_title']), spec['youtube_title'])
