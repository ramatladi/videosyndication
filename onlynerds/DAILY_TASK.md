# Only Nerds daily plans (run by a Claude scheduled task, 03:41 SAST)

Write TODAY's three plans (Africa/Johannesburg date) for Only Nerds (@OnlyNerdsHQ) and push them; GitHub Actions
renders them in 4K and the Google upload app posts them at 15:00 (Short), 19:00 (video) and 23:00 (Short) SAST.
Read onlynerds/GUIDE.md first; its identity rules are binding.

1. If onlynerds/plans/<today>/ already has short-1.json, video.json and short-2.json, stop.
2. Topics: WebFetch https://globalnewsflix.com/nerd/ (and ?page=2 if needed) for the article list (title, field,
   URL). Skip every URL already used in any onlynerds/plans/*/*.json ("url"). Choose three articles from three
   DIFFERENT fields, preferring ones that are easy to picture in 3D and interesting to a general audience; avoid a
   field used in the last two days where possible. WebFetch each chosen article for its full facts.
3. Write the plans per GUIDE.md "Plan format": short-1 and short-2 with "format": "short" (4-7 scenes, 60-150 s of
   narration, about 150-330 words), video with "format": "long" (9-16 scenes, 3-4.5 min, about 450-650 words).
   Only facts the article states; say "a model shows" for theory and name limits honestly. Check every scene type
   and param against nerd3d.py (`python3 -c "import nerd3d as N; print(N.SCENE_GUIDE)"` in onlynerds/). Never
   mention or link the news site, never mention AI.
4. Preview one frame sheet per plan: `PREVIEW=1 python3 onlynerds/make.py <plan> /tmp/<role>` (needs
   `pip install --break-system-packages cairocffi kokoro-onnx soundfile` and the Kokoro files from setup.sh), take
   frames with ffmpeg and look at them with Read: the picture must match the narration, labels readable and not
   overlapping, nothing cut off. Fix the plan and re-preview if not. Check the length is inside the limits.
5. Commit onlynerds/plans/<today>/ to main and push (pull --rebase and retry if rejected). The push starts
   .github/workflows/onlynerds-build.yml.
