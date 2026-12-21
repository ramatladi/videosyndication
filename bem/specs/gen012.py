"""Writes today's three Best Earthly Memes specs (21 Dec 2026)."""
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

# ---------------- video: the haggler meets his match ----------------
vic = {"id": "vic", "name": "Uncle Vic", "kind": "human", "color": "#f1c27d", "hair": {"style": "short", "color": "#9e9e9e"},
       "top": {"color": "#ef6c00", "pattern": "hoodie"}, "bottom": "#37474f", "accessories": ["cap:#1565c0", "mustache:#757575"], "shoes": "#4e342e"}
pia = {"id": "pia", "name": "Pia", "kind": "human", "color": "#8d5524", "hair": {"style": "curly", "color": "#2b1d14"},
       "top": {"color": "#00897b", "pattern": "hoodie"}, "bottom": "#5e35b1", "accessories": ["beanie:#e53935", "scarf:#fdd835"], "scale": 0.86}
hollis = {"id": "hollis", "name": "Mr. Hollis", "kind": "human", "color": "#e0ac69", "hair": {"style": "bald", "color": "#ffffff"},
          "top": {"color": "#c62828", "pattern": "stripes", "pattern_color": "#212121"}, "bottom": "#3e2723", "accessories": ["beard:#f5f5f5", "beanie:#2e7d32"]}
V = [
 L("Uncle Vic once haggled with a parking meter. The meter lost. He has never paid full price for anything.",
   scene="sled_hill", cast=["vic", "pia"], shot="W", acts={"vic": "hips"}, face={"vic": SMUG, "pia": HAPPY}, after="ding"),
 L("His niece Pia runs a hot cocoa stand on the sledding hill. Two dollars a cup. To Pia, a fair price is a fair price.",
   shot="pia", props={"pia": "mug"}, face={"pia": HAPPY}),
 L("Vic offered fifty cents. Pia said, it's two dollars, Uncle Vic. He said, sweetheart, two dollars is just where the conversation starts.",
   shot="TWO", who=["vic", "pia"], props={"vic": "cash"}, acts={"pia": "cross"}, face={"vic": SMUG, "pia": CROSS}),
 L("Pia said, it's real chocolate, and I've been up since six. Vic said, what a lovely story. Fifty cents.",
   shot="TWO", who=["vic", "pia"], acts={"pia": "point", "vic": "shrug"}, face={"pia": CROSS, "vic": SMUG}, after="rimshot"),
 L("She gave in. Vic drank the cheapest cocoa of his life, very loudly, so the whole hill could hear him win.",
   shot="vic", props={"vic": "mug"}, face={"vic": HAPPY}),
 L("Next stop, the Christmas tree lot. Pia came along to watch a professional at work.",
   scene="tree_lot", cast=["vic", "pia", "hollis"], shot="W", acts={"hollis": "wave"}, face={"hollis": HAPPY, "vic": SMUG, "pia": HAPPY}),
 L("Mr. Hollis wanted sixty dollars for a beautiful tree. Vic offered twenty, then stared at him without blinking for a full minute.",
   shot="TWO", who=["vic", "hollis"], acts={"vic": "cross"}, face={"vic": {"eye": "big", "brows": "angry", "mouth": "flat"}, "hollis": WORRY}),
 L("Mr. Hollis blinked first. He said, fine. Twenty dollars gets you this one.",
   shot="hollis", acts={"hollis": "point"}, face={"hollis": SMUG}, after="boing"),
 L("It was the size of a broccoli. Vic carried it to the car like a trophy.",
   shot="vic", props={"vic": "mini_tree"}, acts={"vic": "arms_up"}, face={"vic": SMUG}),
 L("Pia was studying. Not the trees. Uncle Vic.",
   shot="pia", acts={"pia": "think"}, face={"pia": {"eye": "happy", "brows": "raised", "mouth": "flat"}}),
 L("Vic dropped Pia back at her stand, took his famous shortcut, and parked the car nose-first in a snowbank.",
   scene="snow_ditch", cast=["vic"], shot="W", face={"vic": SHOCK}, jump=["vic"], after="boing"),
 L("No tow truck until Tuesday. The only person nearby with a sled and a rope was a girl who sells cocoa.",
   shot="vic", acts={"vic": "facepalm"}, face={"vic": WORRY}),
 L("Pia said, I can pull you out. Two hundred dollars.",
   cast=["vic", "pia"], shot="TWO", who=["vic", "pia"], acts={"pia": "hips"}, face={"pia": SMUG, "vic": SHOCK}, after="ding"),
 L("Vic's eyes lit up. Finally, a worthy opponent. One hundred, he said. One eighty, she said. They went back and forth for twenty minutes.",
   shot="TWO", who=["vic", "pia"], acts={"vic": "point", "pia": "cross"}, face={"vic": HAPPY, "pia": CROSS}),
 L("He got her all the way down to forty dollars, and he was so proud, he danced right there in the snow. Pia danced too. She had her reasons.",
   shot="W", acts={"vic": "arms_up", "pia": "arms_up"}, face={"vic": HAPPY, "pia": HAPPY}, dance=15),
 L("Back at her stand, Pia counted forty dollars. She had planned to charge him fifty cents.",
   scene="sled_hill", cast=["pia", "vic"], shot="pia", props={"pia": "cash"}, face={"pia": SMUG}, after="rimshot"),
 L("When Vic found out, he wasn't even mad. He was proud. He bought a cocoa, and paid full price, for the first time in his life.",
   shot="TWO", who=["pia", "vic"], props={"vic": "mug"}, face={"vic": HAPPY, "pia": HAPPY}),
 L("Teach a kid to haggle, and one day she'll open at two hundred.",
   shot="W", acts={"pia": "wave", "vic": "wave"}, face={"pia": SMUG, "vic": HAPPY}),
]
vid = base("bem012", 9024, "video", "The Haggler", "sled_hill", 139, "mtr024", 30, 124,
  "always haggle (every price is just a starting point) vs a fair price is a fair price",
  "My uncle haggled my cocoa down to 50 cents. Then his car hit a snowbank ☕",
  "Uncle Vic has never paid full price for anything, not even his niece's hot cocoa. Then his car meets a snowbank, and the only help around is Pia.\n"
  "Moral: teach a kid to haggle, and one day she'll open at two hundred.\n"
  "Music: \"Basalt Lantern\" by Saltglass Society (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #money",
  ["memes", "funny cartoon", "haggling", "uncle", "hot cocoa", "winter", "animation"],
  [vic, pia, hollis], V)
# ---------------- Short 1: the soft launch ----------------
noor = {"id": "noor", "name": "Noor", "kind": "human", "color": "#c68642", "hair": {"style": "long", "color": "#1a1a1a"},
        "top": {"color": "#fbc02d", "pattern": "suit", "pattern_color": "#ffffff"}, "bottom": "#283593", "accessories": ["beanie:#f06292"]}
cal = {"id": "cal", "name": "Cal", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#f9a825"},
       "top": {"color": "#43a047", "pattern": "hoodie"}, "bottom": "#4e342e", "accessories": ["scarf:#c62828"]}
S1 = [
 L("Noor posts everything online. Her breakfast. Her shoes. A cloud that looked like her cousin.",
   scene="cafe", cast=["noor", "cal"], shot="W", props={"noor": "phone"}, face={"noor": HAPPY, "cal": WORRY}, after="ding"),
 L("Her boyfriend Cal is very private. The internet knows him on a need-to-know basis.",
   shot="cal", acts={"cal": "cross"}, face={"cal": CROSS}),
 L("So Noor soft-launched him. One photo. Just his elbow, next to her latte.",
   shot="TWO", who=["noor", "cal"], props={"noor": "phone_elbow"}, face={"noor": SMUG, "cal": WORRY}),
 L("By lunchtime, Cal's elbow had ten thousand likes. Everyone was asking: who is the elbow?",
   shot="cal", face={"cal": SHOCK}, jump=["cal"], after="boing"),
 L("That night in the town square, Cal wore long sleeves. It didn't help. Everyone knew that elbow.",
   scene="plaza_night", cast=["noor", "cal"], shot="W", acts={"cal": "facepalm"}, face={"cal": WORRY, "noor": HAPPY}),
 L("Then the band started up, and Noor filmed them dancing. Cal kept everything out of the shot, except the elbow.",
   shot="W", props={"noor": "phone"}, acts={"cal": "arms_up"}, face={"noor": HAPPY, "cal": HAPPY}, dance=10),
 L("The elbow video got a million views. Noor got a hundred new followers. The elbow got a lotion deal.",
   shot="TWO", who=["noor", "cal"], props={"noor": "phone_elbow"}, face={"noor": {"eye": "big", "brows": "worried", "mouth": "flat"}, "cal": SMUG}, after="rimshot"),
 L("Now Cal's elbow is more famous than Noor. Cal still won't show his face.",
   shot="cal", acts={"cal": "hips"}, face={"cal": SMUG}),
 L("Noor wanted fame. Cal wanted privacy. His elbow got both.",
   shot="W", acts={"cal": "wave", "noor": "shrug"}, face={"cal": HAPPY, "noor": WORRY}),
]
s1 = base("bem012_s", 9025, "short", "The Soft Launch", "cafe", 70, "mtr025", 30, 126,
  "share everything online vs keep your life private",
  "My girlfriend posted just my elbow. Now my elbow is more famous than her 💪 #shorts",
  "Noor posts everything. Cal posts nothing. So she soft-launches him with one photo of his elbow, and the elbow takes over.\n"
  "Moral: Noor wanted fame. Cal wanted privacy. His elbow got both.\n"
  "Music: \"Lilac Promenade\" by Les Nuits Pastel (Mirage Tropical Records)\n\n#memes #comedy #cartoon #couples #shorts",
  ["memes", "funny cartoon", "couples", "soft launch", "relationships", "privacy", "animation", "shorts"],
  [noor, cal], S1)
# ---------------- Short 2: always reachable ----------------
darius = {"id": "darius", "name": "Darius", "kind": "human", "color": "#8d5524", "hair": {"style": "short", "color": "#1a1a1a"},
          "top": {"color": "#90caf9", "pattern": "suit", "pattern_color": "#1565c0"}, "bottom": "#263238", "accessories": ["glasses:#212121", "tie:#fdd835"]}
lola = {"id": "lola", "name": "Lola", "kind": "human", "color": "#ffdbac", "hair": {"style": "long", "color": "#bf360c"},
        "top": {"color": "#ff8a80", "pattern": "stripes", "pattern_color": "#ffffff"}, "bottom": "#00838f", "accessories": ["sunglasses:#212121"]}
S2 = [
 L("Last day before the holidays. Darius packed two laptops. Lola packed sunscreen.",
   scene="xmas_office", cast=["darius", "lola"], shot="W", props={"darius": "laptops", "lola": "sunscreen"}, face={"darius": SMUG, "lola": HAPPY}, after="ding"),
 L("Darius says a great employee is always reachable. Lola set her out-of-office back in October. It just says: no.",
   shot="TWO", who=["darius", "lola"], acts={"lola": "hips"}, face={"darius": SMUG, "lola": SMUG}, after="rimshot"),
 L("They ended up at the same beach resort. Lola went straight for the sea. Darius went straight for his inbox.",
   scene="beach_resort", cast=["darius", "lola"], shot="W", props={"darius": "laptop"}, acts={"lola": "arms_up"}, face={"lola": HAPPY, "darius": SMUG}),
 L("He answered emails from the sun lounger, and replied all from the inflatable flamingo.",
   shot="W", props={"darius": "phone"}, face={"darius": SMUG}, after="boing"),
 L("Lola didn't check her phone once. It was possibly in the sea.",
   shot="lola", acts={"lola": "shrug"}, face={"lola": HAPPY}),
 L("When the resort band played, Lola danced on the sand. Darius danced too, with one hand, still typing.",
   shot="W", props={"darius": "phone"}, acts={"lola": "arms_up"}, face={"lola": HAPPY, "darius": HAPPY}, dance=10),
 L("Then Darius emailed the boss a cheerful holiday update. Four seconds later, a reply.",
   shot="darius", props={"darius": "phone"}, face={"darius": SMUG}, after="ding"),
 L("The boss's out-of-office. It just said: no. He'd copied it from Lola.",
   shot="TWO", who=["darius", "lola"], face={"darius": SHOCK, "lola": HAPPY}, jump=["darius"], after="boing"),
 L("Being always reachable is a lovely quality. Unless everyone you're reaching is on a beach.",
   shot="W", acts={"lola": "wave", "darius": "facepalm"}, face={"lola": HAPPY, "darius": WORRY}),
]
s2 = base("bem012_s2", 9026, "short", "Out of Office", "xmas_office", 70, "mtr026", 30, 121,
  "always reachable (a great employee never logs off) vs real time off (the out-of-office just says no)",
  "My coworker took 2 laptops to the beach. The boss's out-of-office just said no 💻 #shorts",
  "Darius never logs off, not even on a beach. Lola's out-of-office has said no since October. Then he emails the boss.\n"
  "Moral: being always reachable is a lovely quality, unless everyone you're reaching is on a beach.\n"
  "Music: \"Opaline Harbour\" by Aurelle Vane (Mirage Tropical Records)\n\n#memes #comedy #cartoon #work #shorts",
  ["memes", "funny cartoon", "office", "vacation", "work life balance", "coworkers", "animation", "shorts"],
  [darius, lola], S2)
for name, d in (("bem012", vid), ("bem012_s", s1), ("bem012_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
