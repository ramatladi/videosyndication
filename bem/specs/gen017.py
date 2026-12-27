"""Writes today's three Best Earthly Memes specs (27 Dec 2026)."""
import json
NAR = {"id": "nar", "name": "Narrator", "kind": "narrator", "voice": {"id": "am_michael", "pitch": 0, "tempo": 1.06}}
HAPPY = {"eye": "happy", "mouth": "smile"}; SHOCK = {"eye": "big", "brows": "raised", "mouth": "flat"}
WORRY = {"brows": "worried", "mouth": "frown"}; CROSS = {"brows": "angry", "mouth": "flat"}; SMUG = {"eye": "happy", "brows": "raised", "mouth": "smile"}
TEARS = {"eye": "happy", "mouth": "smile", "tears": True}
def L(text, **kw):
    d = {"spk": "nar", "text": text}; d.update(kw); return d
def base(slug, idn, fmt, title, scene, target, song, off, bpm, dilemma, yt, desc, tags, cast, lines):
    v = fmt == 'video'
    return {"engine": "cast", "brand": "bem", "desk": False, "min_seconds": 25, "music": "file", "music_bed": 0.2, "fps": 25,
            "id": idn, "slug": slug, "format": fmt, "title": title, "scene": scene, "target_seconds": target,
            "intro_seconds": 1.0 if v else 0.6, "outro_seconds": 2.8 if v else 2.4, "ident_seconds": 1.1 if v else 0.9,
            "outro_card_seconds": 2.0 if v else 1.8, "music_file": f"out/{song}.master.wav", "music_offset": off, "music_bpm": bpm,
            "dilemma": dilemma, "youtube_title": yt, "description": desc, "tags": tags, "cast": [NAR] + cast, "lines": lines}

# ---------------- Video: the price war on the pier (competition vs cooperation) ----------------
delphine = {"id": "delphine", "name": "Delphine", "kind": "human", "color": "#f1c27d", "hair": {"style": "bun", "color": "#3e2723"},
            "top": {"color": "#e53935", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#263238", "accessories": ["bow:#ffd740", "scarf:#fafafa"]}
augustin = {"id": "augustin", "name": "Augustin", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#d84315"},
            "top": {"color": "#1e88e5", "pattern": "hoodie"}, "bottom": "#4e342e", "accessories": ["beard:#d84315", "glasses:#263238"]}
V = [
 L("Two carts. One pier. Delphine sells party hats, Augustin sells party horns, and only one of them can win New Year's Eve.",
   scene="pier_day", cast=["delphine", "augustin"], shot="W", acts={"delphine": "hips", "augustin": "cross"}, face={"delphine": CROSS, "augustin": CROSS}, after="ding"),
 L("Delphine believes in winning. If there is one customer on this pier, he is wearing her hat.",
   shot="delphine", props={"delphine": "party_hat"}, face={"delphine": SMUG}),
 L("Augustin believes there's enough pier for everybody. Delphine has done the math. There isn't.",
   shot="augustin", props={"augustin": "noisemaker"}, face={"augustin": HAPPY}, after="rimshot"),
 L("On Monday, Delphine cut her hats to three dollars. On Tuesday, Augustin cut his horns to two, so she wouldn't feel lonely.",
   shot="TWO", who=["delphine", "augustin"], acts={"delphine": "point", "augustin": "point"}, face={"delphine": CROSS, "augustin": CROSS}),
 L("By Tuesday night, a hat cost one dollar, a horn cost fifty cents, and neither of them could afford lunch.",
   shot="W", acts={"delphine": "facepalm", "augustin": "shrug"}, face={"delphine": WORRY, "augustin": WORRY}, after="boing"),
 L("That night they both went to the party store for more stock, and met in the same aisle, pretending not to see each other.",
   scene="party_store", shot="W", acts={"delphine": "cross", "augustin": "cross"}, face={"delphine": CROSS, "augustin": CROSS}),
 L("Delphine bought the pointiest hats in the shop. Augustin bought the loudest horns. Both paid full price. It hurt.",
   shot="TWO", who=["delphine", "augustin"], props={"delphine": "party_hat", "augustin": "noisemaker"}, face={"delphine": SMUG, "augustin": SMUG}, after="rimshot"),
 L("The confetti cannon kept puffing confetti right between them. Neither of them blinked.",
   shot="W", face={"delphine": CROSS, "augustin": CROSS}, jump=["delphine", "augustin"]),
 L("New Year's Eve Eve. The pier was packed, and nobody was buying. Everybody was waiting for a show.",
   scene="pier_dusk", shot="W", face={"delphine": SHOCK, "augustin": SHOCK}),
 L("So Delphine danced to sell hats, and Augustin danced to sell horns, each one trying to out-dance the other.",
   shot="W", acts={"delphine": "arms_up", "augustin": "arms_up"}, face={"delphine": SMUG, "augustin": SMUG}),
 L("The crowd went wild. Not for the hats. Not for the horns. For the dance-off.",
   shot="W", at={"delphine": 40, "augustin": 1040}, face={"delphine": HAPPY, "augustin": HAPPY}, dance=14),
 L("Somewhere in the middle, they did the exact same move at the exact same time, and the whole pier begged for more.",
   shot="W", at={"delphine": 40, "augustin": 1040}, acts={"delphine": "arms_up", "augustin": "arms_up"}, face={"delphine": SHOCK, "augustin": SHOCK}, jump=["delphine", "augustin"], after="ding"),
 L("Now everybody wanted a hat and a horn, from the two dancers. Together.",
   shot="TWO", who=["delphine", "augustin"], props={"delphine": "party_hat", "augustin": "noisemaker"}, face={"delphine": SHOCK, "augustin": HAPPY}),
 L("Delphine looked at her cart. Then at his. Then, very slowly, she started pushing.",
   shot="delphine", acts={"delphine": "think"}, face={"delphine": WORRY}),
 L("On New Year's Eve, there was one big cart on the pier, two owners, and a crowd cheering for both of them.",
   scene="pier_night", shot="W", at={"delphine": -60, "augustin": 1140}, acts={"delphine": "wave", "augustin": "wave"}, face={"delphine": HAPPY, "augustin": HAPPY}),
 L("They sold out by nine. Every hat, every horn, and nobody asked for a discount.",
   scene="pier_night_sold", shot="W", at={"delphine": -60, "augustin": 1140}, acts={"delphine": "arms_up", "augustin": "arms_up"}, face={"delphine": HAPPY, "augustin": HAPPY}, after="ding"),
 L("Then Delphine counted. Augustin had sold one more than she had. The price war is over. The dance war starts in January.",
   shot="W", at={"delphine": -60, "augustin": 1140}, acts={"delphine": "hips"}, face={"delphine": CROSS, "augustin": SMUG}, after="rimshot"),
]
vid = base("bem018", 9040, "video", "The Pier Price War", "pier_day", 130, "mtr028", 30, 122,
  "competition (win every customer, beat the rival) vs cooperation (there's enough pier for everybody)",
  "The cart next to mine started a price war. Four days later we were business partners 🎉",
  "Delphine sells party hats, Augustin sells party horns, and their carts share one pier four days before New Year's Eve. A price war takes them down to a dollar a hat. A dance-off changes the plan.\n"
  "Moral: fight your rival and you split the pier. Dance with your rival and you sell out the pier.\n"
  "Music: \"Ochre Riverbend\" by Sahel Bloom (Mirage Tropical Records)\n\n#memes #comedy #cartoon #smallbusiness #newyearseve",
  ["memes", "funny cartoon", "price war", "small business", "competition", "new years eve", "side hustle", "animation"],
  [delphine, augustin], V)

# ---------------- Short 1: the tip (generosity vs thrift) ----------------
juniper = {"id": "juniper", "name": "Juniper", "kind": "human", "color": "#c68642", "hair": {"style": "long", "color": "#ff7043"},
           "top": {"color": "#b39ddb", "pattern": "dots", "pattern_color": "#fff59d"}, "bottom": "#37474f", "accessories": ["glasses:#e91e63"]}
hector = {"id": "hector", "name": "Hector", "kind": "human", "color": "#e0ac69", "hair": {"style": "spiky", "color": "#4e342e"},
          "top": {"color": "#263238", "pattern": "stripes", "pattern_color": "#90caf9"}, "bottom": "#5d4037", "accessories": ["beanie:#43a047"]}
S1 = [
 L("Juniper tips thirty percent on everything. If it smiles at her, it gets a tip.",
   scene="smoothie_bar", cast=["juniper", "hector"], shot="W", acts={"juniper": "arms_up"}, face={"juniper": HAPPY, "hector": SHOCK}, after="ding"),
 L("Her friend Hector tips for service. No service, no tip. Hector has never once been accused of overtipping. Or tipping.",
   shot="hector", acts={"hector": "cross"}, face={"hector": CROSS}, after="rimshot"),
 L("At the smoothie bar, the screen spun round and offered three big buttons. Hector stared it down like a poker player.",
   shot="W", face={"hector": CROSS, "juniper": HAPPY}),
 L("Juniper had already pressed the big red generous one.",
   shot="juniper", acts={"juniper": "point"}, face={"juniper": HAPPY}, jump=["juniper"], after="boing"),
 L("Juniper tips to be nice. Hector tips for results. So far, nobody had given him any.",
   shot="TWO", who=["juniper", "hector"], acts={"juniper": "shrug", "hector": "think"}, face={"juniper": HAPPY, "hector": CROSS}),
 L("So Hector took her where there is nobody to tip: the self-serve froyo bar. You pour it, you top it, you weigh it.",
   scene="froyo_bar", shot="W", acts={"hector": "hips"}, face={"hector": SMUG, "juniper": SHOCK}),
 L("Juniper tipped the machine anyway.",
   shot="juniper", props={"juniper": "phone"}, face={"juniper": HAPPY}, after="rimshot"),
 L("The machine lit up, played a little tune, and poured in time while Juniper danced.",
   shot="W", face={"juniper": HAPPY, "hector": SHOCK}, dance=10),
 L("Her cup came back with a tower on it.",
   shot="W", at={"juniper": 290, "hector": 910}, props={"juniper": "froyo_tower"}, face={"juniper": SMUG}, after="ding"),
 L("Hector had paid four dollars for a small cup. Juniper paid six for a skyscraper. Hector did the math. The math did not help.",
   shot="TWO", who=["juniper", "hector"], at={"juniper": 290, "hector": 910}, props={"hector": "froyo", "juniper": "froyo_tower"}, face={"hector": WORRY, "juniper": HAPPY}),
 L("So, for the first time in his life, Hector tipped. Three whole dollars.",
   shot="hector", props={"hector": "cash"}, face={"hector": SMUG}),
 L("The machine gave him exactly one sprinkle. It knows an investment when it sees one.",
   shot="TWO", who=["juniper", "hector"], props={"hector": "froyo_one"}, acts={"juniper": "facepalm"}, face={"hector": SHOCK}, after="rimshot"),
]
s1 = base("bem018_s", 9039, "short", "The Tip", "smoothie_bar", 81, "mtr027", 30, 136,
  "generosity (tip everyone, it's just being a nice human) vs thrift (a tip is a thank-you for service)",
  "My friend tips 30% on everything. She even tipped the self-serve froyo machine 🍦 #shorts",
  "Juniper tips thirty percent on everything. Hector only tips for service, so he takes her to the one place with nobody to tip: the self-serve froyo bar.\n"
  "Moral: tip because you're kind, not because you're counting. The machine can tell.\n"
  "Music: \"Saffron Updraft\" by Seraphine Tide (Mirage Tropical Records)\n\n#memes #comedy #cartoon #tipping #shorts",
  ["memes", "funny cartoon", "tipping", "froyo", "friends", "money", "animation", "shorts"],
  [juniper, hector], S1)

# ---------------- Short 2: the thank-you card (effort vs efficiency) ----------------
ozzie = {"id": "ozzie", "name": "Ozzie", "kind": "human", "color": "#8d5524", "hair": {"style": "spiky", "color": "#1a1a1a"},
         "top": {"color": "#c62828", "pattern": "stripes", "pattern_color": "#fff59d"}, "bottom": "#37474f", "accessories": ["headphones:#7e57c2"]}
bern = {"id": "bern", "name": "Bernadette", "kind": "human", "color": "#8d5524", "hair": {"style": "bun", "color": "#5d4037"},
        "top": {"color": "#00897b", "pattern": "stripes", "pattern_color": "#e0f2f1"}, "bottom": "#4e342e", "accessories": ["glasses:#d84315"]}
wren = {"id": "wren", "name": "Grandma Lucille", "kind": "human", "color": "#8d5524", "hair": {"style": "curly", "color": "#eeeeee"},
        "top": {"color": "#f48fb1", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#6a1b9a", "accessories": ["glasses:#7b1fa2", "scarf:#ffd54f"]}
waffles = {"id": "waffles", "name": "Waffles", "kind": "animal", "color": "#ffa726", "eye": "happy", "scale": 0.7, "ears": "cat", "inner": "#ffccbc"}
S2 = [
 L("Grandma knitted Ozzie this sweater for Christmas. Ozzie said thank you the modern way. A thumbs-up, in under a second.",
   scene="card_table", cast=["ozzie", "bern"], shot="W", props={"ozzie": "phone"}, face={"ozzie": HAPPY, "bern": SHOCK}, after="ding"),
 L("His mom saw it and sat him down at the kitchen table. In this house, a thank-you is written by hand.",
   shot="bern", acts={"bern": "point"}, face={"bern": CROSS}),
 L("Mom believes a thank-you should take effort. Ozzie believes a thank-you should just arrive.",
   shot="TWO", who=["ozzie", "bern"], acts={"ozzie": "shrug", "bern": "cross"}, face={"ozzie": WORRY, "bern": CROSS}),
 L("Three hours. Four drafts. One very sore hand. Ozzie's hand had not worked this hard since his last group chat argument.",
   shot="W", acts={"ozzie": "facepalm"}, face={"ozzie": WORRY, "bern": SMUG}, after="boing"),
 L("Then they walked it through the snow to the mailbox, because Mom wanted to see it go in.",
   scene="mailbox_corner", shot="W", props={"ozzie": "envelope"}, face={"ozzie": HAPPY, "bern": HAPPY}),
 L("Ozzie mailed it and did a victory dance, like a man who had just run a marathon with a pen.",
   shot="W", face={"ozzie": HAPPY, "bern": HAPPY}, dance=10),
 L("Five days later, it reached Grandma Lucille. Waffles the cat inspected it first.",
   scene="gran_flat", cast=["wren", "waffles"], shot="W", props={"wren": "envelope"}, face={"wren": SHOCK}),
 L("She read it twice, cried a little, and hugged it like a grandchild.",
   shot="W", props={"wren": "card"}, face={"wren": TEARS}, after="ding"),
 L("Then she took a photo of it and sent it to the family group chat.",
   shot="W", props={"wren": "phone_hearts"}, face={"wren": SMUG}),
 L("Ozzie's card got forty hearts in an hour. His thumbs-up never got one.",
   scene="card_table", cast=["ozzie", "bern"], shot="W", props={"ozzie": "phone_hearts"}, face={"ozzie": SHOCK, "bern": SMUG}, after="rimshot"),
 L("Mom says it proves a card still matters. Ozzie says it proves the group chat does.",
   shot="TWO", who=["ozzie", "bern"], acts={"bern": "hips", "ozzie": "shrug"}, face={"bern": SMUG, "ozzie": SMUG}, after="ding"),
]
s2 = base("bem018_s2", 9041, "short", "The Thank-You Card", "card_table", 77, "mtr029", 30, 117,
  "effort (a thank-you should take effort, by hand) vs efficiency (a thank-you should just arrive)",
  "Mom made me hand-write a thank-you card. Grandma put it in the group chat ✉️ #shorts",
  "Ozzie thanked Grandma for her sweater with a thumbs-up. His mom sat him down to write a real card by hand. Then Grandma Lucille got her phone out.\n"
  "Moral: a thank-you that takes effort gets noticed, one way or another.\n"
  "Music: \"Cobalt Carousel\" by Disco Lantern Club (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
  ["memes", "funny cartoon", "thank you card", "grandma", "mom", "family group chat", "christmas", "animation", "shorts"],
  [ozzie, bern, wren, waffles], S2)
for name, d in (("bem018", vid), ("bem018_s", s1), ("bem018_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
