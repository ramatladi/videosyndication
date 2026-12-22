"""Writes today's three Best Earthly Memes specs (22 Dec 2026)."""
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

# ---------------- video: the poach (loyalty vs ambition) ----------------
rosie = {"id": "rosie", "name": "Rosie", "kind": "human", "color": "#c68642", "hair": {"style": "bun", "color": "#4e2a1a"},
         "top": {"color": "#f48fb1", "pattern": "apron", "pattern_color": "#ffffff"}, "bottom": "#37474f", "accessories": ["bow:#e53935"]}
basil = {"id": "basil", "name": "Basil", "kind": "human", "color": "#e0ac69", "hair": {"style": "bald", "color": "#eeeeee"},
         "top": {"color": "#fafafa", "pattern": "apron", "pattern_color": "#8d6e63"}, "bottom": "#5d4037", "accessories": ["chef_hat", "mustache:#eeeeee", "glasses:#5d4037"]}
lance = {"id": "lance", "name": "Lance", "kind": "human", "color": "#ffdbac", "hair": {"style": "short", "color": "#1a1a1a"},
         "top": {"color": "#c9a227", "pattern": "suit", "pattern_color": "#fff3c4"}, "bottom": "#c9a227", "accessories": ["tie:#212121", "mustache:#1a1a1a"], "shoes": "#c9a227"}
V = [
 L("A fancy hotel just offered Rosie triple pay, to steal her from the tiniest bakery in town.",
   scene="bakery", cast=["rosie", "basil"], shot="W", face={"rosie": SHOCK, "basil": HAPPY}, after="ding"),
 L("The bakery has one oven, two chairs, and Basil, who taught Rosie everything. Including how to whisper to bread.",
   shot="basil", props={"basil": "cookies"}, face={"basil": HAPPY}),
 L("The offer came from Lance, manager of the Grand Hotel. Gold suit. Gold watch. Somehow, gold shoes.",
   cast=["rosie", "basil", "lance"], shot="lance", acts={"lance": "hips"}, face={"lance": SMUG}, after="ding"),
 L("Lance said, come bake our famous Christmas cake. Triple pay. Your own oven. Forty of them, actually.",
   shot="TWO", who=["rosie", "lance"], props={"lance": "cash"}, face={"rosie": SHOCK, "lance": SMUG}),
 L("Rosie believes in loyalty: you stay with the people who taught you. Lance believes loyalty is just a salary nobody has negotiated yet.",
   shot="TWO", who=["rosie", "lance"], acts={"rosie": "cross"}, face={"rosie": CROSS, "lance": SMUG}, after="rimshot"),
 L("And Basil, the one man who should have begged her to stay, said, go. Chase it. Then he looked at his order book, and smiled a little too much.",
   shot="basil", acts={"basil": "point"}, face={"basil": HAPPY}),
 L("So Rosie went, just to look. The Grand Hotel has a chandelier bigger than her entire bakery.",
   scene="hotel_lobby", cast=["rosie", "lance"], shot="W", face={"rosie": SHOCK, "lance": SMUG}, jump=["rosie"], after="boing"),
 L("Lance gave her the tour. The doorman has a doorman. The pillows have their own pillows.",
   shot="lance", acts={"lance": "wave"}, face={"lance": SMUG}, after="rimshot"),
 L("Then the kitchen. Forty ovens, a hundred pans, and not one person who whispers to bread.",
   scene="hotel_kitchen", shot="W", face={"rosie": WORRY, "lance": SMUG}),
 L("Lance said, the famous cake, please. Exactly like last year. Guests fly in from all over for it.",
   shot="TWO", who=["rosie", "lance"], acts={"lance": "point", "rosie": "think"}, face={"lance": SMUG}),
 L("Rosie went to the big fridge to find butter, and froze. Stacked to the ceiling: white cake boxes. Every one with a little loaf and a red star.",
   scene="hotel_kitchen_boxes", shot="W", face={"rosie": SHOCK, "lance": WORRY}, jump=["rosie"], after="boing"),
 L("Basil's star. For thirty years, Basil had baked them at four in the morning, before Rosie got in. Lance just put them on a silver plate.",
   shot="TWO", who=["rosie", "lance"], props={"rosie": "cake_box"}, face={"rosie": CROSS, "lance": WORRY}, after="rimshot"),
 L("Lance hadn't come for a baker. He'd come to stop paying for cake.",
   shot="lance", acts={"lance": "facepalm"}, face={"lance": WORRY}),
 L("Rosie ran all the way back and told Basil everything. Basil didn't look surprised at all.",
   scene="bakery", cast=["rosie", "basil"], shot="TWO", who=["rosie", "basil"], acts={"rosie": "point"}, face={"basil": SMUG, "rosie": CROSS}),
 L("When Lance came for this year's three hundred cakes, Basil and Rosie had a new price for him. Triple.",
   scene="bakery_boxes", cast=["rosie", "basil", "lance"], shot="W", face={"rosie": SMUG, "basil": SMUG, "lance": SHOCK}, after="ding"),
 L("Lance paid. And that night the tiny bakery danced until midnight. Even Lance danced. Gold shoes and all.",
   shot="W", acts={"rosie": "arms_up", "basil": "arms_up"}, face={"rosie": HAPPY, "basil": HAPPY, "lance": HAPPY}, dance=15),
 L("Rosie kept her job. Basil fixed his roof. And the Grand Hotel still serves the famous cake, on a silver plate.",
   cast=["rosie", "basil"], shot="TWO", who=["rosie", "basil"], props={"rosie": "cake_box"}, face={"rosie": HAPPY, "basil": HAPPY}),
 L("Lance tried to steal the baker. Now he can't even afford the cake.",
   shot="W", acts={"rosie": "wave", "basil": "wave"}, face={"rosie": SMUG, "basil": HAPPY}),
]
vid = base("bem013", 9027, "video", "The Poach", "bakery", 155, "mtr029", 30, 117,
  "loyalty (stay with the people who taught you) vs ambition (chase the bigger offer; loyalty is a salary nobody has negotiated yet)",
  "A fancy hotel offered my baker friend triple pay. Then she opened their fridge ⭐",
  "Rosie bakes at the tiniest bakery in town. The Grand Hotel offers her triple pay to bake its famous Christmas cake. Then she opens the hotel's fridge.\n"
  "Moral: Lance tried to steal the baker. Now he can't even afford the cake.\n"
  "Music: \"Cobalt Carousel\" by Disco Lantern Club (Mirage Tropical Records)\n\n#memes #comedy #cartoon #work #bakery",
  ["memes", "funny cartoon", "bakery", "job offer", "loyalty", "work", "animation"],
  [rosie, basil, lance], V)
# ---------------- Short 1: the casserole (tradition vs something new) ----------------
lou = {"id": "lou", "name": "Grandpa Lou", "kind": "human", "color": "#8d5524", "hair": {"style": "short", "color": "#e0e0e0"},
       "top": {"color": "#c62828", "pattern": "stripes", "pattern_color": "#ffffff"}, "bottom": "#5d4037", "accessories": ["cap:#2e7d32", "glasses:#212121", "mustache:#eeeeee"]}
kofi = {"id": "kofi", "name": "Kofi", "kind": "human", "color": "#8d5524", "hair": {"style": "spiky", "color": "#1a1a1a"},
        "top": {"color": "#26a69a", "pattern": "jersey"}, "bottom": "#263238", "accessories": ["glasses:#e53935"], "scale": 0.92}
lou85 = {"id": "lou85", "name": "Young Lou", "kind": "human", "color": "#8d5524", "hair": {"style": "short", "color": "#1a1a1a"},
         "top": {"color": "#ff7043", "pattern": "stripes", "pattern_color": "#fff3e0"}, "bottom": "#1565c0", "accessories": ["cap:#2e7d32", "mustache:#1a1a1a"]}
pop = {"id": "pop", "name": "Pop Wallace", "kind": "human", "color": "#8d5524", "hair": {"style": "bald", "color": "#ffffff"},
       "top": {"color": "#6d4c41", "pattern": "suit", "pattern_color": "#d7ccc8"}, "bottom": "#3e2723", "accessories": ["beard:#f5f5f5", "glasses:#5d4037", "tie:#827717"]}
S1 = [
 L("Grandpa Lou has made the same casserole every Christmas since 1985. It is beige. It has always been beige.",
   scene="xmas_kitchen", cast=["lou", "kofi"], shot="W", props={"lou": "casserole"}, face={"lou": HAPPY, "kofi": WORRY}, after="ding"),
 L("His grandson Kofi watches cooking videos. This year, Kofi made foam. Mushroom foam. It wobbles.",
   shot="kofi", props={"kofi": "foam"}, face={"kofi": SMUG}),
 L("Grandpa said, if it isn't broken, don't foam it. Kofi said, food can be new. Grandpa said, food can also be eaten.",
   shot="TWO", who=["lou", "kofi"], acts={"lou": "cross"}, face={"lou": CROSS, "kofi": SMUG}, after="rimshot"),
 L("Then Kofi said it. Nobody likes the casserole, Grandpa. They eat it because it's tradition.",
   shot="TWO", who=["lou", "kofi"], acts={"kofi": "point"}, face={"lou": SHOCK, "kofi": SMUG}, jump=["lou"], after="boing"),
 L("So: a cook-off. Grandpa stirred to the radio. Kofi whisked to the radio. Neither would stop dancing first.",
   shot="W", acts={"lou": "arms_up", "kofi": "arms_up"}, face={"lou": HAPPY, "kofi": HAPPY}, dance=10),
 L("To prove a point, Grandpa dug out his original recipe card, and remembered Christmas, 1985. Young Lou, same green cap, serving his brand new casserole.",
   scene="kitchen_1985", cast=["lou85", "pop"], shot="W", props={"lou85": "casserole"}, face={"lou85": HAPPY, "pop": WORRY}),
 L("His own grandpa took one bite and said, what is this new nonsense? Where is my roast?",
   shot="pop", acts={"pop": "cross"}, face={"pop": CROSS}, after="rimshot"),
 L("In 1985, the beige casserole was the wobbly foam.",
   scene="xmas_kitchen", cast=["lou", "kofi"], shot="lou", face={"lou": SHOCK}, after="boing"),
 L("So this year the table had both. Grandpa tried the foam. Kofi had seconds of the casserole.",
   shot="TWO", who=["lou", "kofi"], props={"lou": "foam", "kofi": "casserole"}, face={"lou": HAPPY, "kofi": HAPPY}, after="ding"),
 L("Every tradition starts out as somebody's weird new idea. Kofi's foam has forty Christmases to go.",
   shot="W", acts={"lou": "wave", "kofi": "wave"}, face={"lou": SMUG, "kofi": HAPPY}),
]
s1 = base("bem013_s", 9028, "short", "The Casserole", "xmas_kitchen", 88, "mtr027", 30, 136,
  "tradition (if it isn't broken, don't change it) vs something new (food can be new)",
  "Grandpa's made the same beige casserole since 1985. I brought foam 🍲 #shorts",
  "Grandpa Lou has made the same beige casserole every Christmas since 1985. His grandson Kofi brings mushroom foam. Then Grandpa finds his old recipe card.\n"
  "Moral: every tradition starts out as somebody's weird new idea.\n"
  "Music: \"Saffron Updraft\" by Seraphine Tide (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
  ["memes", "funny cartoon", "grandpa", "christmas dinner", "family", "cooking", "animation", "shorts"],
  [lou, kofi, lou85, pop], S1)
# ---------------- Short 2: the rental (looking successful vs being useful) ----------------
jaylen = {"id": "jaylen", "name": "Jaylen", "kind": "human", "color": "#f1c27d", "hair": {"style": "spiky", "color": "#f9a825"},
          "top": {"color": "#1565c0", "pattern": "suit", "pattern_color": "#e3f2fd"}, "bottom": "#0d47a1", "accessories": ["sunglasses:#111111", "tie:#e53935"]}
ama = {"id": "ama", "name": "Ama", "kind": "human", "color": "#a0522d", "hair": {"style": "ponytail", "color": "#1a1a1a"},
       "top": {"color": "#ff7043", "pattern": "hoodie"}, "bottom": "#37474f", "accessories": ["glasses:#7b1fa2", "scarf:#7b1fa2"]}
S2 = [
 L("Jaylen rented a shiny sports car for one night, just to drive to Grandma's party.",
   scene="car_lot", cast=["jaylen"], shot="W", props={"jaylen": "car_key"}, face={"jaylen": SMUG}, after="ding"),
 L("Because his cousin Ama is doing very well, and Jaylen refuses to be the cousin who isn't.",
   shot="jaylen", acts={"jaylen": "hips"}, face={"jaylen": SMUG}),
 L("Rental rules: no snacks, no snow, no scratches. Jaylen signed with a flourish. The pen was also rented.",
   shot="jaylen", props={"jaylen": "papers"}, face={"jaylen": SMUG}, after="rimshot"),
 L("At Grandma's, Ama pulled up in her fifteen-year-old hatchback. Green, with one blue door.",
   scene="grandma_drive", cast=["jaylen", "ama"], shot="W", face={"jaylen": SMUG, "ama": HAPPY}),
 L("Ama says a car is a box that carries groceries. Jaylen says a car is a personality.",
   shot="TWO", who=["jaylen", "ama"], acts={"ama": "shrug"}, face={"ama": HAPPY, "jaylen": SMUG}, after="rimshot"),
 L("Jaylen never went inside. He guarded the car all night, polishing off snowflakes one by one.",
   shot="jaylen", props={"jaylen": "sponge"}, face={"jaylen": WORRY}, after="boing"),
 L("When Grandma put the music on, Ama danced in the snow. Jaylen danced too. Never more than one step from the car.",
   shot="W", acts={"ama": "arms_up"}, face={"jaylen": HAPPY, "ama": HAPPY}, dance=10),
 L("By nine o'clock, he had sold three uncles on a car he didn't even own.",
   shot="TWO", who=["jaylen", "ama"], acts={"ama": "think"}, face={"jaylen": SMUG, "ama": {"eye": "happy", "brows": "raised", "mouth": "flat"}}),
 L("Ama sells sensible hatchbacks. She hired him on the spot. Anyone who makes a rental look like a lifestyle can make a hatchback look like a yacht.",
   shot="TWO", who=["jaylen", "ama"], acts={"ama": "point"}, face={"jaylen": SHOCK, "ama": SMUG}, jump=["jaylen"], after="ding"),
 L("Jaylen rented success for one night. Ama gave him a business card, and a car with one blue door.",
   shot="W", acts={"ama": "wave"}, face={"jaylen": HAPPY, "ama": SMUG}),
]
s2 = base("bem013_s2", 9029, "short", "The Rental", "car_lot", 80, "mtr028", 30, 122,
  "looking successful (rent the image, a car is a personality) vs being practical (a car is a box that carries groceries)",
  "Rented a sports car for Grandma's party. My cousin pulled up with one blue door 🚗 #shorts",
  "Jaylen rents a shiny sports car for one night to impress the family. His cousin Ama pulls up in a hatchback with one blue door. Then she makes him an offer.\n"
  "Moral: Jaylen rented success for one night; Ama sells cars that carry groceries.\n"
  "Music: \"Ochre Riverbend\" by Sahel Bloom (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
  ["memes", "funny cartoon", "cousins", "family party", "cars", "success", "animation", "shorts"],
  [jaylen, ama], S2)
for name, d in (("bem013", vid), ("bem013_s", s1), ("bem013_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
