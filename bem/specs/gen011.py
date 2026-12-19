"""Writes today's three Best Earthly Memes specs (19 Dec 2026)."""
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

# ---------------- video: brand new vs thrift ----------------
ingrid = {"id": "ingrid", "name": "Ingrid", "kind": "human", "color": "#f1c27d", "hair": {"style": "long", "color": "#fdd835"},
          "top": {"color": "#f5f5f5", "pattern": "suit", "pattern_color": "#90caf9"}, "bottom": "#90caf9", "accessories": ["sunglasses:#212121"], "shoes": "#e0e0e0"}
fern = {"id": "fern", "name": "Fern", "kind": "human", "color": "#8d5524", "hair": {"style": "afro", "color": "#3e2723"},
        "top": {"color": "#6d4c41", "pattern": "stripes", "pattern_color": "#ffb74d"}, "bottom": "#558b2f", "accessories": ["beanie:#ff7043", "glasses:#33691e"]}
mom = {"id": "mom", "name": "Mama Jo", "kind": "human", "color": "#c68642", "hair": {"style": "bun", "color": "#9e9e9e"},
       "top": {"color": "#ffb300", "pattern": "stripes", "pattern_color": "#fff8e1"}, "bottom": "#4e342e", "accessories": ["scarf:#1e88e5"], "scale": 0.94}
mom2 = dict(mom, id="mom2", name="Mama Jo in the jacket", top={"color": "#c62828", "pattern": "hoodie"})
V = [
 L("Two sisters. Forty dollars each. One Christmas gift for Mom. Ingrid only buys brand new. Fern only buys used.",
   scene="xmas_lounge", cast=["ingrid", "fern"], shot="W", acts={"ingrid": "hips", "fern": "shrug"}, face={"ingrid": SMUG, "fern": HAPPY}, after="ding"),
 L("Fern's last new purchase was a toothbrush, and she still feels weird about it. Ingrid said, used stuff comes with somebody else's problems. Fern said, new stuff comes with a receipt, and that's the only story it has.",
   shot="TWO", who=["ingrid", "fern"], acts={"ingrid": "point", "fern": "cross"}, face={"ingrid": SMUG, "fern": CROSS}),
 L("Mom said, whatever you get me, I'll love it. Both sisters heard: this is a competition.", cast=["ingrid", "mom", "fern"], shot="W",
   acts={"mom": "wave"}, face={"mom": HAPPY, "ingrid": CROSS, "fern": CROSS}, after="rimshot"),
 L("Ingrid went to the fanciest shop in town. Everything was white, and the staff whispered.", scene="boutique", cast=["ingrid"], shot="W",
   acts={"ingrid": "arms_up"}, face={"ingrid": SMUG}),
 L("Forty dollars bought her one very small candle. It smelled like a hotel that doesn't like you.", shot="ingrid", props={"ingrid": "candle"},
   face={"ingrid": WORRY}, after="boing"),
 L("She paid ten more for the box, and five more for the bag the box goes in. The bag was bigger than the candle.", shot="ingrid", props={"ingrid": "cash"},
   face={"ingrid": {"eye": "big", "brows": "worried", "mouth": "smile"}}),
 L("Fern went to the thrift shop, where eight dollars buys a lamp, a trumpet, and a framed photo of a stranger's dog.", scene="thrift_shop", cast=["fern"], shot="W",
   acts={"fern": "arms_up"}, face={"fern": HAPPY}),
 L("But she found one thing she couldn't believe. A red jacket from the nineties, exactly like the one in Mom's old photos.", shot="fern", props={"fern": "jacket"},
   face={"fern": SHOCK}, jump=["fern"], after="ding"),
 L("Ingrid came by to laugh at her. Then the old record player in the corner started to spin.", cast=["fern", "ingrid"], shot="TWO", who=["fern", "ingrid"],
   acts={"ingrid": "cross"}, face={"ingrid": SMUG, "fern": HAPPY}),
 L("Ingrid stayed for three songs. She wiped her shoes after every one.", shot="W", acts={"ingrid": "arms_up", "fern": "arms_up"},
   face={"ingrid": HAPPY, "fern": HAPPY}, dance=15),
 L("Christmas morning. Mom opened the tiny candle first, and said, oh. How... small.", scene="xmas_lounge", cast=["ingrid", "mom"], shot="TWO", who=["ingrid", "mom"],
   props={"mom": "candle"}, face={"mom": {"eye": "sleepy", "brows": "worried", "mouth": "flat"}, "ingrid": WORRY}),
 L("Then she tried on the jacket, and didn't say a word for a full minute. In this family, that's a record.", cast=["mom2", "fern"], shot="TWO", who=["mom2", "fern"],
   face={"mom2": SHOCK, "fern": WORRY}),
 L("It wasn't like her old jacket. It was her old jacket. She'd given it away thirty years ago.", shot="mom2", jump=["mom2"],
   face={"mom2": {"eye": "big", "brows": "raised", "mouth": "smile", "tears": True}}, after="boing"),
 L("And in the inside pocket was half a concert ticket. The night she met Dad. He's kept the other half in his wallet for thirty years.", shot="mom2", props={"mom2": "ticket"},
   face={"mom2": HAPPY}),
 L("Mom wore that jacket all day, and all night. Ingrid's candle had already gone out.", cast=["ingrid", "mom2", "fern"], shot="W",
   props={"ingrid": "candle_out"}, acts={"fern": "hips"}, face={"ingrid": WORRY, "fern": SMUG, "mom2": HAPPY}, after="rimshot"),
 L("Brand new comes with a warranty. Second-hand comes with a story.", shot="W", acts={"mom2": "wave", "fern": "wave"},
   face={"ingrid": HAPPY, "fern": HAPPY, "mom2": HAPPY}),
]
vid = base("bem011", 9021, "video", "Forty Dollars for Mom", "xmas_lounge", 132, "mtr015", 30, 121,
  "brand new (status, no history, a guarantee) vs second-hand (value, things with a story)",
  "My sister only buys new. I spent $8 at a thrift shop. Then Mom tried it on 🧥",
  "Two sisters, forty dollars each, one gift for Mom. Ingrid buys the fanciest thing in the fanciest shop. Fern goes thrifting. Mom opens both.\n"
  "Moral: brand new comes with a warranty. Second-hand comes with a story.\n"
  "Music: \"Ember Savanna\" by Sahel Bloom (Mirage Tropical Records)\n\n#memes #comedy #cartoon #sisters #christmas",
  ["memes", "funny cartoon", "thrift shop", "christmas gifts", "sisters", "mom", "animation"],
  [ingrid, fern, mom, mom2], V)

# ---------------- Short 1: a gift to himself, from Santa ----------------
omar = {"id": "omar", "name": "Omar", "kind": "human", "color": "#e0ac69", "hair": {"style": "mohawk", "color": "#212121"},
        "top": {"color": "#fdd835", "pattern": "hoodie"}, "bottom": "#1565c0", "accessories": ["beard:#212121"], "shoes": "#e53935"}
bea = {"id": "bea", "name": "Bea", "kind": "human", "color": "#ffdbac", "hair": {"style": "ponytail", "color": "#6d4c41"},
       "top": {"color": "#26a69a", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#880e4f", "accessories": ["bow:#ec407a"]}
bea2 = dict(bea, id="bea2", name="Bea with headphones", accessories=["bow:#ec407a", "headphones:#212121"])
box = {"id": "box", "name": "The Gift", "kind": "mascot", "shape": "gift", "color": "#7e57c2", "ribbon": "#ffd54f", "eye": "big", "scale": 0.72}
S1 = [
 L("Omar bought himself three-hundred-dollar headphones, wrapped them, and signed the tag: to Omar, from Santa.", scene="wrap_den", cast=["omar", "box"], shot="W",
   acts={"omar": "arms_up"}, face={"omar": SMUG}, after="ding"),
 L("His sister Bea said gifts are for other people. Omar said, nobody knows what I want better than me.", cast=["omar", "bea"], shot="TWO", who=["omar", "bea"],
   acts={"bea": "cross", "omar": "hips"}, face={"bea": CROSS, "omar": SMUG}),
 L("He even rehearsed his surprised face for a week.", shot="omar", face={"omar": SHOCK}, jump=["omar"], after="boing"),
 L("Christmas morning. Omar tore open the box with his very best surprised face.", scene="fireplace_room", cast=["omar", "box"], shot="W",
   acts={"omar": "arms_up"}, face={"omar": SHOCK}),
 L("Inside: socks. Sensible grey socks. Suddenly, his surprised face was excellent.", shot="omar", props={"omar": "socks"},
   face={"omar": {"eye": "big", "brows": "worried", "mouth": "frown"}}, after="rimshot"),
 L("Because Bea believes gifts are for other people. So she found another person who'd love those headphones.", cast=["omar", "bea2"], shot="TWO", who=["omar", "bea2"],
   acts={"omar": "shrug"}, face={"omar": WORRY, "bea2": SMUG}),
 L("She didn't have to look far.", shot="bea2", acts={"bea2": "hips"}, face={"bea2": HAPPY}),
 L("Bea danced to music only she could hear. Omar danced too, mostly to break in the socks.", shot="W", acts={"bea2": "arms_up", "omar": "arms_up"},
   face={"bea2": HAPPY, "omar": HAPPY}, dance=10),
 L("Treat yourself. Just don't leave it under a tree with your sister.", shot="W", acts={"bea2": "wave", "omar": "facepalm"},
   face={"bea2": SMUG, "omar": HAPPY}),
]
s1 = base("bem011_s", 9022, "short", "From Santa", "wrap_den", 62, "mtr022", 40, 123,
  "treat yourself (self-gifting: nobody knows what you want better than you) vs gifts are for other people",
  "I bought myself $300 headphones 'from Santa'. My sister had other plans 🎧 #shorts",
  "Omar buys himself the gift he really wants and signs it from Santa. His sister Bea thinks gifts are for other people. She means it.\n"
  "Moral: treat yourself. Just don't leave it under a tree with your sister.\n"
  "Music: \"Silver Tideline\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #siblings #shorts",
  ["memes", "funny cartoon", "christmas", "siblings", "treat yourself", "gifts", "animation", "shorts"],
  [omar, bea, bea2, box], S1)

# ---------------- Short 2: planned to the minute vs vibes ----------------
wes = {"id": "wes", "name": "Wes", "kind": "human", "color": "#ffdbac", "hair": {"style": "short", "color": "#5d4037"},
       "top": {"color": "#1e88e5", "pattern": "stripes", "pattern_color": "#ffffff"}, "bottom": "#37474f", "accessories": ["glasses:#212121", "scarf:#e53935"]}
juno = {"id": "juno", "name": "Juno", "kind": "human", "color": "#8d5524", "hair": {"style": "curly", "color": "#1a1a1a"},
        "top": {"color": "#ff4081", "pattern": "hoodie"}, "bottom": "#4a148c", "accessories": ["beanie:#00e5ff"], "eye": "happy"}
S2 = [
 L("Wes planned their ski weekend down to the minute. Juno's plan was: vibes.", scene="ski_lodge", cast=["wes", "juno"], shot="W",
   acts={"juno": "arms_up"}, props={"wes": "papers"}, face={"wes": SMUG, "juno": HAPPY}, after="ding"),
 L("Seven fifteen, breakfast. Seven nineteen, chew. Seven twenty-two, have fun, for exactly eight minutes.", shot="wes", props={"wes": "papers"},
   face={"wes": SMUG}),
 L("Juno said, you can't schedule fun. Wes said, you can if you're organized enough.", shot="TWO", who=["wes", "juno"],
   acts={"juno": "facepalm"}, face={"juno": CROSS, "wes": SMUG}, after="rimshot"),
 L("Then a blizzard closed every slope on the mountain. Every single plan, cancelled.", scene="ski_slope", cast=["wes", "juno"], shot="W",
   face={"wes": SHOCK, "juno": SHOCK}, jump=["wes"], after="boing"),
 L("Juno was thrilled. No plan, no schedule, no idea what happens next. Her favorite kind of day.", shot="juno", acts={"juno": "arms_up"}, face={"juno": HAPPY}),
 L("Wes calmly turned to page twelve. It said: blizzard. Snow dance, two p.m.", shot="wes", props={"wes": "papers"}, face={"wes": SMUG, "juno": SHOCK}),
 L("So they danced in the snow, right on schedule.", shot="W", acts={"wes": "arms_up", "juno": "arms_up"}, face={"wes": HAPPY, "juno": HAPPY}, dance=10),
 L("Juno had the most spontaneous afternoon of her life. Wes had pencilled it in back in October.", shot="TWO", who=["wes", "juno"],
   acts={"juno": "shrug"}, face={"juno": HAPPY, "wes": SMUG}),
 L("Being spontaneous is wonderful. It's even better when somebody planned it.", shot="W", acts={"juno": "wave", "wes": "wave"},
   face={"juno": HAPPY, "wes": HAPPY}),
]
s2 = base("bem011_s2", 9023, "short", "Page Twelve", "ski_lodge", 66, "mtr023", 30, 120,
  "planning and control (every minute scheduled) vs spontaneity (just vibes)",
  "My boyfriend planned our ski trip to the minute. Then a blizzard hit. Page 12 ❄️ #shorts",
  "Wes plans every minute of the ski weekend. Juno just wants to see what happens. Then the mountain closes.\n"
  "Moral: being spontaneous is wonderful. It's even better when somebody planned it.\n"
  "Music: \"Static Lagoon\" by Neon Tamarind (Mirage Tropical Records)\n\n#memes #comedy #cartoon #couples #shorts",
  ["memes", "funny cartoon", "ski trip", "couples", "vacation", "relationships", "animation", "shorts"],
  [wes, juno], S2)

for name, d in (("bem011", vid), ("bem011_s", s1), ("bem011_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
