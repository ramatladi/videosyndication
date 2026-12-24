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
 L("Grandma Bunny asked Arlo if he played cards. Hazel's whole family went very quiet.",
   scene="card_den", cast=["arlo", "bunny"], shot="W", acts={"bunny": "wave"}, face={"bunny": HAPPY, "arlo": SHOCK}, after="ding"),
 L("Hazel pulled him aside. In this family, you play to win. Always. No mercy.",
   cast=["hazel", "arlo"], shot="TWO", who=["hazel", "arlo"], acts={"hazel": "point"}, face={"hazel": CROSS, "arlo": SHOCK}),
 L("But Arlo is a nice guy. He believes you always let Grandma win.",
   shot="arlo", acts={"arlo": "shrug"}, face={"arlo": HAPPY}),
 L("So he played badly on purpose. He folded a winning hand, and smiled at Grandma.",
   cast=["arlo", "bunny"], shot="W", face={"arlo": SMUG, "bunny": SMUG}, after="rimshot"),
 L("Grandma smiled back. Grandma is nice too. She had decided to let the new boyfriend win.",
   shot="bunny", acts={"bunny": "hips"}, face={"bunny": SMUG}),
 L("So now two people were losing on purpose. Grandma threw away an ace, just to be safe.",
   shot="W", acts={"bunny": "think", "arlo": "think"}, face={"bunny": HAPPY, "arlo": HAPPY}),
 L("Eleven hands of the worst card game ever played. They danced away from every win like it was hot.",
   shot="W", face={"bunny": HAPPY, "arlo": HAPPY}, dance=10),
 L("Then Hazel sat down. Hazel does not lose on purpose. Hazel won every single hand.",
   cast=["hazel", "bunny"], shot="W", acts={"hazel": "arms_up"}, face={"hazel": SMUG, "bunny": SMUG}, after="ding"),
 L("Then Grandma explained the family rule. The winner does the dishes. For twenty-three relatives.",
   scene="dish_sink", cast=["hazel", "arlo"], shot="TWO", who=["hazel", "arlo"], props={"hazel": "sponge"}, face={"hazel": SHOCK, "arlo": SMUG}, jump=["hazel"], after="boing"),
 L("Arlo got a towel. Grandma got the comfy chair. Be nice and let Grandma win. Just ask what winning means first.",
   scene="card_den", cast=["arlo", "bunny"], shot="W", acts={"arlo": "wave"}, face={"bunny": SMUG, "arlo": HAPPY}, after="ding"),
]
s1 = base("bem015_s", 9033, "short", "Grandma's Card Game", "card_den", 75, "mtr021", 40, 123,
  "kindness (let Grandma win) vs competition (in this family you play to win, always)",
  "I let my girlfriend's grandma win at cards. She was letting me win too 🃏 #shorts",
  "Arlo meets his girlfriend's grandma and decides to be nice and let her win at cards. His girlfriend Hazel says in this family you always play to win. Grandma has her own plan.\n"
  "Moral: be nice and let Grandma win, just ask what winning means first.\n"
  "Music: \"Amber Porchlight\" by Ellis Honeywell (Mirage Tropical Records)\n\n#memes #comedy #cartoon #grandma #shorts",
  ["memes", "funny cartoon", "grandma", "card game", "meeting the family", "christmas eve", "animation", "shorts"],
  [arlo, hazel, bunny], S1)

# ---------------- video: triple pay vs family time ----------------
grace = {"id": "grace", "name": "Grace", "kind": "human", "color": "#c68642", "hair": {"style": "ponytail", "color": "#3e2723"},
         "top": {"color": "#1e88e5", "pattern": "suit", "pattern_color": "#bbdefb"}, "bottom": "#263238", "accessories": ["scarf:#fdd835"]}
felix = {"id": "felix", "name": "Felix", "kind": "human", "color": "#f1c27d", "hair": {"style": "short", "color": "#d84315"},
         "top": {"color": "#e53935", "pattern": "hoodie"}, "bottom": "#3e2723", "accessories": ["beanie:#43a047"]}
connie = {"id": "connie", "name": "Marigold", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#bf360c"},
          "top": {"color": "#ff7043", "pattern": "stripes", "pattern_color": "#fff3e0"}, "bottom": "#5d4037", "accessories": ["glasses:#7b1fa2", "party_hat:#fdd835"]}
V = [
 L("The airport, Christmas Eve. The boss offered double pay for the night shift, and Felix laughed at him.",
   scene="airport_hall", cast=["grace", "felix"], shot="W", face={"grace": SHOCK, "felix": HAPPY}, jump=["felix"], after="ding"),
 L("Grace said yes before he finished the sentence. She's saving for a house. Double pay is a whole doorknob.",
   shot="grace", acts={"grace": "arms_up"}, face={"grace": HAPPY}, after="rimshot"),
 L("Felix said no. Christmas is for family. You can't put a price on Mom's gravy.",
   shot="felix", acts={"felix": "cross"}, face={"felix": SMUG}),
 L("Grace said she could put a price on gravy. Double. Plus overtime.",
   shot="TWO", who=["grace", "felix"], acts={"grace": "point"}, face={"grace": SMUG, "felix": CROSS}),
 L("So Felix drove four hours home through the storm, singing carols to stay awake. Badly.",
   scene="rain_road", cast=["felix"], shot="W", acts={"felix": "wave"}, face={"felix": HAPPY}),
 L("He walked in at midnight, soaked, holding a pie. The house was dark. Nobody was home.",
   scene="farm_night", shot="felix", props={"felix": "pie"}, face={"felix": SHOCK}, after="boing"),
 L("Then his phone buzzed. His whole family had flown in to surprise him. They had just landed.",
   shot="felix", props={"felix": "phone"}, face={"felix": SHOCK}, jump=["felix"]),
 L("Then the storm closed every road out. They were stuck at the airport. Grace's airport.",
   shot="felix", acts={"felix": "facepalm"}, face={"felix": WORRY}, after="rimshot"),
 L("At gate twelve, Grace found forty-one stranded travelers, one sad little tree, and Felix's mom, Marigold.",
   scene="airport_gate", cast=["grace", "connie"], shot="W", face={"grace": SHOCK, "connie": WORRY}),
 L("Marigold had brought the gravy. In her carry-on. Nobody at security was brave enough to argue.",
   shot="connie", props={"connie": "gravy"}, face={"connie": SMUG}, after="rimshot"),
 L("So Grace did her job. Blankets, music, and forty-one paper plates.",
   shot="TWO", who=["grace", "connie"], acts={"grace": "arms_up"}, props={"connie": "gravy"}, face={"grace": HAPPY, "connie": HAPPY}),
 L("Gate twelve became the best Christmas party the airport had ever seen. Marigold taught everybody her dance.",
   shot="W", face={"grace": HAPPY, "connie": HAPPY}, dance=15),
 L("Felix watched it all on a video call, alone in his parents' kitchen, with a cold pie.",
   scene="farm_night", cast=["felix"], shot="felix", props={"felix": "pie"}, face={"felix": WORRY}),
 L("He drove four hours back through the rain. The carols were worse this time.",
   scene="rain_road", shot="W", face={"felix": WORRY}),
 L("At six in the morning he walked into gate twelve, and his mom handed him the very last spoon of gravy.",
   scene="airport_gate", cast=["felix", "connie", "grace"], shot="W", props={"connie": "gravy"}, face={"felix": HAPPY, "connie": HAPPY, "grace": SMUG}),
 L("Felix got his family Christmas after all. At the airport. Where he could have worked all night, for double pay.",
   shot="TWO", who=["felix", "grace"], acts={"grace": "shrug"}, face={"felix": SHOCK, "grace": SMUG}, jump=["felix"], after="boing"),
 L("Family really is priceless. It just helps to know which gate they're at.",
   shot="W", acts={"connie": "wave"}, face={"felix": HAPPY, "connie": HAPPY, "grace": HAPPY}, after="ding"),
]
vid = base("bem015", 9034, "video", "Gate Twelve", "airport_hall", 130, "mtr016", 12, 124,
  "money (take the double-pay holiday shift, save for a house) vs family time (you can't put a price on Mom's gravy)",
  "I worked Christmas Eve for double pay. My coworker drove 4 hours home. Wrong move ✈️",
  "Grace takes the double-pay Christmas Eve shift at the airport. Felix turns it down and drives four hours home through a storm to be with his family. His family had other plans.\n"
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
   scene="fryer_garage", cast=["rafe", "mina"], shot="W", acts={"rafe": "arms_up"}, face={"rafe": SMUG, "mina": CROSS}, after="ding"),
 L("His sister Mina has had the same safe job for nine years. She believes in a steady paycheck, and in parking the car in the garage.",
   shot="TWO", who=["mina", "rafe"], acts={"mina": "cross"}, face={"mina": CROSS, "rafe": HAPPY}, after="rimshot"),
 L("Rafe believes in risk. Big risk. Four hundred boxes of risk.",
   shot="rafe", acts={"rafe": "hips"}, face={"rafe": SMUG}),
 L("Then, on Christmas Eve, Mom's oven made a noise like a sad trombone, and died. With the turkey inside.",
   scene="smoke_kitchen", shot="TWO", who=["mina", "rafe"], face={"mina": SHOCK, "rafe": SHOCK}, jump=["mina", "rafe"], after="boing"),
 L("Rafe said, I may have a solution. Four hundred of them.",
   shot="rafe", acts={"rafe": "point"}, face={"rafe": SMUG}),
 L("Twelve air fryers, one turkey in pieces. The kitchen hummed like a spaceship, and so did Rafe.",
   scene="fryer_kitchen", shot="W", face={"rafe": HAPPY, "mina": HAPPY}, dance=10),
 L("Then the neighbors smelled it. Suddenly, everybody on the street needed a last-minute Christmas present.",
   scene="fryer_garage_open", shot="W", acts={"rafe": "wave"}, face={"rafe": SHOCK, "mina": SHOCK}, after="ding"),
 L("By midnight Rafe had sold all four hundred, at full price. Mina said it was luck. Rafe said it was strategy.",
   scene="fryer_garage_empty", shot="TWO", who=["mina", "rafe"], props={"rafe": "cash"}, face={"mina": SHOCK, "rafe": SMUG}),
 L("He has already put every cent into four hundred hot cocoa machines. For New Year's.",
   shot="rafe", acts={"rafe": "arms_up"}, face={"rafe": SMUG}, after="rimshot"),
 L("And Mina, the safe one, just asked him how many cocoa machines are left.",
   shot="TWO", who=["mina", "rafe"], acts={"mina": "shrug"}, face={"mina": SMUG, "rafe": SHOCK}, after="ding"),
]
s2 = base("bem015_s2", 9035, "short", "The Air Fryers", "fryer_garage", 75, "mtr014", 30, 121,
  "risk (bet everything on a big idea) vs security (a steady paycheck and a garage you can park in)",
  "My brother bought 400 air fryers. Then Mom's oven died on Christmas Eve 🦃 #shorts",
  "Rafe bets his savings on four hundred air fryers and fills his parents' garage. His sister Mina believes in a steady paycheck. Then Mom's oven dies with the turkey inside on Christmas Eve.\n"
  "Moral: playing it safe is smart, until you see what the risky one made by midnight.\n"
  "Music: \"Marina Embers\" by Northline Arc (Mirage Tropical Records)\n\n#memes #comedy #cartoon #sidehustle #shorts",
  ["memes", "funny cartoon", "side hustle", "air fryer", "christmas dinner", "siblings", "animation", "shorts"],
  [rafe, mina], S2)
for name, d in (("bem015", vid), ("bem015_s", s1), ("bem015_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
