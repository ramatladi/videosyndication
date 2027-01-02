import json
nar = {"id": "nar", "name": "Narrator", "kind": "narrator", "voice": {"id": "am_michael", "pitch": 0, "tempo": 1.06}}
def H(i, name, skin, style, hc, top, pat, pc, bottom, acc, **kw):
    d = {"kind": "human", "id": i, "name": name, "color": skin, "hair": {"style": style, "color": hc},
         "top": {"color": top, "pattern": pat, "pattern_color": pc}, "bottom": bottom, "accessories": acc}
    d.update(kw); return d
def F(**k): return {c: (dict(zip(("eye","mouth"), v)) if isinstance(v, tuple) else v) for c, v in k.items()}
happy = {"eye": "happy", "mouth": "smile"}; flat = {"mouth": "flat"}; shock = {"eye": "big", "brows": "raised", "mouth": "flat"}
proud = {"eye": "happy", "brows": "raised", "mouth": "smile"}

# ------------------------------------------------ video bem024
flo = H("florian", "Florian", "#f1c27d", "short", "#212121", "#1565c0", "stripes", "#90caf9", "#263238", ["tie:#c62828"])
ann = H("annika", "Annika", "#8d5524", "ponytail", "#1a1a1a", "#ffb74d", "dots", "#6d4c41", "#4e342e", ["bow:#00897b"])
magn = H("magnolia", "Chef Magnolia", "#ffdbac", "bun", "#ff7043", "#ffffff", "apron", "#5e35b1", "#263238", ["chef_hat", "glasses:#263238"])
V = {"engine": "cast", "brand": "bem", "desk": False, "min_seconds": 45, "music": "file", "music_bed": 0.2, "fps": 25,
 "id": 9057, "slug": "bem024", "format": "video", "title": "The Tasting Menu", "scene": "tasting_room", "target_seconds": 118,
 "intro_seconds": 1.0, "outro_seconds": 2.8, "ident_seconds": 1.1, "outro_card_seconds": 2.0,
 "music_file": "out/mtr012.master.wav", "music_offset": 30, "music_bpm": 122,
 "dilemma": "experiences are worth every penny (pay for the memory) vs always get your money's worth (a dinner should fill you up)",
 "youtube_title": "My girlfriend booked a $300 anniversary dinner. Course one was a single pea 🍽️",
 "description": "Annika books a $300 tasting menu for their anniversary: experiences are worth every penny. Florian believes in getting his money's worth. Then the dishwasher walks out mid-dinner.\nMoral: the best experiences and the best value are sometimes found in the same place, usually by the sink.\nMusic: \"Lantern Coast\" by Saltglass Society (Mirage Tropical Records)\n\n#memes #comedy #cartoon #couples #anniversary",
 "tags": ["memes", "funny cartoon", "couples", "anniversary", "date night", "restaurant", "comedy"],
 "cast": [nar, flo, ann, magn]}
SP = {"florian": -60, "annika": 1140}
K3 = {"florian": -60, "magnolia": 540, "annika": 1140}
V["lines"] = [
 {"spk": "nar", "text": "Course one of Annika's three-hundred-dollar anniversary dinner arrived on a very large plate. It was a single pea.",
  "scene": "tasting_room", "cast": ["florian", "annika"], "shot": "W", "at": SP, "acts": {"florian": "point"}, "face": {"florian": shock, "annika": proud}, "after": "boing"},
 {"spk": "nar", "text": "Annika believes experiences are worth every penny. She had been saving up for this pea since March.",
  "shot": "annika", "at": SP, "acts": {"annika": "arms_up"}, "face": {"annika": proud}},
 {"spk": "nar", "text": "Florian believes you should always get your money's worth. By his math, that pea cost thirty-three dollars.",
  "shot": "florian", "at": SP, "acts": {"florian": "think"}, "face": {"florian": flat}},
 {"spk": "nar", "text": "Florian called it tiny. Annika called it art.",
  "shot": "TWO", "who": ["florian", "annika"], "at": SP, "acts": {"florian": "shrug", "annika": "hips"}, "face": {"florian": flat, "annika": happy}},
 {"spk": "nar", "text": "Then, from behind the kitchen door, came an enormous crash. The dishwasher had quit in the middle of dinner and walked out the back.",
  "shot": "W", "at": SP, "jump": ["florian", "annika"], "face": {"florian": shock, "annika": shock}, "after": "crash"},
 {"spk": "nar", "text": "In the kitchen, Chef Magnolia stood in front of a mountain of dirty plates, with every table still waiting for its pea.",
  "scene": "back_kitchen", "cast": ["florian", "magnolia", "annika"], "shot": "W", "at": K3,
  "acts": {"magnolia": "facepalm"}, "face": {"magnolia": shock, "florian": shock, "annika": shock}},
 {"spk": "nar", "text": "Florian looked at the plates the way other people look at a sunset. Finally, something he could get his money's worth out of.",
  "shot": "florian", "at": K3, "props": {"florian": "sponge"}, "face": {"florian": proud}},
 {"spk": "nar", "text": "Annika looked at her good dress, looked at the plates, and decided that this was, technically, an experience.",
  "shot": "annika", "at": K3, "props": {"annika": "mug"}, "face": {"annika": flat}},
 {"spk": "nar", "text": "He washed, she dried, the chef stacked, and the whole kitchen found a rhythm.",
  "shot": "W", "at": K3, "props": {"florian": "sponge", "annika": "mug"}, "face": {"florian": happy, "annika": happy, "magnolia": happy}, "dance": 15},
 {"spk": "nar", "text": "By ten o'clock, every plate in the building was gleaming, and the cooks cheered like it was a wedding.",
  "scene": "back_kitchen_clean", "shot": "W", "at": K3, "acts": {"magnolia": "arms_up"}, "face": {"florian": proud, "magnolia": happy, "annika": happy}, "after": "applause"},
 {"spk": "nar", "text": "Then the chef sat them down on upturned buckets for the staff dinner. One giant pot of her own pasta.",
  "shot": "W", "at": K3, "acts": {"magnolia": "point"}, "face": {"florian": happy, "annika": happy, "magnolia": proud}},
 {"spk": "nar", "text": "Florian had three bowls. It was the first course all night he could actually see.",
  "shot": "florian", "at": K3, "jump": ["florian"], "face": {"florian": proud}},
 {"spk": "nar", "text": "Back home, Annika called it the best experience of her life. Florian called it excellent value.",
  "scene": "anniv_flat", "cast": ["florian", "annika"], "shot": "W", "acts": {"annika": "arms_up", "florian": "wave"}, "face": {"florian": happy, "annika": happy}},
 {"spk": "nar", "text": "So for next year, Annika has already booked the same restaurant. Two aprons, Saturday night, back door.",
  "shot": "TWO", "who": ["florian", "annika"], "props": {"annika": "phone"}, "face": {"florian": proud, "annika": proud}, "after": "rimshot"},
]

for _i in (9, 10, 11): V["lines"][_i]["at"] = {"florian": -200, "annika": 240, "magnolia": 1140}   # pot of pasta shows, nobody touches

# ------------------------------------------------ Short bem024_s2
hor = H("horatio", "Horatio", "#c68642", "curly", "#bdbdbd", "#f9a825", "stripes", "#6d4c41", "#3e2723", ["mustache:#e0e0e0", "cap:#5d4037"])
cor = H("philomena", "Philomena", "#ffdbac", "long", "#6d4c41", "#26c6da", "dots", "#ffffff", "#37474f", ["headphones:#e91e63"])
pru = H("evangeline", "Evangeline", "#e0ac69", "afro", "#eeeeee", "#e53935", "dots", "#ffeb3b", "#212121", ["scarf:#ffca28", "glasses:#6a1b9a"])
S = {"engine": "cast", "brand": "bem", "desk": False, "min_seconds": 25, "music": "file", "music_bed": 0.2, "fps": 25,
 "id": 9058, "slug": "bem024_s2", "format": "short", "title": "The Voice Notes", "scene": "vn_rooms", "target_seconds": 78,
 "intro_seconds": 0.6, "outro_seconds": 2.4, "ident_seconds": 0.9, "outro_card_seconds": 1.8,
 "music_file": "out/mtr013.master.wav", "music_offset": 30, "music_bpm": 120,
 "dilemma": "the details are the love (tell every little thing) vs get to the point (if it matters, it goes in the first ten seconds)",
 "youtube_title": "Dad sends me 20-minute voice notes. From the next room 📱 #shorts",
 "description": "Horatio tells his daughter every detail, in very long voice notes, from the next room. Philomena believes anything that matters goes in the first ten seconds, so she skips the rest.\nMoral: the good part is not always at the start. Sometimes it's at minute seventeen.\nMusic: \"Sunbird Valley\" by Aurelle Vane (Mirage Tropical Records)\n\n#memes #comedy #cartoon #family #shorts",
 "tags": ["memes", "funny cartoon", "family", "dad", "voice notes", "shorts"],
 "cast": [nar, hor, cor, pru]}
S["lines"] = [
 {"spk": "nar", "text": "Philomena's dad sends her twenty-minute voice notes. From the next room.",
  "scene": "vn_rooms", "cast": ["horatio", "philomena"], "shot": "W", "props": {"horatio": "phone"}, "face": {"horatio": happy, "philomena": shock}, "after": "ding"},
 {"spk": "nar", "text": "To Horatio, every detail is a little present. The weather, the hedge, and a parking space he nearly got in 1991.",
  "shot": "horatio", "props": {"horatio": "phone"}, "face": {"horatio": proud}},
 {"spk": "nar", "text": "Philomena believes that if something matters, it goes in the first ten seconds. After ten seconds, she skips.",
  "shot": "philomena", "acts": {"philomena": "cross"}, "face": {"philomena": flat}},
 {"spk": "nar", "text": "On Saturday morning, Dad sent twenty-two minutes. Philomena heard weather, hedge, and pressed skip.",
  "shot": "W", "props": {"philomena": "phone"}, "acts": {"horatio": "wave"}, "face": {"horatio": happy, "philomena": flat}},
 {"spk": "nar", "text": "By six, the house was very quiet. Dad's armchair was empty, and his cap was gone.",
  "scene": "vn_rooms_empty", "cast": ["philomena"], "shot": "W", "at": {"philomena": 875}, "frame": [150, 930], "acts": {"philomena": "think"}, "face": {"philomena": shock}},
 {"spk": "nar", "text": "So she finally listened to minute seventeen. Dad had won two tickets to salsa night, and one was hers, if she replied.",
  "shot": "W", "at": {"philomena": 875}, "frame": [150, 930], "props": {"philomena": "ticket"}, "jump": ["philomena"], "face": {"philomena": shock}, "after": "boing"},
 {"spk": "nar", "text": "Over at the community hall, Dad was already on the dance floor, with Evangeline from next door, who always replies.",
  "scene": "salsa_hall", "cast": ["horatio", "evangeline"], "shot": "W", "acts": {"evangeline": "arms_up", "horatio": "wave"}, "face": {"horatio": happy, "evangeline": happy}},
 {"spk": "nar", "text": "Philomena ran in just in time to dance the last song with her dad.",
  "cast": ["horatio", "philomena"], "shot": "W", "face": {"horatio": happy, "philomena": happy}, "dance": 10, "dance_who": ["horatio", "philomena"]},
 {"spk": "nar", "text": "Afterwards, he told her all about the night. Every single detail.",
  "shot": "W", "acts": {"horatio": "arms_up"}, "face": {"horatio": proud, "philomena": happy}},
 {"spk": "nar", "text": "Philomena listens to every voice note to the very end now. Dad's latest is forty minutes long. It's about the hedge.",
  "shot": "TWO", "who": ["horatio", "philomena"], "props": {"philomena": "phone"}, "face": {"horatio": happy, "philomena": flat}, "after": "rimshot"},
]
for spec, name in ((V, "bem024"), (S, "bem024_s2")):
    json.dump(spec, open("bem/specs/%s.json" % name, "w"), indent=1, ensure_ascii=False)
print("ok")
