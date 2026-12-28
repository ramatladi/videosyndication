"""Writes today's three Best Earthly Memes specs (28 Dec 2026)."""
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

# ---------------- Video: work from home vs the office (comfort and focus vs togetherness) ----------------
desmond = {"id": "desmond", "name": "Desmond", "kind": "human", "color": "#8d5524", "hair": {"style": "short", "color": "#1a1a1a"},
           "top": {"color": "#7986cb", "pattern": "hoodie"}, "bottom": "#37474f", "accessories": ["beard:#1a1a1a"]}
harriet = {"id": "harriet", "name": "Harriet", "kind": "human", "color": "#ffdbac", "hair": {"style": "curly", "color": "#ff8f00"},
           "top": {"color": "#ec407a", "pattern": "stripes", "pattern_color": "#fff59d"}, "bottom": "#4e342e", "accessories": ["scarf:#26a69a", "glasses:#6a1b9a"]}
pruitt = {"id": "pruitt", "name": "Ms. Pruitt", "kind": "human", "color": "#f1c27d", "hair": {"style": "bun", "color": "#9e9e9e"},
          "top": {"color": "#263238", "pattern": "suit", "pattern_color": "#ffb300"}, "bottom": "#263238", "accessories": ["glasses:#c62828"]}
pancake = {"id": "pancake", "name": "Mittens", "kind": "animal", "color": "#9e9e9e", "eye": "happy", "scale": 0.7, "ears": "cat", "inner": "#f8bbd0"}
V = [
 L("Desmond has worked from home for four years. His whole commute is eleven steps, with a coffee stop at step six.",
   scene="wfh_flat", cast=["desmond", "pancake"], shot="W", acts={"desmond": "point"}, face={"desmond": SMUG}, after="ding"),
 L("He has a cat for a coworker, a hoodie for a uniform, and the best coffee in the city.",
   shot="desmond", props={"desmond": "mug"}, face={"desmond": HAPPY}),
 L("Across town, Harriet loves the office. She knows every birthday, every plant, and which button on the coffee machine actually works.",
   scene="rto_office", cast=["harriet", "pruitt"], shot="W", acts={"harriet": "arms_up"}, face={"harriet": HAPPY, "pruitt": SMUG}),
 L("Then the boss, Ms. Pruitt, made an announcement. Starting Monday, everybody works in the office.",
   shot="pruitt", props={"pruitt": "papers"}, face={"pruitt": SMUG}, after="boing"),
 L("Monday. Desmond put on real trousers for the first time since spring, and walked into the office.",
   cast=["desmond", "harriet"], shot="W", face={"desmond": WORRY, "harriet": HAPPY}, acts={"harriet": "wave"}),
 L("Desmond believes work is something you do, not somewhere you go. Harriet believes work is wherever your people are.",
   shot="TWO", who=["desmond", "harriet"], acts={"desmond": "cross", "harriet": "arms_up"}, face={"desmond": CROSS, "harriet": HAPPY}),
 L("The office coffee machine made a noise like a sad goose, and gave him a cup of hot brown water.",
   shot="desmond", props={"desmond": "mug"}, face={"desmond": SHOCK}, after="rimshot"),
 L("The heating was broken too. Harriet wrapped up in her thickest scarf and called it cozy.",
   shot="harriet", face={"harriet": HAPPY}, acts={"harriet": "hips"}),
 L("By Wednesday, Desmond had a plan. He showed Ms. Pruitt a chart proving he got twice as much done at home.",
   cast=["desmond", "pruitt"], shot="W", props={"desmond": "papers"}, acts={"pruitt": "think"}, face={"desmond": SMUG, "pruitt": SHOCK}),
 L("Ms. Pruitt read it twice. Fine. Desmond could work from home.",
   shot="pruitt", acts={"pruitt": "shrug"}, face={"pruitt": WORRY}),
 L("Desmond walked home like a man who had just won the lottery.",
   scene="wfh_flat", cast=["desmond", "pancake"], shot="W", jump=["desmond"], face={"desmond": HAPPY}, after="ding"),
 L("Friday morning. Coffee on, cat on the rug, not a sound. Perfect. Then the doorbell rang.",
   shot="W", props={"desmond": "mug"}, face={"desmond": SHOCK, "pancake": SHOCK}, after="boing"),
 L("It was Harriet. And behind Harriet, the whole office.",
   scene="wfh_flat_full", cast=["desmond", "harriet"], shot="W", acts={"harriet": "wave"}, face={"desmond": SHOCK, "harriet": HAPPY}),
 L("The office heating was still broken, and Harriet had told everybody about his coffee.",
   shot="harriet", props={"harriet": "mug"}, face={"harriet": SMUG}),
 L("Ms. Pruitt said it was only for one day. She was already on her second cup.",
   cast=["desmond", "pruitt"], shot="W", props={"pruitt": "mug"}, acts={"desmond": "facepalm"}, face={"pruitt": HAPPY, "desmond": WORRY}, after="rimshot"),
 L("At four o'clock Harriet put on some music, and Friday at Desmond's turned into the best office party the company ever had.",
   cast=["desmond", "harriet"], shot="W", at={"desmond": 40, "harriet": 1040}, face={"desmond": HAPPY, "harriet": HAPPY}, dance=14),
 L("Desmond still works from home. So does everybody else. Every Friday. At his place.",
   shot="TWO", who=["desmond", "harriet"], acts={"desmond": "shrug", "harriet": "arms_up"}, face={"desmond": WORRY, "harriet": HAPPY}),
 L("Desmond fought for four years to keep the office out of his home. He should have bought worse coffee.",
   cast=["desmond", "pancake"], shot="W", props={"desmond": "mug"}, face={"desmond": SMUG}, after="rimshot"),
]
vid = base("bem019", 9042, "video", "Work From Home", "wfh_flat", 135, "mtr013", 30, 120,
  "comfort and focus (work is something you do, not somewhere you go) vs togetherness (work is wherever your people are)",
  "My coworker won the right to work from home. On Friday the whole office came over ☕",
  "Desmond has worked from home for four years, with a cat, a hoodie and the best coffee in the city. Harriet loves the office. Then the boss calls everybody back in.\n"
  "Moral: work wherever you work best. Your people will find you anyway.\n"
  "Music: \"Sunbird Valley\" by Aurelle Vane (Mirage Tropical Records)\n\n#memes #comedy #cartoon #workfromhome #office",
  ["memes", "funny cartoon", "work from home", "return to office", "office", "coworkers", "coffee", "animation"],
  [desmond, harriet, pruitt, pancake], V)

# ---------------- Short 1: the 2,000-piece puzzle (never quit vs quit while you're happy) ----------------
rupert = {"id": "rupert", "name": "Aunt Winifred", "kind": "human", "color": "#f1c27d", "hair": {"style": "long", "color": "#eceff1"},
          "top": {"color": "#6a1b9a", "pattern": "suit", "pattern_color": "#ffd54f"}, "bottom": "#37474f", "accessories": ["glasses:#00897b", "scarf:#ffd54f"]}
marlow = {"id": "marlow", "name": "Jasper", "kind": "human", "color": "#c68642", "hair": {"style": "curly", "color": "#fdd835"},
          "top": {"color": "#ff7043", "pattern": "hoodie"}, "bottom": "#283593", "accessories": ["cap:#1e88e5"]}
noodle = {"id": "noodle", "name": "Noodle", "kind": "animal", "color": "#f5f5f5", "eye": "happy", "scale": 0.72, "ears": "dog", "inner": "#bcaaa4"}
S1 = [
 L("Aunt Winifred opened a two-thousand-piece puzzle the day after Christmas. Nobody leaves until it's finished.",
   scene="puzzle_den", cast=["rupert", "marlow"], shot="W", acts={"rupert": "point"}, face={"rupert": CROSS, "marlow": SHOCK}, after="ding"),
 L("Winifred never quits. She once finished a crossword at her own wedding.",
   shot="rupert", face={"rupert": SMUG}, after="rimshot"),
 L("Her nephew Jasper believes in quitting while you're happy. After forty minutes and three edge pieces, he was very happy.",
   shot="marlow", acts={"marlow": "arms_up"}, face={"marlow": HAPPY}),
 L("So Jasper went outside to build a snowman. Winifred called it giving up. Jasper called it fresh air.",
   scene="snowman_yard", cast=["marlow", "noodle"], shot="W", acts={"marlow": "wave"}, face={"marlow": HAPPY}),
 L("Winifred didn't move for two days. She ate at the puzzle. She slept at the puzzle.",
   scene="puzzle_den_night", cast=["rupert", "noodle"], shot="W", acts={"rupert": "think"}, face={"rupert": WORRY}),
 L("At three in the morning on day three, it was finished. All except one piece.",
   shot="W", acts={"rupert": "arms_up"}, face={"rupert": SHOCK, "noodle": SHOCK}, after="boing"),
 L("She searched the rug. She searched the rug again. She searched the dog.",
   shot="W", jump=["noodle"], acts={"rupert": "shrug"}, face={"rupert": WORRY, "noodle": SHOCK}),
 L("Then Jasper came in, and asked her to come and see his snowman.",
   cast=["rupert", "marlow"], shot="W", acts={"marlow": "point"}, face={"marlow": SMUG, "rupert": WORRY}),
 L("It had a carrot nose, a big smile, and one very familiar left eye.",
   scene="snowman_yard_night", shot="W", at={"rupert": 150, "marlow": 930}, face={"rupert": SHOCK, "marlow": HAPPY}, after="ding"),
 L("It had fallen into Jasper's hood on day one.",
   shot="marlow", acts={"marlow": "shrug"}, face={"marlow": SMUG}, after="rimshot"),
 L("Winifred danced around that snowman until she couldn't feel her feet. Partly joy. Mostly the cold.",
   shot="W", at={"rupert": 100, "marlow": 980}, face={"rupert": HAPPY, "marlow": HAPPY}, dance=10),
 L("Winifred finished the puzzle at sunrise. The last piece had spent three days outside, having the time of its life.",
   scene="snowman_yard_dawn", shot="W", at={"rupert": 150, "marlow": 930}, face={"rupert": SMUG, "marlow": HAPPY}, after="rimshot"),
]
s1 = base("bem019_s", 9043, "short", "The Last Piece", "puzzle_den", 80, "mtr012", 30, 122,
  "persistence (never quit until it's finished) vs balance (quit while you're happy)",
  "My aunt spent 3 days on a puzzle. The last piece was my snowman's eye ⛄ #shorts",
  "Aunt Winifred never quits, so nobody leaves until her two-thousand-piece puzzle is done. Her nephew Jasper quits while he's happy and goes outside to build a snowman.\n"
  "Moral: never quitting gets the puzzle done. Quitting while you're happy gets the fun, and sometimes the last piece.\n"
  "Music: \"Lantern Coast\" by Saltglass Society (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
  ["memes", "funny cartoon", "jigsaw puzzle", "aunt", "snowman", "holidays", "family", "animation", "shorts"],
  [rupert, marlow, noodle], S1)

# ---------------- Short 2: the proposal (the grand gesture vs the simple moment) ----------------
lionel = {"id": "lionel", "name": "Lionel", "kind": "human", "color": "#ffdbac", "hair": {"style": "spiky", "color": "#8d6e63"},
          "top": {"color": "#1565c0", "pattern": "suit", "pattern_color": "#e53935"}, "bottom": "#212121", "accessories": ["tie:#e53935"]}
bree = {"id": "bree", "name": "Bree", "kind": "human", "color": "#8d5524", "hair": {"style": "afro", "color": "#4e342e"},
        "top": {"color": "#81c784", "pattern": "dots", "pattern_color": "#ffffff"}, "bottom": "#5d4037", "accessories": ["bow:#ffd740"]}
S2 = [
 L("Lionel spent three months and three thousand dollars planning to propose at midnight on New Year's Eve.",
   scene="fold_flat", cast=["lionel", "bree"], shot="W", face={"lionel": SMUG, "bree": HAPPY}, after="ding"),
 L("He'd planned every second, and practiced kneeling on four different surfaces.",
   shot="lionel", props={"lionel": "papers"}, face={"lionel": SMUG}),
 L("His girlfriend Bree believes love doesn't need an audience, or a budget. Her idea of romance is folding laundry together.",
   shot="bree", props={"bree": "socks"}, face={"bree": HAPPY}),
 L("On December thirtieth, Lionel was rehearsing his speech under his breath. He had folded the same sock nine times.",
   shot="TWO", who=["lionel", "bree"], props={"lionel": "socks"}, acts={"bree": "think"}, face={"lionel": WORRY, "bree": SHOCK}),
 L("So Bree put down the laundry, and asked him to marry her.",
   shot="bree", face={"bree": SMUG}, acts={"bree": "arms_up"}, after="ding"),
 L("Lionel said yes. Then he panicked. None of it was refundable.",
   shot="lionel", acts={"lionel": "facepalm"}, face={"lionel": SHOCK}, after="rimshot"),
 L("So at midnight on New Year's Eve he did it all anyway: the boat, the violinist, the fireworks, the works.",
   scene="harbor_nye", shot="W", at={"lionel": 60, "bree": 1020}, acts={"lionel": "arms_up"}, face={"lionel": SMUG, "bree": SHOCK}),
 L("Bree said yes again. Louder this time.",
   shot="bree", face={"bree": TEARS}, jump=["bree"]),
 L("They danced on the dock until the fireworks ran out.",
   shot="W", at={"lionel": 40, "bree": 1040}, face={"lionel": HAPPY, "bree": HAPPY}, dance=10),
 L("Lionel paid three thousand dollars for the perfect yes. Bree still likes the first one better.",
   shot="TWO", who=["lionel", "bree"], acts={"bree": "hips", "lionel": "shrug"}, face={"bree": SMUG, "lionel": WORRY}, after="rimshot"),
]
s2 = base("bem019_s2", 9044, "short", "The Proposal", "fold_flat", 75, "mtr017", 30, 108,
  "the grand gesture (love deserves a big show) vs the simple moment (love doesn't need an audience or a budget)",
  "He planned a $3,000 New Year's Eve proposal. I asked him first, over laundry 💍 #shorts",
  "Lionel has spent three months planning the perfect New Year's Eve proposal: a boat, a violinist, fireworks. His girlfriend Bree thinks romance is folding laundry together.\n"
  "Moral: a big moment is lovely. The right moment is free.\n"
  "Music: \"Papaya Tidepool\" by Coco Meridian (Mirage Tropical Records)\n\n#memes #comedy #cartoon #proposal #shorts",
  ["memes", "funny cartoon", "proposal", "engagement", "new years eve", "couple", "relationships", "animation", "shorts"],
  [lionel, bree], S2)
for name, d in (("bem019", vid), ("bem019_s", s1), ("bem019_s2", s2)):
    assert len(d["youtube_title"]) <= 90, (name, len(d["youtube_title"]))
    json.dump(d, open(f"bem/specs/{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(d["youtube_title"]), len(d["lines"]))
