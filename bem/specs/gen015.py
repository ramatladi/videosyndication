"""Writes today's three Best Earthly Memes specs (24 Dec 2026)."""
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

# ---------------- Short 1: Grandma's card game (be kind and let Grandma win vs play your best) ----------------
arlo = {"id": "arlo", "name": "Arlo", "kind": "human", "color": "#ffdbac", "hair": {"style": "short", "color": "#8d6e63"},
        "top": {"color": "#42a5f5", "pattern": "stripes", "pattern_color": "#e3f2fd"}, "bottom": "#37474f", "accessories": ["glasses:#6d4c41"]}
hazel = {"id": "hazel", "name": "Hazel", "kind": "human", "color": "#8d5524", "hair": {"style": "afro", "color": "#1a1a1a"},
         "top": {"color": "#43a047", "pattern": "hoodie"}, "bottom": "#4e342e", "accessories": ["bow:#e53935"]}
bunny = {"id": "bunny", "name": "Grandma Bunny", "kind": "human", "color": "#f1c27d", "hair": {"style": "bun", "color": "#eeeeee"},
         "top": {"color": "#ab47bc", "pattern": "dots", "pattern_color": "#fff176"}, "bottom": "#4a148c", "accessories": ["glasses:#e53935", "scarf:#26a69a"]}
S1 = [
 L("Christmas Eve. Arlo met his girlfriend's grandma for the first time, and she asked if he played cards.",
   scene="card_den", cast=["arlo", "bunny"], shot="W", acts={"bunny": "wave"}, face={"bunny": HAPPY, "arlo": HAPPY}, after="ding"),
 L("Hazel pulled him aside. In this family, nobody lets Grandma win. Grandma would be insulted.",
   cast=["hazel", "arlo"], shot="TWO", who=["hazel", "arlo"], acts={"hazel": "point"}, face={"hazel": CROSS, "arlo": SHOCK}),
 L("But Arlo is a nice guy. He believes you always let Grandma win. It's Christmas.",
   shot="arlo", acts={"arlo": "shrug"}, face={"arlo": HAPPY}),
 L("So he played badly on purpose. Very badly. He folded a winning hand, and smiled.",
   cast=["arlo", "bunny"], shot="W", face={"arlo": SMUG, "bunny": SMUG}, after="rimshot"),
 L("Grandma said, since we're all being so friendly, why don't the losers do the dishes?",
   shot="bunny", acts={"bunny": "hips"}, face={"bunny": SMUG}),
 L("Arlo said, of course, Grandma. Somewhere behind him, Hazel said, no, no, no, no.",
   cast=["hazel", "arlo"], shot="TWO", who=["hazel", "arlo"], acts={"hazel": "facepalm"}, face={"hazel": SHOCK, "arlo": HAPPY}),
 L("Grandma won the next eleven hands in a row, without any help, and did a little dance after every single one.",
   cast=["arlo", "bunny"], shot="W", face={"bunny": HAPPY, "arlo": WORRY}, dance=10),
 L("That shelf of shiny trophies? Not for bowling.",
   shot="W", face={"bunny": SMUG, "arlo": SHOCK}, jump=["arlo"], after="boing"),
 L("Dishes for twenty-three relatives. Hazel washed. Arlo dried. Hazel did not say I told you so. Out loud.",
   scene="dish_sink", cast=["hazel", "arlo"], shot="TWO", who=["hazel", "arlo"], props={"hazel": "sponge"}, face={"hazel": CROSS, "arlo": WORRY}),
 L("Arlo was right, though. You should always let Grandma win. She's going to anyway.",
   cast=["arlo", "bunny"], shot="W", acts={"bunny": "arms_up"}, face={"bunny": SMUG, "arlo": HAPPY}, after="ding"),
]
s1 = base("bem015_s", 9033, "short", "Grandma's Card Game", "card_den", 75, "mtr021", 40, 123,
  "kindness (always let Grandma win) vs respect through competition (play your best, she'd be insulted otherwise)",
  "I let my girlfriend's grandma win at cards to be nice. Then she bet the dishes 🃏 #shorts",
  "Arlo meets his girlfriend's grandma on Christmas Eve and decides to be nice and let her win at cards. His girlfriend Hazel tries to warn him. Then Grandma suggests the losers do the dishes.\n"
  "Moral: always be kind to Grandma, just don't expect her to return the favour at the card table.\n"
  "Music: \"Amber Porchlight\" by Ellis Honeywell (Mirage Tropical Records)\n\n#memes #comedy #cartoon #grandma #shorts",
  ["memes", "funny cartoon", "grandma", "card game", "meeting the family", "christmas eve", "animation", "shorts"],
  [arlo, hazel, bunny], S1)

# ---------------- video: triple pay vs family time ----------------
grace = {"id": "grace", "name": "Grace", "kind": "human", "color": "#c68642", "hair": {"style": "ponytail", "color": "#3e2723"},
         "top": {"color": "#1e88e5", "pattern": "suit", "pattern_color": "#bbdefb"}, "bottom": "#263238", "accessories": ["scarf:#fdd835"]}
felix = {"id": "felix", "name": "Felix", "kind": "human", "color": "#f1c27d", "hair": {"style": "spiky", "color": "#d84315"},
         "top": {"color": "#e53935", "pattern": "hoodie"}, "bottom": "#3e2723", "accessories": ["beanie:#43a047"]}
connie = {"id": "connie", "name": "Mama Connie", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#bf360c"},
          "top": {"color": "#ff7043", "pattern": "stripes", "pattern_color": "#fff3e0"}, "bottom": "#5d4037", "accessories": ["glasses:#7b1fa2", "party_hat:#fdd835"]}
V = [
 L("Christmas Eve at the airport. The boss offered triple pay to anyone who'd work the night shift.",
   scene="airport_hall", cast=["grace", "felix"], shot="W", face={"grace": SHOCK, "felix": SHOCK}, after="ding"),
 L("Grace said yes before he finished the sentence. She's saving for a house. Triple pay is a whole doorknob.",
   shot="grace", acts={"grace": "arms_up"}, face={"grace": HAPPY}, after="rimshot"),
 L("Felix said no. Christmas is for family. You can't put a price on Mom's gravy.",
   shot="felix", acts={"felix": "cross"}, face={"felix": SMUG}),
 L("Grace said she could. Triple. Plus overtime.",
   shot="TWO", who=["grace", "felix"], acts={"grace": "point"}, face={"grace": SMUG, "felix": CROSS}),
 L("So Felix drove four hours home through the storm, singing carols to stay awake. Badly.",
   scene="rain_road", cast=["felix"], shot="W", acts={"felix": "wave"}, face={"felix": HAPPY}),
 L("He walked in at midnight, soaked, holding a pie. The house was dark. Nobody was home.",
   scene="farm_night", shot="felix", props={"felix": "casserole"}, face={"felix": SHOCK}, after="boing"),
 L("Then his phone buzzed. His whole family had flown to the city to surprise him.",
   shot="felix", props={"felix": "phone"}, face={"felix": SHOCK}, jump=["felix"]),
 L("And the storm had grounded every plane. They were stuck at the airport. Grace's airport.",
   shot="felix", acts={"felix": "facepalm"}, face={"felix": WORRY}, after="rimshot"),
 L("At gate twelve, Grace found forty-one stranded travelers, one sad little tree, and Felix's mom.",
   scene="airport_gate", cast=["grace", "connie"], shot="W", face={"grace": SHOCK, "connie": WORRY}),
 L("Mama Connie had brought the gravy. In her carry-on. Nobody at security was brave enough to argue.",
   shot="connie", acts={"connie": "hips"}, face={"connie": SMUG}, after="rimshot"),
 L("So Grace did her job. Blankets, music, and forty-one paper plates.",
   shot="TWO", who=["grace", "connie"], acts={"grace": "arms_up"}, face={"grace": HAPPY, "connie": HAPPY}),
 L("Gate twelve became the best Christmas party the airport had ever seen. Mama Connie led the conga line.",
   shot="W", face={"grace": HAPPY, "connie": HAPPY}, dance=15),
 L("Felix watched it all on a video call, alone in his parents' kitchen, with a cold pie.",
   scene="farm_night", cast=["felix"], shot="felix", props={"felix": "phone"}, face={"felix": WORRY}),
 L("He drove four hours back through the rain. The carols were worse this time.",
   scene="rain_road", shot="W", face={"felix": WORRY}),
 L("At six in the morning he walked into gate twelve, and his mom handed him the very last spoon of gravy.",
   scene="airport_gate", cast=["felix", "connie", "grace"], shot="W", props={"connie": "mug"}, face={"felix": HAPPY, "connie": HAPPY, "grace": SMUG}),
 L("Felix got his family Christmas after all. At the airport. Where he could have spent the whole night, on triple pay.",
   shot="TWO", who=["felix", "grace"], acts={"grace": "shrug"}, face={"felix": SHOCK, "grace": SMUG}, jump=["felix"], after="boing"),
 L("Family really is priceless. It just helps to know which gate they're at.",
   shot="W", acts={"connie": "wave"}, face={"felix": HAPPY, "connie": HAPPY, "grace": HAPPY}, after="ding"),
]
vid = base("bem015", 9034, "video", "Gate Twelve", "airport_hall", 130, "mtr016", 12, 124,
  "money (take the triple-pay holiday shift, save for a house) vs family time (you can't put a price on Mom's gravy)",
  "I took triple pay to work Christmas Eve. My coworker drove home. His family flew to me ✈️",
  "Grace takes the triple-pay Christmas Eve shift at the airport. Felix turns it down and drives four hours home through a storm to be with his family. His family had other plans.\n"
  "Moral: family is priceless, it just helps to know which gate they're at.\n"
  "Music: \"Sunlit Ferry\" by DJ Saltwater (Mirage Tropical Records)\n\n#memes #comedy #cartoon #christmas #work",
  ["memes", "funny cartoon", "christmas eve", "airport", "holiday shift", "family", "coworkers", "animation"],
  [grace, felix, connie], V)

# ---------------- Short 2: 400 air fryers (risk vs a steady paycheck) ----------------
rafe = {"id": "rafe", "name": "Rafe", "kind": "human", "color": "#a0522d", "hair": {"style": "mohawk", "color": "#212121"},
        "top": {"color": "#fb8c00", "pattern": "hoodie"}, "bottom": "#263238", "accessories": ["cap:#5e35b1"]}
mina = {"id": "mina", "name": "Mina", "kind": "human", "color": "#ffdbac", "hair": {"style": "long", "color": "#212121"},
        "top": {"color": "#00897b", "pattern": "suit", "pattern_color": "#b2dfdb"}, "bottom": "#37474f", "accessories": ["glasses:#212121"]}
fry = {"id": "fry", "name": "Air fryer number 400", "kind": "mascot", "shape": "box", "color": "#37474f", "eye": "big", "scale": 0.5}
S2 = [
 L("Rafe spent his entire savings on four hundred air fryers. He calls it a business. His parents call it the garage.",
   scene="fryer_garage", cast=["rafe", "fry"], shot="W", acts={"rafe": "arms_up"}, face={"rafe": SMUG, "fry": HAPPY}, after="ding"),
 L("His sister Mina has had the same safe job for nine years. She believes in a steady paycheck, and in parking the car in the garage.",
   cast=["mina", "rafe"], shot="TWO", who=["mina", "rafe"], acts={"mina": "cross"}, face={"mina": CROSS, "rafe": HAPPY}, after="rimshot"),
 L("Rafe believes in risk. Big risk. Four hundred boxes of risk.",
   shot="rafe", acts={"rafe": "hips"}, face={"rafe": SMUG}),
 L("Then, on Christmas Eve, Mom's oven made a noise like a sad trombone, and died. With the turkey inside.",
   scene="smoke_kitchen", shot="TWO", who=["mina", "rafe"], face={"mina": SHOCK, "rafe": SHOCK}, jump=["mina", "rafe"], after="boing"),
 L("Rafe said, I may have a solution. Four hundred of them.",
   shot="rafe", acts={"rafe": "point"}, face={"rafe": SMUG}),
 L("Twelve air fryers, one turkey in pieces. The kitchen hummed like a spaceship, and so did Rafe.",
   scene="fryer_kitchen", shot="W", face={"rafe": HAPPY, "mina": HAPPY}, dance=10),
 L("Then the neighbors smelled it. Suddenly, everybody on the street needed a last-minute Christmas present.",
   scene="fryer_garage_open", cast=["rafe", "fry"], shot="W", acts={"rafe": "wave"}, face={"rafe": SHOCK, "fry": HAPPY}, after="ding"),
 L("By midnight Rafe had sold all four hundred, at full price. Mina said it was luck. Rafe said it was strategy.",
   cast=["mina", "rafe"], shot="TWO", who=["mina", "rafe"], props={"rafe": "cash"}, face={"mina": SHOCK, "rafe": SMUG}),
 L("He has already put every cent into four hundred hot cocoa machines.",
   shot="rafe", acts={"rafe": "arms_up"}, face={"rafe": SMUG}, after="rimshot"),
 L("And Mina, the safe one, is quietly clearing out her garage.",
   shot="TWO", who=["mina", "rafe"], acts={"mina": "shrug"}, face={"mina": SMUG, "rafe": SHOCK}, after="ding"),
]
s2 = base("bem015_s2", 9035, "short", "The Air Fryers", "fryer_garage", 75, "mtr014", 30, 121,
  "risk (bet everything on a big idea) vs security (a steady paycheck and a garage you can park in)",
  "My brother bought 400 air fryers. Then Mom's oven died on Christmas Eve 🦃 #shorts",
  "Rafe bets his savings on four hundred air fryers and fills his parents' garage. His sister Mina believes in a steady paycheck. Then Mom's oven dies with the turkey inside on Christmas Eve.\n"
  "Moral: playing it safe is smart, until you see what the risky one made by midnight.\n"
  "Music: \"Marina Embers\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #sidehustle #shorts",
  ["memes", "funny cartoon", "side hustle", "air fryer", "christmas dinner", "siblings", "animation", "shorts"],
  [rafe, mina, fry], S2)
for name, d in (("bem015", vid), ("bem015_s", s1), ("bem015_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
