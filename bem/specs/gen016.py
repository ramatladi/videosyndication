"""Writes today's three Best Earthly Memes specs (25 Dec 2026)."""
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

# ---------------- Video: the balloon ride and the giant TV (experiences vs things) ----------------
opal = {"id": "opal", "name": "Opal", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#4e342e"},
        "top": {"color": "#80cbc4", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#37474f", "accessories": ["scarf:#ff7043"]}
gideon = {"id": "gideon", "name": "Gideon", "kind": "human", "color": "#c68642", "hair": {"style": "spiky", "color": "#1a1a1a"},
          "top": {"color": "#fbc02d", "pattern": "hoodie"}, "bottom": "#5d4037", "accessories": ["beard:#1a1a1a"]}
ruby = {"id": "ruby", "name": "Captain Ruby", "kind": "human", "color": "#f1c27d", "hair": {"style": "short", "color": "#c62828"},
        "top": {"color": "#6d4c41", "pattern": "suit", "pattern_color": "#d7ccc8"}, "bottom": "#3e2723", "accessories": ["cap:#3949ab", "glasses:#3949ab"]}
V = [
 L("Opal spent her whole bonus on one hot-air balloon ride. Gideon spent his on a TV so big it needed its own zip code.",
   scene="couple_flat", cast=["opal", "gideon"], shot="W", acts={"opal": "arms_up", "gideon": "hips"}, face={"opal": HAPPY, "gideon": SMUG}, after="ding"),
 L("Opal believes in experiences. Things break, she says. Memories last forever.",
   shot="opal", acts={"opal": "think"}, face={"opal": HAPPY}),
 L("Gideon believes in things. Memories fade, he says. A TV comes with a two-year warranty.",
   shot="gideon", acts={"gideon": "point"}, face={"gideon": SMUG}, after="rimshot"),
 L("Their old TV had two channels and an antenna made from a coat hanger. Gideon swore never again.",
   shot="TWO", who=["opal", "gideon"], acts={"gideon": "facepalm"}, face={"opal": HAPPY, "gideon": WORRY}),
 L("At the store, Gideon walked along a wall of TVs like a man choosing a puppy.",
   scene="tv_store", shot="W", acts={"gideon": "wave"}, face={"gideon": HAPPY, "opal": WORRY}),
 L("He picked the biggest one in the building. It was so big, it had its own weather.",
   shot="gideon", acts={"gideon": "arms_up"}, face={"gideon": SMUG}, after="rimshot"),
 L("Opal asked how it would fit through the front door. Gideon had not thought about the front door.",
   shot="TWO", who=["opal", "gideon"], acts={"opal": "shrug"}, face={"opal": SHOCK, "gideon": SMUG}),
 L("Saturday at sunrise, Opal climbed into a balloon with Captain Ruby, who has flown for twenty years and only got lost twice.",
   scene="balloon_field", cast=["opal", "ruby"], shot="W", acts={"ruby": "wave"}, face={"opal": HAPPY, "ruby": SMUG}, after="ding"),
 L("Make that three times.",
   shot="ruby", acts={"ruby": "shrug"}, face={"ruby": WORRY}, after="boing"),
 L("The balloon went up. Then sideways. Then very much sideways, right across the whole town.",
   scene="balloon_sky", shot="W", face={"opal": SHOCK, "ruby": SHOCK}, jump=["opal"]),
 L("Opal saw the river, the hills, and a news helicopter, circling them like a very curious bird.",
   shot="opal", acts={"opal": "point"}, face={"opal": SHOCK}),
 L("So Opal did what anyone would do, a thousand feet up, on live TV. She danced. Captain Ruby joined in, mostly to keep the basket level.",
   shot="W", face={"opal": HAPPY, "ruby": HAPPY}, dance=14),
 L("Meanwhile, Gideon, who had taken the front door off its hinges, switched on his giant TV for the very first time.",
   scene="couple_flat_bigtv", cast=["gideon"], at={"gideon": 1270}, shot="W", acts={"gideon": "arms_up"}, face={"gideon": HAPPY}),
 L("And there was his wife. Wall to wall. Dancing a thousand feet over the town, in perfect detail.",
   shot="W", at={"gideon": 1270}, face={"gideon": SHOCK}, jump=["gideon"], after="boing"),
 L("He watched her whole adventure from the couch. In better quality than she had.",
   shot="W", at={"gideon": 1270}, acts={"gideon": "cross"}, face={"gideon": SMUG}, after="rimshot"),
 L("That night Opal came home with windswept hair and the best story of her life.",
   cast=["opal", "gideon"], shot="W", acts={"opal": "arms_up"}, face={"opal": HAPPY, "gideon": SMUG}),
 L("Gideon already knew. He'd watched it live, then again in slow motion.",
   shot="TWO", who=["opal", "gideon"], acts={"gideon": "point"}, face={"opal": SHOCK, "gideon": SMUG}, after="rimshot"),
 L("Experiences or things? Buy the experience. Then marry somebody with a very big TV.",
   shot="W", acts={"opal": "wave", "gideon": "wave"}, face={"opal": HAPPY, "gideon": HAPPY}, after="ding"),
]
vid = base("bem016", 9037, "video", "The Balloon and the TV", "couple_flat", 132, "mtr015", 30, 121,
  "experiences (spend it on a memory) vs things (a TV comes with a warranty)",
  "She spent her bonus on a balloon ride. I bought a giant TV. Then the news came on 🎈",
  "Opal spends her whole bonus on a hot-air balloon ride. Gideon spends his on a TV so big it needed its own zip code. Then the wind changes.\n"
  "Moral: buy the experience. Then marry somebody with a very big TV.\n"
  "Music: \"Ember Savanna\" by Sahel Bloom (Mirage Tropical Records)\n\n#memes #comedy #cartoon #money #marriage",
  ["memes", "funny cartoon", "experiences vs things", "hot air balloon", "big tv", "married life", "bonus", "animation"],
  [opal, gideon, ruby], V)

# ---------------- Short 1: the ice-skating date (impress them vs be honest) ----------------
quinn = {"id": "quinn", "name": "Quinn", "kind": "human", "color": "#8d5524", "hair": {"style": "short", "color": "#1a1a1a"},
         "top": {"color": "#e53935", "pattern": "hoodie"}, "bottom": "#263238", "accessories": ["scarf:#fdd835"]}
priya = {"id": "priya", "name": "Priya", "kind": "human", "color": "#c68642", "hair": {"style": "long", "color": "#1a1a1a"},
         "top": {"color": "#7e57c2", "pattern": "stripes", "pattern_color": "#d1c4e9"}, "bottom": "#37474f", "accessories": ["beanie:#26c6da"]}
S1 = [
 L("Quinn told his date he was a great ice skater. Quinn had never been on ice in his life.",
   scene="rink_gate", cast=["quinn", "priya"], shot="W", props={"quinn": "skates"}, face={"quinn": SMUG, "priya": HAPPY}, after="ding"),
 L("Priya told him the truth. She can't skate at all, so she rented the little penguin.",
   shot="TWO", who=["quinn", "priya"], props={"priya": "penguin"}, face={"priya": HAPPY, "quinn": SHOCK}),
 L("Quinn believes a first date is a job interview. Say yes to everything, and figure it out later.",
   shot="quinn", acts={"quinn": "hips"}, face={"quinn": SMUG}, after="rimshot"),
 L("On the ice, Quinn held on to the wall for twenty minutes. He called it stretching.",
   scene="rink_park", shot="W", at={"quinn": 130}, props={"priya": "penguin"}, acts={"quinn": "cross"}, face={"quinn": WORRY, "priya": HAPPY}),
 L("A four-year-old went past him. Backwards. Eating a sandwich.",
   shot="quinn", props={"priya": "penguin"}, face={"quinn": SHOCK}, jump=["quinn"], after="boing"),
 L("Meanwhile, Priya and the penguin were having the time of their lives.",
   shot="W", props={"priya": "penguin"}, face={"priya": HAPPY, "quinn": WORRY}),
 L("Then Quinn let go of the wall. His feet went one way, his arms went the other, and somehow it turned into a dance.",
   shot="W", props={"priya": "penguin"}, face={"quinn": HAPPY, "priya": HAPPY}, dance=10),
 L("He finished with a perfect spin. The whole pond cheered. Priya asked him to teach her.",
   shot="TWO", who=["quinn", "priya"], props={"priya": "penguin"}, acts={"quinn": "arms_up"}, face={"quinn": SMUG, "priya": SHOCK}, after="ding"),
 L("Quinn agreed at once. Then he spent the next hour very, very carefully tying his laces.",
   shot="quinn", props={"priya": "penguin"}, acts={"quinn": "think"}, face={"quinn": WORRY}, after="rimshot"),
 L("He's now on week eleven of secret skating lessons, trying to do it again. Priya still has the penguin. She has never been happier.",
   scene="rink_gate", shot="W", props={"priya": "penguin", "quinn": "skates"}, face={"priya": HAPPY, "quinn": WORRY}, after="ding"),
]
s1 = base("bem016_s", 9036, "short", "The Penguin", "rink_gate", 75, "mtr022", 40, 123,
  "impress them (fake it on a first date) vs honesty (admit you can't skate and have fun anyway)",
  "I told my date I'm a great ice skater. I had never been on ice in my life ⛸️ #shorts",
  "Quinn tells his date he's a great ice skater. He has never been on ice. Priya tells the truth and rents the little penguin.\n"
  "Moral: fake it to impress someone, and you'll spend months making it true.\n"
  "Music: \"Silver Tideline\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #firstdate #shorts",
  ["memes", "funny cartoon", "first date", "ice skating", "dating", "winter", "animation", "shorts"],
  [quinn, priya], S1)

# ---------------- Short 2: Mom's leftovers (abundance vs minimalism) ----------------
gail = {"id": "gail", "name": "Gail", "kind": "human", "color": "#ffdbac", "hair": {"style": "ponytail", "color": "#6d4c41"},
        "top": {"color": "#ff7043", "pattern": "stripes", "pattern_color": "#ffe0b2"}, "bottom": "#4e342e", "accessories": ["scarf:#00897b"]}
ruth = {"id": "ruth", "name": "Ruth", "kind": "human", "color": "#f1c27d", "hair": {"style": "bun", "color": "#3e2723"},
        "top": {"color": "#eceff1", "pattern": "suit", "pattern_color": "#90a4ae"}, "bottom": "#263238", "accessories": ["glasses:#212121"]}
abe = {"id": "abe", "name": "Abe", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#ff8f00"},
       "top": {"color": "#43a047", "pattern": "stripes", "pattern_color": "#c8e6c9"}, "bottom": "#37474f", "accessories": ["beanie:#5c6bc0"]}
S2 = [
 L("Every Christmas, Gail sends everybody home with leftovers. Fourteen containers per person. Minimum.",
   scene="leftover_table", cast=["gail", "ruth"], shot="W", props={"gail": "containers"}, face={"gail": HAPPY, "ruth": SHOCK}, after="ding"),
 L("Her daughter-in-law Ruth is a minimalist. She owns one chair, one plant and four spoons. She said, no thank you.",
   shot="ruth", acts={"ruth": "cross"}, face={"ruth": CROSS}),
 L("Gail took no thank you as a dare.",
   shot="gail", acts={"gail": "think"}, face={"gail": SMUG}, after="rimshot"),
 L("While Ruth said her goodbyes, Gail went to work on Ruth's coat, quick as a magician.",
   shot="W", props={"gail": "jacket"}, acts={"ruth": "wave"}, face={"gail": SMUG, "ruth": HAPPY}),
 L("At home, Gail's son Abe watched Ruth hang up her coat. Mashed potatoes fell out of the pocket.",
   scene="minimal_flat", cast=["abe", "ruth"], shot="W", props={"ruth": "jacket"}, face={"ruth": SHOCK, "abe": SHOCK}, jump=["ruth"], after="boing"),
 L("Then stuffing from the hood. Gravy from the sleeve. A whole pie from the scarf.",
   shot="TWO", who=["abe", "ruth"], props={"ruth": "pie", "abe": "gravy"}, face={"abe": SHOCK, "ruth": CROSS}),
 L("By midnight, the minimalist flat had more leftovers than furniture.",
   scene="minimal_flat_full", shot="W", acts={"ruth": "arms_up"}, face={"ruth": SHOCK, "abe": HAPPY}, after="rimshot"),
 L("Ruth said she would give it all away. Then she tasted the stuffing, and did a small, private, very grateful dance.",
   shot="W", face={"ruth": HAPPY, "abe": HAPPY}, dance=10),
 L("Next day, Ruth took all fourteen containers back to Gail. Empty. Washed. With a thank-you.",
   scene="leftover_table", cast=["gail", "ruth"], shot="W", props={"ruth": "containers"}, face={"ruth": HAPPY, "gail": HAPPY}),
 L("Gail sent her home with fifteen. Saying no to Mom isn't minimalism. It's a challenge.",
   shot="TWO", who=["gail", "ruth"], props={"gail": "containers"}, face={"gail": SMUG, "ruth": SHOCK}, after="ding"),
]
s2 = base("bem016_s2", 9038, "short", "Fourteen Containers", "leftover_table", 75, "mtr023", 30, 120,
  "abundance (send everyone home with plenty) vs minimalism (own less, say no thank you)",
  "Mom sends everyone home with 14 containers. My wife said no thank you 🍱 #shorts",
  "Every Christmas, Gail sends everybody home with fourteen containers of leftovers. Her daughter-in-law Ruth is a minimalist who owns four spoons, and says no thank you.\n"
  "Moral: saying no to Mom isn't minimalism. It's a challenge.\n"
  "Music: \"Static Lagoon\" by Neon Tamarind (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
  ["memes", "funny cartoon", "leftovers", "mom", "minimalism", "christmas dinner", "in-laws", "animation", "shorts"],
  [gail, ruth, abe], S2)
for name, d in (("bem016", vid), ("bem016_s", s1), ("bem016_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
