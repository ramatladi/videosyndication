"""Writes today's three Best Earthly Memes specs (23 Dec 2026)."""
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

# ---------------- Short 1: the wrapping (presentation vs a gift is for using) ----------------
marisol = {"id": "marisol", "name": "Marisol", "kind": "human", "color": "#c68642", "hair": {"style": "long", "color": "#4e2a1a"},
           "top": {"color": "#ec407a", "pattern": "stripes", "pattern_color": "#fff59d"}, "bottom": "#311b92", "accessories": ["bow:#ffd54f"]}
bodhi = {"id": "bodhi", "name": "Bodhi", "kind": "human", "color": "#f1c27d", "hair": {"style": "mohawk", "color": "#ff8f00"},
         "top": {"color": "#00897b", "pattern": "hoodie"}, "bottom": "#263238", "accessories": ["beard:#ff8f00", "glasses:#212121"]}
box = {"id": "box", "name": "The Perfect Present", "kind": "mascot", "shape": "gift", "color": "#f5f5f5", "ribbon": "#d4a017", "eye": "big", "scale": 0.7}
S1 = [
 L("Marisol spent forty dollars on wrapping paper. For a ten dollar present.",
   scene="gift_shop", cast=["marisol", "box"], shot="W", acts={"marisol": "hips"}, face={"marisol": SMUG, "box": HAPPY}, after="ding"),
 L("Her rule: the wrapping is the gift. She once gift-wrapped a gift-wrapping kit.",
   shot="marisol", face={"marisol": SMUG}, after="rimshot"),
 L("Her husband Bodhi wraps presents in whatever is nearby. This year, a sock. He thinks a gift is for using, not admiring.",
   cast=["marisol", "bodhi"], shot="TWO", who=["marisol", "bodhi"], props={"bodhi": "socks"}, face={"marisol": SHOCK, "bodhi": HAPPY}),
 L("Christmas morning. Bodhi's sock was ripped open in two seconds. Inside: a mug. Everybody loved the mug.",
   scene="swap_room", shot="TWO", who=["marisol", "bodhi"], props={"bodhi": "mug"}, face={"bodhi": HAPPY, "marisol": CROSS}),
 L("Marisol's present just sat there, gleaming. Nobody dared touch it. It looked like it belonged in a museum.",
   cast=["bodhi", "box"], shot="W", acts={"bodhi": "think"}, face={"bodhi": WORRY, "box": HAPPY}),
 L("So the family did what you do with art. They gave it the place of honour, and never opened it.",
   shot="box", face={"box": SMUG}),
 L("Three Christmases in a row, the whole family danced around it, very carefully, like it might go off.",
   shot="W", face={"bodhi": HAPPY, "box": HAPPY}, dance=10),
 L("This year, Bodhi finally opened it. Inside: a gift card. It had expired two Christmases ago.",
   cast=["bodhi", "marisol"], shot="TWO", who=["bodhi", "marisol"], props={"bodhi": "envelope"}, face={"bodhi": SHOCK, "marisol": SHOCK}, jump=["bodhi"], after="boing"),
 L("Marisol stared at it for a long time. Bodhi did not say anything. He didn't have to.",
   shot="TWO", who=["bodhi", "marisol"], acts={"bodhi": "shrug"}, face={"marisol": WORRY, "bodhi": SMUG}),
 L("So Marisol wrapped the expired card back up. It looked incredible.",
   cast=["marisol", "box"], shot="W", acts={"marisol": "arms_up"}, face={"marisol": HAPPY, "box": SMUG}, after="ding"),
]
s1 = base("bem014_s", 9030, "short", "The Wrapping", "gift_shop", 78, "mtr012", 30, 122,
  "presentation (the wrapping is the gift) vs use (a gift is for using, not admiring)",
  "My wife wrapped a gift so perfectly nobody opened it for 3 years 🎀 #shorts",
  "Marisol spends forty dollars wrapping a ten dollar present. Bodhi wraps his in a sock. One gets opened in two seconds; the other is too beautiful to touch.\n"
  "Moral: a gift is for using, but Marisol's wrapping is still incredible.\n"
  "Music: \"Lantern Coast\" by Saltglass Society (Mirage Tropical Records)\n\n#memes #comedy #cartoon #christmas #shorts",
  ["memes", "funny cartoon", "gift wrapping", "christmas morning", "married life", "presents", "animation", "shorts"],
  [marisol, bodhi, box], S1)

# ---------------- video: manifesting vs asking ----------------
ezra = {"id": "ezra", "name": "Ezra", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#212121"},
        "top": {"color": "#9ccc65", "pattern": "stripes", "pattern_color": "#f1f8e9"}, "bottom": "#33691e", "accessories": ["glasses:#212121"]}
tamsin = {"id": "tamsin", "name": "Tamsin", "kind": "human", "color": "#8d5524", "hair": {"style": "ponytail", "color": "#1a1a1a"},
          "top": {"color": "#26c6da", "pattern": "hoodie"}, "bottom": "#37474f", "accessories": ["scarf:#ffca28", "beanie:#e53935"]}
noa = {"id": "noa", "name": "Noa", "kind": "human", "color": "#e0ac69", "hair": {"style": "bun", "color": "#6d4c41"},
       "top": {"color": "#ff7043", "pattern": "suit", "pattern_color": "#ffe0b2"}, "bottom": "#455a64", "accessories": ["cap:#00897b"]}
parcel = {"id": "parcel", "name": "Box 38", "kind": "mascot", "shape": "box", "color": "#c8a165", "eye": "big", "scale": 0.5}
V = [
 L("Every night, Ezra writes, I have a girlfriend, a hundred times in a notebook. He does not have a girlfriend.",
   scene="notebook_flat", cast=["ezra", "tamsin"], shot="W", props={"ezra": "papers"}, face={"ezra": SMUG, "tamsin": SHOCK}, after="ding"),
 L("It's called manifesting. Thirty-seven notebooks so far. The universe hasn't replied, but Ezra says it's very busy.",
   shot="ezra", acts={"ezra": "arms_up"}, face={"ezra": SMUG}),
 L("His best friend Tamsin believes in a different method. It's called asking.",
   shot="tamsin", acts={"tamsin": "shrug"}, face={"tamsin": HAPPY}, after="rimshot"),
 L("Ezra says asking is for people who don't trust the universe. Tamsin says the universe has never once bought her a pizza.",
   shot="TWO", who=["ezra", "tamsin"], acts={"ezra": "point"}, face={"ezra": SMUG, "tamsin": SMUG}),
 L("So she took him out to prove it. At the pizza place, Tamsin asked for extra garlic knots. She got extra garlic knots.",
   scene="pizza_shop", shot="tamsin", acts={"tamsin": "arms_up"}, face={"tamsin": HAPPY}),
 L("Ezra closed his eyes and manifested extra garlic knots. He got the bill.",
   shot="ezra", props={"ezra": "envelope"}, face={"ezra": WORRY}, after="rimshot"),
 L("At karaoke, Ezra stood very still, waiting for the universe to send him a duet partner.",
   scene="karaoke_room", shot="ezra", acts={"ezra": "think"}, face={"ezra": SMUG}),
 L("Tamsin just asked the whole room. The whole room said yes.",
   shot="TWO", who=["tamsin", "ezra"], acts={"tamsin": "wave"}, face={"tamsin": HAPPY, "ezra": SHOCK}),
 L("Everybody sang. Everybody danced. Ezra danced too, with his eyes shut, still manifesting, mostly in the wrong direction.",
   shot="W", face={"ezra": HAPPY, "tamsin": HAPPY}, dance=14),
 L("Midnight. Snow. No cab anywhere. Ezra stared at the empty street and manifested very, very hard.",
   scene="cab_curb", shot="ezra", acts={"ezra": "think"}, face={"ezra": WORRY}),
 L("Tamsin raised one hand, and a cab pulled up. Ezra said, no thanks. He was manifesting his own.",
   shot="TWO", who=["tamsin", "ezra"], acts={"tamsin": "wave"}, face={"tamsin": SMUG, "ezra": SMUG}, after="boing"),
 L("He walked home. It took two hours. Very good manifesting weather.",
   shot="ezra", face={"ezra": WORRY}),
 L("Next morning, the doorbell. It was Noa, the delivery driver, with box number thirty-eight. More notebooks.",
   scene="notebook_flat", cast=["ezra", "noa", "parcel"], shot="W", face={"ezra": SHOCK, "noa": HAPPY, "parcel": HAPPY}, after="ding"),
 L("Noa had delivered every one of those thirty-eight boxes. Noa had been wondering when he'd ask.",
   shot="TWO", who=["ezra", "noa"], acts={"noa": "hips"}, face={"noa": SMUG, "ezra": SHOCK}),
 L("He didn't. So Noa asked. Ezra said yes so fast, he dropped box thirty-eight.",
   shot="W", acts={"noa": "wave"}, face={"ezra": HAPPY, "noa": HAPPY, "parcel": SHOCK}, jump=["ezra", "parcel"], after="boing"),
 L("Ezra still says manifesting works. And technically, it did. You just have to order a lot of notebooks.",
   shot="W", acts={"ezra": "arms_up"}, face={"ezra": SMUG, "noa": HAPPY, "parcel": HAPPY}),
]
vid = base("bem014", 9031, "video", "The Notebooks", "notebook_flat", 128, "mtr013", 30, 120,
  "manifesting (write it down and wait for the universe) vs asking (go out and ask for what you want)",
  "My friend writes 'I have a girlfriend' 100 times a night. Then box 38 arrived 📦",
  "Ezra writes his wishes in notebooks every night and waits for the universe. His best friend Tamsin just asks. A night out with pizza, karaoke and no cab puts both methods to the test. Then box thirty-eight arrives.\n"
  "Moral: the universe helps, but somebody still has to ask.\n"
  "Music: \"Sunbird Valley\" by Aurelle Vane (Mirage Tropical Records)\n\n#memes #comedy #cartoon #friends #dating",
  ["memes", "funny cartoon", "manifesting", "dating", "best friends", "karaoke", "new year", "animation"],
  [ezra, tamsin, noa, parcel], V)

# ---------------- Short 2: the phone bill (pay your own way vs family is a team) ----------------
hal = {"id": "hal", "name": "Dad", "kind": "human", "color": "#e0ac69", "hair": {"style": "short", "color": "#9e9e9e"},
       "top": {"color": "#8d6e63", "pattern": "stripes", "pattern_color": "#ffcc80"}, "bottom": "#3e2723", "accessories": ["beard:#9e9e9e", "glasses:#1565c0"]}
theo = {"id": "theo", "name": "Dez", "kind": "human", "color": "#a0522d", "hair": {"style": "curly", "color": "#1a1a1a"},
        "top": {"color": "#c0ca33", "pattern": "hoodie"}, "bottom": "#283593", "accessories": ["beanie:#1e88e5"]}
pup = {"id": "pup", "name": "Pickle", "kind": "animal", "color": "#c68e4e", "eye": "happy", "scale": 0.75, "ears": "dog", "inner": "#8d6e63"}
fone = {"id": "fone", "name": "Dez's phone", "kind": "mascot", "shape": "phone", "color": "#26c6da", "eye": "big", "scale": 0.6}
S2 = [
 L("Dad's Christmas present to Dez this year: his very own phone bill.",
   scene="dad_den", cast=["hal", "theo"], shot="W", props={"hal": "envelope"}, face={"hal": SMUG, "theo": SHOCK}, after="ding"),
 L("Dez is twenty-six. Dad believes a grown man pays his own way.",
   shot="hal", acts={"hal": "hips"}, face={"hal": SMUG}),
 L("Dez believes a family is a team. And the team plan was very cheap.",
   shot="TWO", who=["hal", "theo"], acts={"theo": "shrug"}, face={"theo": HAPPY, "hal": CROSS}, after="rimshot"),
 L("So Dez went fully independent. He left the family plan, the family couch, and the family fridge.",
   scene="tiny_flat", cast=["theo", "fone"], shot="W", face={"theo": SMUG, "fone": HAPPY}),
 L("His new flat has one window, one pot, and a mattress that came pre-folded. Dez danced around it. It took four steps.",
   shot="W", face={"theo": HAPPY, "fone": HAPPY}, dance=10),
 L("Back home, Dad sat down for the season finale of his favorite fishing show.",
   scene="dad_den", cast=["hal", "pup"], shot="W", face={"hal": HAPPY, "pup": HAPPY}),
 L("The screen went black. The streaming account was Dez's. Dez had been paying for it for six years.",
   scene="dad_den_dark", shot="W", acts={"hal": "facepalm"}, face={"hal": SHOCK, "pup": SHOCK}, jump=["hal", "pup"], after="boing"),
 L("Dad drove over that night with a casserole and a proposal.",
   scene="tiny_flat", cast=["theo", "hal"], shot="TWO", who=["theo", "hal"], props={"hal": "casserole"}, face={"hal": WORRY, "theo": SMUG}),
 L("The team is back together. Dad brought the casserole. Dez brought the password.",
   shot="TWO", who=["theo", "hal"], acts={"hal": "shrug", "theo": "wave"}, face={"hal": HAPPY, "theo": HAPPY}),
 L("Pickle the dog had known who paid for six years. Pickle has never once paid for anything.",
   scene="dad_den", cast=["hal", "pup"], shot="W", face={"hal": HAPPY, "pup": SMUG}),
]
s2 = base("bem014_s2", 9032, "short", "The Phone Bill", "dad_den", 75, "mtr017", 30, 108,
  "pay your own way (a grown man pays his own bills) vs family is a team (share the plan)",
  "Dad gave me my own phone bill for Christmas. Then his fishing show went black 📺 #shorts",
  "For Christmas, Dad hands his 26-year-old son Dez his own phone bill. Dez goes fully independent. Then Dad sits down for the season finale of his fishing show.\n"
  "Moral: a grown man pays his own way, once he checks who was paying for the fish.\n"
  "Music: \"Papaya Tidepool\" by Coco Meridian (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
  ["memes", "funny cartoon", "dad", "phone bill", "moving out", "family", "christmas", "shorts"],
  [hal, theo, pup, fone], S2)
for name, d in (("bem014", vid), ("bem014_s", s1), ("bem014_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
