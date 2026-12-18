"""Writes today's three Best Earthly Memes specs (18 Dec 2026)."""
import json
NAR = {"id": "nar", "name": "Narrator", "kind": "narrator", "voice": {"id": "am_michael", "pitch": 0, "tempo": 1.06}}
HAPPY = {"eye": "happy", "mouth": "smile"}; SHOCK = {"eye": "big", "brows": "raised", "mouth": "flat"}
WORRY = {"brows": "worried", "mouth": "frown"}; CROSS = {"brows": "angry", "mouth": "flat"}; SMUG = {"eye": "happy", "brows": "raised", "mouth": "smile"}
def L(text, **kw):
    d = {"spk": "nar", "text": text}; d.update(kw); return d
def base(slug, idn, fmt, title, scene, target, song, off, bpm, dilemma, yt, desc, tags, cast, lines):
    v = fmt == 'video'
    return {"engine": "cast", "brand": "bem", "desk": False, "min_seconds": 25, "music": "file", "music_bed": 0.2, "fps": 25,
            "id": idn, "slug": slug, "format": fmt, "title": title, "scene": scene, "target_seconds": target,
            "intro_seconds": 1.0 if v else 0.6, "outro_seconds": 2.8 if v else 2.4, "ident_seconds": 1.1 if v else 0.9,
            "outro_card_seconds": 2.0 if v else 1.8, "music_file": f"out/{song}.master.wav", "music_offset": off, "music_bpm": bpm,
            "dilemma": dilemma, "youtube_title": yt, "description": desc, "tags": tags, "cast": [NAR] + cast, "lines": lines}

# ---------------- video: 47 resolutions vs one ----------------
hank = {"id": "hank", "name": "Hank", "kind": "human", "color": "#c68642", "hair": {"style": "short", "color": "#2b1a10"},
        "top": {"color": "#43a047", "pattern": "hoodie"}, "bottom": "#263238", "accessories": ["mic_headset:#212121"], "shoes": "#ff5252"}
clem = {"id": "clem", "name": "Clem", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#ef6c00"},
        "top": {"color": "#8e24aa", "pattern": "stripes", "pattern_color": "#ce93d8"}, "bottom": "#5d4037", "accessories": ["beanie:#ffca28"], "eye": "happy"}
clem2 = dict(clem, id="clem2", name="Clem the guru", top={"color": "#fafafa", "pattern": "apron", "pattern_color": "#ffb74d"}, bottom="#fafafa",
             accessories=["beanie:#ffca28", "scarf:#ff8f00"], shoes="#8d6e63")
V = [
 L("Hank made forty-seven New Year's resolutions. His roommate Clem made one, and it was already done.", scene="new_year_flat", cast=["hank", "clem"], shot="W",
   acts={"hank": "arms_up", "clem": "shrug"}, face={"hank": SMUG, "clem": HAPPY}, after="boing"),
 L("Hank's list said: run every morning, learn three languages, start a business, and become a morning person. That one had to go first.",
   shot="hank", acts={"hank": "point"}, props={"hank": "papers"}, face={"hank": SMUG, "clem": SHOCK}),
 L("Clem's resolution was: stay exactly like this. So far, he was nailing it.", shot="clem", acts={"clem": "hips"},
   face={"clem": HAPPY, "hank": CROSS}),
 L("Hank said, that's not a goal, that's a nap. Clem said, then it's a goal I can reach.", shot="TWO", who=["hank", "clem"],
   acts={"hank": "facepalm", "clem": "shrug"}, face={"hank": WORRY, "clem": HAPPY}, after="rimshot"),
 L("Day one. Five in the morning. Hank went running in the snow.", scene="snowy_street", cast=["hank"], shot="W",
   acts={"hank": "arms_up"}, face={"hank": SMUG}),
 L("By the first corner, he had learned one word in three languages. The word was ow.", shot="hank", acts={"hank": "facepalm"},
   face={"hank": {"eye": "big", "brows": "worried", "mouth": "frown", "tears": True}}, after="boing"),
 L("Clem shuffled past in his slippers, heading back to bed. It was his third lap of the day.", cast=["hank", "clem"], shot="W",
   acts={"clem": "wave", "hank": "cross"}, face={"clem": HAPPY, "hank": CROSS}),
 L("Week two. Hank launched a podcast about getting things done. It had one listener.", scene="studio", cast=["hank"], shot="W",
   acts={"hank": "point"}, face={"hank": SMUG}),
 L("The listener was Clem. He used it to fall asleep.", cast=["hank", "clem"], shot="TWO", who=["hank", "clem"],
   acts={"hank": "shrug"}, face={"clem": {"eye": "sleepy", "mouth": "smile"}, "hank": SHOCK}, after="ding"),
 L("Week three. Hank started a candle business, a smoothie business, and a business that gives advice on starting businesses.",
   cast=["hank"], shot="hank", acts={"hank": "arms_up"}, face={"hank": SMUG}, jump=["hank"]),
 L("By March, Hank had one resolution left. Number forty-seven: find inner peace.", shot="hank", acts={"hank": "facepalm"},
   face={"hank": WORRY}),
 L("So he booked a weekend retreat. Four hundred dollars. Calm guaranteed, or double your stress back.", shot="hank", props={"hank": "cash"},
   face={"hank": {"eye": "big", "brows": "worried", "mouth": "smile"}}),
 L("The retreat was in the park. The guru sat perfectly still, smiling, doing absolutely nothing.", scene="park_day",
   cast=["clem2", "hank"], shot="W", acts={"clem2": "think"}, face={"clem2": {"eye": "sleepy", "mouth": "smile"}, "hank": WORRY}),
 L("It was Clem.", shot="TWO", who=["clem2", "hank"], jump=["hank"], face={"hank": SHOCK, "clem2": HAPPY}, after="rimshot"),
 L("Turns out people pay good money to watch a man who isn't trying. Clem had forty students and a waiting list.",
   shot="clem2", acts={"clem2": "shrug"}, face={"clem2": SMUG, "hank": SHOCK}),
 L("Lesson one was: stop. Hank lasted four seconds.", shot="hank", acts={"hank": "cross"}, face={"hank": WORRY}),
 L("So Clem moved on to lesson two. Dance like nobody's paying.", shot="W", acts={"clem2": "arms_up"},
   face={"clem2": HAPPY, "hank": HAPPY}, dance=15),
 L("And for the first time all year, Hank wasn't improving anything. He loved it.", shot="hank", face={"hank": HAPPY}, acts={"hank": "arms_up"}),
 L("Hank finally found inner peace. It cost four hundred dollars, and it lived on his couch.", scene="new_year_flat", cast=["hank", "clem"], shot="TWO", who=["hank", "clem"],
   acts={"hank": "facepalm"}, face={"hank": {"eye": "happy", "brows": "worried", "mouth": "smile"}, "clem": SMUG}, props={"clem": "cash"}),
 L("You can't hustle your way to calm. But somebody calm can hustle you.", shot="W", acts={"hank": "shrug"},
   face={"clem": HAPPY, "hank": HAPPY}),
]
vid = base("bem010", 9018, "video", "Forty-Seven Resolutions", "new_year_flat", 139, "mtr016", 12, 124,
  "ambition (47 resolutions, hustle at everything) vs contentment (one resolution: stay exactly like this)",
  "My roommate made 47 New Year's resolutions. I made one. By March he was paying me 🛋️",
  "Hank wants to improve everything this year. Clem wants to stay exactly the same. By March, one of them is running a retreat.\n"
  "Moral: you can't hustle your way to calm. But somebody calm can hustle you.\n"
  "Music: \"Sunlit Ferry\" by DJ Saltwater (Mirage Tropical Records)\n\n#memes #comedy #cartoon #roommates #newyear",
  ["memes", "funny cartoon", "new year resolutions", "roommates", "side hustle", "self improvement", "animation"],
  [hank, clem, clem2], V)

# ---------------- Short 1: three-day cookies vs a tin ----------------
lena = {"id": "lena", "name": "Lena", "kind": "human", "color": "#8d5524", "hair": {"style": "ponytail", "color": "#1a1a1a"},
        "top": {"color": "#ff7043", "pattern": "apron", "pattern_color": "#fff3e0"}, "bottom": "#3949ab", "accessories": ["bow:#e53935"]}
dario = {"id": "dario", "name": "Dario", "kind": "human", "color": "#e0ac69", "hair": {"style": "short", "color": "#4e342e"},
         "top": {"color": "#00897b", "pattern": "hoodie"}, "bottom": "#37474f", "accessories": ["scarf:#ffeb3b", "cap:#e53935"]}
nana = {"id": "nana", "name": "Nana Rue", "kind": "human", "color": "#f1c27d", "hair": {"style": "bun", "color": "#eeeeee"},
        "top": {"color": "#c2185b", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#4a148c", "accessories": ["glasses:#6d4c41"], "scale": 0.92}
tin = {"id": "tin", "name": "The Tin", "kind": "mascot", "shape": "tin", "color": "#1565c0", "eye": "big", "scale": 0.55}
tin2 = dict(tin, id="tin2", name="Nana's Tin", scale=0.6)
S1 = [
 L("Nana's cookie recipe takes three days, and nobody has ever been allowed to watch. This year, Lena tried it herself.", scene="cozy_cabin", cast=["lena", "nana"], shot="W",
   acts={"lena": "arms_up"}, face={"lena": SMUG, "nana": HAPPY}, after="ding"),
 L("Day one, chill the dough. Day two, chill it more. Day three, Nana checks your posture.", shot="TWO", who=["lena", "nana"],
   acts={"nana": "point", "lena": "cross"}, face={"lena": WORRY, "nana": CROSS}),
 L("Her cousin Dario went to the market and bought a tin of cookies.", scene="winter_market", cast=["dario", "tin"], shot="W",
   acts={"dario": "point"}, face={"dario": SMUG}),
 L("He was done three days early, so he spent them dancing.", shot="W", acts={"dario": "arms_up"}, face={"dario": HAPPY}, dance=10),
 L("Lena said Nana's recipe is about patience. Dario said it's about cookies.", scene="cozy_cabin", cast=["lena", "dario"], shot="TWO",
   who=["lena", "dario"], acts={"lena": "point", "dario": "shrug"}, face={"lena": CROSS, "dario": SMUG}, after="rimshot"),
 L("Nana tasted Lena's cookies. Slowly. Then she nodded, very proud.", cast=["lena", "nana"], shot="TWO", who=["lena", "nana"], props={"lena": "cookies"},
   face={"nana": HAPPY, "lena": SMUG}),
 L("Then she tasted Dario's, and went very, very quiet.", cast=["nana", "dario"], shot="TWO", who=["nana", "dario"], props={"dario": "cookies"},
   face={"nana": SHOCK, "dario": WORRY}),
 L("They tasted exactly like hers. Because for forty years, hers came out of the very same tin.", cast=["nana", "tin2"], shot="W",
   at={"nana": 300, "tin2": 780}, frame=[140, 940], acts={"nana": "shrug"}, face={"nana": {"eye": "happy", "brows": "worried", "mouth": "smile"}}, after="boing"),
 L("The three-day recipe? Two days to hide the tin. One day to look tired.", shot="nana", acts={"nana": "facepalm"},
   face={"nana": HAPPY}),
 L("Some traditions are just shortcuts with seniority.", cast=["lena", "nana"], shot="W", acts={"nana": "wave", "lena": "facepalm"},
   face={"nana": SMUG, "lena": SHOCK}),
]
s1 = base("bem010_s", 9019, "short", "Nana's Recipe", "cozy_cabin", 65, "mtr021", 40, 123,
  "patience and effort (follow the three-day family recipe) vs the shortcut (just buy the cookies)",
  "Nana's cookies take 3 days. My cousin bought a tin. Then Nana tasted both 🍪 #shorts",
  "Lena spends three days on Nana's famous cookie recipe. Her cousin spends three minutes at the market. Nana tastes both.\n"
  "Moral: some traditions are just shortcuts with seniority.\n"
  "Music: \"Amber Porchlight\" by Ellis Honeywell (Mirage Tropical Records)\n\n#memes #comedy #cartoon #grandma #shorts",
  ["memes", "funny cartoon", "grandma", "holiday baking", "cookies", "family", "animation", "shorts"],
  [lena, dario, nana, tin, tin2], S1)

# ---------------- Short 2: 10,000 lights vs one bulb ----------------
rex = {"id": "rex", "name": "Rex", "kind": "human", "color": "#ffdbac", "hair": {"style": "spiky", "color": "#fdd835"},
       "top": {"color": "#d32f2f", "pattern": "stripes", "pattern_color": "#ffffff"}, "bottom": "#1b5e20", "accessories": ["beanie:#2e7d32"]}
mae = {"id": "mae", "name": "Mae", "kind": "human", "color": "#c68642", "hair": {"style": "long", "color": "#1a1a1a"},
       "top": {"color": "#5e35b1", "pattern": "hoodie"}, "bottom": "#37474f", "accessories": ["scarf:#ffb300"], "eye": "happy"}
S2 = [
 L("Mae hung one light bulb over her front door. Her neighbor Rex took it personally.", scene="lights_day", cast=["mae", "rex"], shot="W",
   acts={"mae": "wave", "rex": "cross"}, face={"mae": HAPPY, "rex": CROSS}, after="boing"),
 L("Mae said Christmas lights are for the neighbors. Rex said they're for beating the neighbors.", shot="TWO", who=["mae", "rex"],
   acts={"rex": "point", "mae": "shrug"}, face={"rex": SMUG, "mae": SHOCK}),
 L("That night, Rex had a thousand lights. Mae said, lovely. Rex heard, I surrender. He added nine thousand more.", scene="lights_night",
   cast=["rex", "mae"], shot="W", acts={"rex": "arms_up"}, face={"rex": SMUG, "mae": SHOCK}),
 L("His house was so bright, planes started asking him for directions.", shot="rex", acts={"rex": "hips"}, face={"rex": SMUG}, after="ding"),
 L("Every night at six, the lights blinked to music, and Rex danced on the lawn like he'd won something.", shot="W",
   acts={"rex": "arms_up"}, face={"rex": HAPPY, "mae": HAPPY}, dance=10),
 L("On night eleven, Rex plugged in one more reindeer. The whole street went dark.", scene="lights_dark", cast=["rex"], shot="W",
   face={"rex": SHOCK}, jump=["rex"], after="boing"),
 L("Every house, except one. Mae's bulb ran on a battery. Rex's ran on spite.", cast=["rex", "mae"], shot="mae", face={"mae": HAPPY, "rex": WORRY}),
 L("So the whole street came and sat under one bulb. Rex brought cocoa, and a very small chair.", shot="TWO", who=["rex", "mae"], acts={"rex": "shrug"},
   face={"rex": {"eye": "happy", "brows": "worried", "mouth": "smile"}, "mae": HAPPY}),
 L("Rex had the brightest house on the street for eleven days. Mae's had it ever since.", shot="W", acts={"mae": "wave", "rex": "facepalm"},
   face={"mae": SMUG, "rex": HAPPY}),
]
s2 = base("bem010_s2", 9020, "short", "One Bulb", "lights_day", 66, "mtr014", 30, 121,
  "winning (out-shine the neighbors) vs community (lights are for the neighbors)",
  "My neighbor put up 10,000 lights to beat my one bulb. Then the street went dark 💡 #shorts",
  "Mae hangs one bulb over her door. Rex decides it's a contest and lights up the whole sky. Then night eleven happens.\n"
  "Moral: the brightest house isn't the one with the most lights.\n"
  "Music: \"Marina Embers\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #neighbors #shorts",
  ["memes", "funny cartoon", "christmas lights", "neighbors", "holidays", "animation", "shorts"],
  [rex, mae], S2)

for name, d in (("bem010", vid), ("bem010_s", s1), ("bem010_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
