# Video syndication

Animated skits (2:55 to 29:55, rendered both 9:16 and 16:9) built on what is trending in the US that week, each with its own
original cast and setting, rendered entirely in code and published through Metricool: the 16:9 cut to YouTube as a regular video, the 9:16 cut to TikTok and Instagram.

- `engine/cast.py` — parametric characters (people, animals, mascots, talking objects) with lip-sync and gestures
- `engine/scenes.py` — 11 procedural backdrops
- `engine/audio.py` / `engine/video.py` — voices, music moods, SFX, camera cuts, captions, encoding
- `render.py`, `episode_audio.py`, `episode_video.py` — legacy barn renderer (episodes 001–002)
- `make_episode.sh episodes/epNNN.json` — full render → `out/epNNN.mp4` (9:16) and `out/epNNN_yt.mp4` (16:9)
- `setup.sh` — installs the voice engine and Python deps on a fresh Linux box
- `WRITING_GUIDE.md` — how to write a new episode; `EPISODES.md` — log of past episodes

The latest video is hosted on the `media` branch (replaced each day), giving Metricool a public URL:
`https://raw.githubusercontent.com/ramatladi/videosyndication/media/epNNN.mp4`

## DJ Velvet Grey (`djvelvetgrey/`)
Two original house tracks a week (Tue: melodic chill house, Fri: vocal deep house), 2:59 each, shown over a credited
free-license nature photo. See `djvelvetgrey/GUIDE.md`; build with `./djvelvetgrey/make.sh djvelvetgrey/tracks/dvgNNN.json`.

## Daily network distribution

The [27-channel publisher](https://github.com/ramatladi/daily-brand-videos/tree/main/scripts/syndication)
runs in the repository that renders the 21 Global Newsflix editions and six brands. It supports
optional destinations on Facebook, Vimeo, Dailymotion, PeerTube and Rumble, and can monitor Odysee
native YouTube sync. Direct social integrations cover Instagram, Threads, LinkedIn, Pinterest,
Snapchat, Telegram, Bluesky, Mastodon and Tumblr. Only authorised destinations with a confirmed
free allowance should be configured. A Rumble registration alone does not grant upload access.

The [network report](https://github.com/ramatladi/videosyndication/actions/workflows/network-report.yml)
reads the delivery receipts twice daily. Its job summary separates confirmed results, outstanding checks
and cases needing review. An empty row means no receipt for that channel in the reporting window.
This report has no publishing credentials and does not affect the other series or their schedules.
It also lists uploads found in the official public YouTube feeds for the current South African day.
A feed entry is independent evidence of a listing. Delays and unavailable feeds are possible. The
feed can include other uploads on the same channel, so these totals are separate from delivery receipts.
