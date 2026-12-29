#!/usr/bin/env python3
"""Writes bem020 (video), bem020_s and bem020_s2 (Shorts), 29 Dec 2026. Run from the repo root."""
import json

NAR = {"id": "nar", "name": "Narrator", "kind": "narrator", "voice": {"id": "am_michael", "pitch": 0, "tempo": 1.06}}
HAPPY = {"eye": "happy", "mouth": "smile"}
GRIN = {"eye": "happy", "brows": "raised", "mouth": "smile"}
SHOCK = {"eye": "big", "brows": "raised", "mouth": "flat"}
GLUM = {"brows": "worried", "mouth": "frown"}
FLAT = {"mouth": "flat"}


def base(slug, ident, fmt, title, scene, target, song, offset, bpm, dilemma, ytitle, desc, tags):
    v = fmt == 'video'
    return {"engine": "cast", "brand": "bem", "desk": False, "min_seconds": 25, "music": "file", "music_bed": 0.2, "fps": 25,
            "id": ident, "slug": slug, "format": fmt, "title": title, "scene": scene, "target_seconds": target,
            "intro_seconds": 1.0 if v else 0.6, "outro_seconds": 2.8 if v else 2.4, "ident_seconds": 1.1 if v else 0.9,
            "outro_card_seconds": 2.0 if v else 1.8, "music_file": f"out/{song}.master.wav", "music_offset": offset, "music_bpm": bpm,
            "dilemma": dilemma, "youtube_title": ytitle, "description": desc, "tags": tags}


def L(text, **kw):
    d = {"spk": "nar", "text": text}; d.update(kw); return d


# ---------- Short 1: the thermostat war ----------
s1 = base("bem020_s", 9046, "short", "The Thermostat", "thermo_flat", 73, "mtr021", 40, 123,
          "comfort (life is too short to be cold) vs thrift (a sweater is cheaper than a heating bill)",
          "He keeps the heat at 62 in a hat and scarf. I keep it at 78. The cat chose 70 🐈 #shorts",
          "Cornelius keeps the heat at 62 and wears a hat and scarf indoors. His wife Yolanda keeps it at 78 and dresses for the beach. The thermostat hasn't stood still since October.\n"
          "Moral: comfort and saving can meet in the middle. Somebody just has to sit on it.\n"
          "Music: \"Amber Porchlight\" by Ellis Honeywell (Mirage Tropical Records)\n\n#memes #comedy #cartoon #marriage #shorts",
          ["memes", "funny cartoon", "thermostat", "heating bill", "marriage", "couple", "winter", "cat", "shorts"])
s1["cast"] = [NAR,
    {"id": "cornelius", "name": "Cornelius", "kind": "human", "color": "#c68642", "hair": {"style": "curly", "color": "#212121"},
     "top": {"color": "#6d4c41", "pattern": "stripes", "pattern_color": "#ffb74d"}, "bottom": "#37474f",
     "accessories": ["beanie:#2e7d32", "scarf:#c62828", "beard:#212121"]},
    {"id": "yolanda", "name": "Yolanda", "kind": "human", "color": "#ffdbac", "hair": {"style": "long", "color": "#d84315"},
     "top": {"color": "#26c6da", "pattern": "dots", "pattern_color": "#fff176"}, "bottom": "#00838f",
     "accessories": ["sunglasses"]}]
s1["lines"] = [
    L("Cornelius keeps the heat at sixty-two degrees. He says a sweater is cheaper than a heating bill. He also wears a hat and a scarf. Indoors.",
      scene="thermo_flat", cast=["cornelius", "yolanda"], shot="W", acts={"cornelius": "cross"}, face={"cornelius": GRIN, "yolanda": FLAT}, after="ding"),
    L("Yolanda, his wife, believes life is too short to be cold. She keeps it at seventy-eight, and dresses for the beach.",
      shot="yolanda", props={"yolanda": "sunscreen"}, face={"yolanda": HAPPY}),
    L("Every time she turned the dial up, he turned it right back down. The thermostat hasn't stood still since October.",
      shot="W", acts={"cornelius": "point", "yolanda": "point"}, face={"cornelius": GLUM, "yolanda": GLUM}, after="boing"),
    L("So each of them went shopping for backup.",
      scene="heater_store", shot="W", face={"cornelius": GRIN, "yolanda": GRIN}),
    L("Cornelius bought a puffy jacket.",
      shot="cornelius", props={"cornelius": "jacket"}, face={"cornelius": HAPPY}),
    L("Yolanda bought the biggest space heater in the store.",
      shot="W", acts={"yolanda": "arms_up"}, face={"yolanda": GRIN, "cornelius": SHOCK}),
    L("That night the heater roared, the dial swung, and the pipes rattled out a beat. For ten whole minutes, nobody argued.",
      scene="thermo_flat_war", shot="W", face={"cornelius": HAPPY, "yolanda": HAPPY}, dance=10),
    L("Then Admiral the cat climbed up, sat right on top of the thermostat, and turned it exactly halfway.",
      scene="thermo_flat_cat", shot="W", face={"cornelius": SHOCK, "yolanda": SHOCK}, after="ding"),
    L("Seventy degrees. Yolanda put on socks. For the first time since October, nobody touched the dial.",
      shot="TWO", who=["cornelius", "yolanda"], props={"yolanda": "socks"}, face={"cornelius": HAPPY, "yolanda": HAPPY}),
    L("Three months of arguing, settled by the only one in the house who has never paid a bill.",
      shot="TWO", who=["cornelius", "yolanda"], acts={"cornelius": "shrug", "yolanda": "shrug"}, face={"cornelius": GRIN, "yolanda": GRIN}, after="rimshot"),
]

# ---------- Video: the shortcut ----------
AT_CAR = {"prudence": -40, "cosmo": 1120}
AT_COW = {"prudence": 100, "cosmo": 960}
AT_BARN = {"prudence": -220, "cosmo": 290, "abernathy": 1120}
v = base("bem020", 9045, "video", "The Shortcut", "country_road", 114, "mtr016", 12, 124,
         "being right (half the fun of driving is being right) vs keeping the peace (a trip is only as good as the mood in the car)",
         "My best friend swore she knew a shortcut home. We passed the same cow 4 times 🐄",
         "Prudence grew up on these roads and knows every shortcut. Her best friend Cosmo would rather be happy than right. The drive home after the holidays takes a shortcut.\n"
         "Moral: you can be right, or you can enjoy the ride. Sometimes the wrong road is the best part.\n"
         "Music: \"Sunlit Ferry\" by DJ Saltwater (Mirage Tropical Records)\n\n#memes #comedy #cartoon #roadtrip #friends",
         ["memes", "funny cartoon", "road trip", "shortcut", "directions", "best friends", "holiday drive", "barn dance", "animation"])
v["cast"] = [NAR,
    {"id": "prudence", "name": "Prudence", "kind": "human", "color": "#8d5524", "hair": {"style": "long", "color": "#1a1a1a"},
     "top": {"color": "#00897b", "pattern": "suit", "pattern_color": "#ffd54f"}, "bottom": "#263238",
     "accessories": ["bow:#ff80ab"]},
    {"id": "cosmo", "name": "Cosmo", "kind": "human", "color": "#f1c27d", "hair": {"style": "spiky", "color": "#a1887f"},
     "top": {"color": "#c62828", "pattern": "stripes", "pattern_color": "#212121"}, "bottom": "#3e2723",
     "accessories": ["cap:#2e7d32", "beard:#8d6e63"]},
    {"id": "abernathy", "name": "Ms. Abernathy", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#eeeeee"},
     "top": {"color": "#1e88e5", "pattern": "stripes", "pattern_color": "#bbdefb"}, "bottom": "#5d4037",
     "accessories": ["cap:#ff9800", "scarf:#ffeb3b"]}]
v["lines"] = [
    L("Prudence and Cosmo have passed the same calm brown cow four times. Prudence is sure it's a different cow.",
      scene="country_road", cast=["prudence", "cosmo"], shot="W", at=AT_COW, acts={"prudence": "point"}, face={"prudence": GRIN, "cosmo": FLAT}, after="ding"),
    L("It started that morning, packing the car at her mom's house for the drive back to the city.",
      scene="pack_drive", shot="W", at=AT_CAR, face={"prudence": HAPPY, "cosmo": HAPPY}),
    L("Prudence grew up on these roads. She believes half the fun of driving is being right.",
      shot="prudence", acts={"prudence": "hips"}, face={"prudence": GRIN}),
    L("Her best friend Cosmo believes a road trip is only as good as the mood in the car. He would rather be happy than right.",
      shot="cosmo", acts={"cosmo": "think"}, face={"cosmo": HAPPY}),
    L("So when the phone said turn left, and Prudence said she knew a shortcut, Cosmo just put the phone away.",
      shot="TWO", who=["prudence", "cosmo"], props={"cosmo": "phone"}, acts={"prudence": "point"}, face={"prudence": GRIN, "cosmo": FLAT}, after="boing"),
    L("Two hours later, Cosmo noticed the cow. He also noticed the phone could get them home in five minutes.",
      scene="country_road", shot="W", at=AT_COW, props={"cosmo": "phone"}, face={"cosmo": SHOCK, "prudence": HAPPY}),
    L("He could be right in five minutes, or keep the peace for the rest of the drive. He kept quiet.",
      shot="cosmo", face={"cosmo": FLAT}),
    L("On the fourth pass, the cow looked at Cosmo. Cosmo looked at the cow. Neither of them said a word.",
      shot="W", at=AT_COW, face={"cosmo": FLAT, "prudence": HAPPY}, after="rimshot"),
    L("On the fifth pass, a farmer was waiting at the fence, waving them in. Cosmo stayed in the car.",
      cast=["prudence", "abernathy"], shot="W", at={"prudence": 100, "abernathy": 960}, acts={"abernathy": "wave"}, face={"abernathy": GRIN, "prudence": SHOCK}),
    L("Her name was Ms. Abernathy. She had watched them circle her farm all afternoon, and assumed they were looking for her barn dance.",
      scene="barn_dance", cast=["prudence", "cosmo", "abernathy"], shot="W", at=AT_BARN,
      acts={"abernathy": "arms_up"}, face={"abernathy": GRIN, "prudence": SHOCK, "cosmo": SHOCK}),
    L("Prudence said that was exactly where the shortcut was going.",
      shot="prudence", acts={"prudence": "arms_up"}, face={"prudence": GRIN}, after="rimshot"),
    L("The music started, and the whole barn danced, Prudence and Cosmo too. The calm brown cow had somehow got there first.",
      shot="W", at={"prudence": -230, "cosmo": 300, "abernathy": 1160}, face={"prudence": HAPPY, "cosmo": HAPPY, "abernathy": HAPPY}, dance=14),
    L("They stayed until midnight. Cosmo never once mentioned the phone.",
      shot="cosmo", face={"cosmo": HAPPY}),
    L("He could have been right in five minutes. Being wrong took four hours, and came with a barn dance.",
      shot="TWO", who=["prudence", "cosmo"], acts={"cosmo": "shrug"}, face={"cosmo": GRIN, "prudence": GRIN}, after="rimshot"),
]

# ---------- Short 2: the gingerbread hustle ----------
s2 = base("bem020_s2", 9047, "short", "The Gingerbread Hustle", "ginger_kitchen", 71, "mtr014", 30, 121,
          "passion (a hobby should stay a hobby) vs hustle (if you're good at something, never do it for free)",
          "My roommate builds gingerbread houses just for fun. I took orders for forty 🍪 #shorts",
          "Thaddeus builds gingerbread houses just for fun. His roommate Marguerite sees a business with a chimney on it, and sets up a stall.\n"
          "Moral: some things are worth more than you could charge. Keep one just for you.\n"
          "Music: \"Marina Embers\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #sidehustle #shorts",
          ["memes", "funny cartoon", "gingerbread house", "side hustle", "roommates", "hobby", "baking", "shorts"])
s2["cast"] = [NAR,
    {"id": "thaddeus", "name": "Thaddeus", "kind": "human", "color": "#e0ac69", "hair": {"style": "curly", "color": "#6d4c41"},
     "top": {"color": "#43a047", "pattern": "apron", "pattern_color": "#fff8e1"}, "bottom": "#4e342e",
     "accessories": ["beanie:#e53935"]},
    {"id": "marguerite", "name": "Marguerite", "kind": "human", "color": "#f1c27d", "hair": {"style": "ponytail", "color": "#fdd835"},
     "top": {"color": "#283593", "pattern": "suit", "pattern_color": "#ffca28"}, "bottom": "#1a237e",
     "accessories": ["glasses:#d81b60"]}]
s2["lines"] = [
    L("Thaddeus builds gingerbread houses just for fun. This one has a porch, a chimney, and gumdrops all along the front.",
      scene="ginger_kitchen", cast=["thaddeus", "marguerite"], shot="W", face={"thaddeus": GRIN, "marguerite": HAPPY}, after="ding"),
    L("His roommate Marguerite looked at it, and saw three hundred dollars with a chimney on it.",
      shot="marguerite", props={"marguerite": "cash"}, face={"marguerite": SHOCK}),
    L("Thaddeus believes a hobby should stay a hobby. The second somebody pays for it, it's a job.",
      shot="thaddeus", acts={"thaddeus": "cross"}, face={"thaddeus": FLAT}),
    L("Marguerite believes if you're good at something, you never do it for free.",
      shot="marguerite", acts={"marguerite": "hips"}, face={"marguerite": GRIN}),
    L("By Saturday she had a stall, a line of customers, and orders for forty houses.",
      scene="ginger_stall", shot="W", acts={"marguerite": "arms_up"}, face={"marguerite": GRIN, "thaddeus": SHOCK}, after="boing"),
    L("Thaddeus iced roofs for three days straight. He saw gumdrops every time he closed his eyes.",
      shot="thaddeus", acts={"thaddeus": "facepalm"}, face={"thaddeus": {"eye": "sleepy", "brows": "worried", "mouth": "flat"}}),
    L("When the very last house sold, they danced right there in the snow.",
      shot="W", face={"thaddeus": HAPPY, "marguerite": HAPPY}, dance=10),
    L("That night, Thaddeus built one tiny crooked house, just for himself.",
      scene="ginger_kitchen_night", shot="W", face={"thaddeus": HAPPY, "marguerite": {"eye": "sleepy", "mouth": "smile"}}),
    L("Marguerite sold it by breakfast. Five hundred dollars, for being the only one that leaned.",
      scene="ginger_kitchen_sold", shot="W", props={"marguerite": "cash"}, face={"marguerite": GRIN, "thaddeus": SHOCK}, after="rimshot"),
    L("So Thaddeus still builds just for fun. Now he builds them inside the toaster oven, where Marguerite never looks.",
      scene="ginger_kitchen_oven", shot="W", acts={"thaddeus": "point"}, face={"thaddeus": GRIN, "marguerite": HAPPY}, after="rimshot"),
]

for spec in (v, s1, s2):
    json.dump(spec, open(f"bem/specs/{spec['slug']}.json", "w"), indent=1, ensure_ascii=False)
    print(spec['slug'], len(spec['youtube_title']), spec['youtube_title'])
