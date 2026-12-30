#!/usr/bin/env python3
"""Thumbnail: one 3D picture from the episode, large, on a vivid ground, with the plan's words in huge letters.

    python3 quantum/qthumb.py PLAN.json OUT.jpg        (preview; also writes OUT-160.jpg, the size it has in a phone's list)

"thumb": {"text": "59 DAYS TO PATCH"}: 2-5 words that are true of the video; the first line is set largest. No other words or numbers are added.
"""
import json, math, sys
from pathlib import Path
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine as E

HERE = Path(__file__).resolve().parent
SIZE = {"long": (1280, 720), "short": (720, 1280)}
YELLOW, WHITE = (255, 224, 40), (255, 255, 255)
SS = 2                                            # drawn at twice the size, then reduced


def ground(W, H, cx, cy):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); g = cairo.RadialGradient(cx, cy, 0, cx, cy, math.hypot(W, H) * .72)
    for at, rgb in ((0, (.30, .72, 1.)), (.32, (.07, .40, .98)), (.75, (.03, .14, .62)), (1, (.02, .07, .36))):
        g.add_color_stop_rgb(at, *rgb)
    c.set_source(g); c.paint(); c.set_source_rgba(1, 1, 1, .055)
    for k in range(0, 24, 2):                     # soft rays from behind the picture
        a, b = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24; L = W + H; c.move_to(cx, cy); c.line_to(cx + L * math.cos(a), cy + L * math.sin(a)); c.line_to(cx + L * math.cos(b), cy + L * math.sin(b)); c.close_path(); c.fill()
    return s


def picture(W, H, fmt, box):
    import scenes as S
    R = E.Renderer(W, H); R.safe = (0., 0., 1., 1.); R.cx, R.cy = W / 2, H / 2; x0, y0, x1, y1 = box; R.bg = ground(W, H, W * (x0 + x1) / 2, H * (y0 + y1) / 2)
    pts = S.corners(-.98, 1.02, -.02, 1.50, 0, .1)
    S.use(R, S.shot(R, pts, -.38 if fmt == "long" else -.30, .10, 5.2, (0, .75, 0), box)); st = S.St(R, None); st.film = False
    c_, z = st.pr((.15, 0, .1)); r = R.f * 1.25 / float(z)
    def shade(c):                                 # contact shadow
        c.save(); c.translate(*c_); c.scale(1, .20); g = cairo.RadialGradient(0, 0, 0, 0, 0, r); g.add_color_stop_rgba(0, 0, .02, .12, .70); g.add_color_stop_rgba(1, 0, .02, .12, 0); c.set_source(g); c.arc(0, 0, r, 0, 7); c.fill(); c.restore()
    st.cmd.append((-9, 0, 0, "call", shade)); st.glow((0, .97, -.3), 1.75, (1., .25, .25), .55, layer=-8)
    S.machines(st, [(0, 0, 0)], [{"bad": 1}], 1., 0., 1., 14, body=(.86, .91, .97), lit=False)
    S.shield(st, (.34, .42, .62) if fmt == "long" else (-.52, .50, .70), .62 if fmt == "long" else .84, (.16, 1.25, 1.3), 1., -.1 if fmt == "long" else .1, 1.)
    st.glow((-.1, .97, .1), .9, (1., .20, .22), .42, front=.3)
    b = np.frombuffer(R.frame(), np.uint8).reshape(H, -1)[:, : W * 4].reshape(H, W, 4)
    return Image.fromarray(b[..., [2, 1, 0]].copy())


def lines(im, rows, x, y, width, gap=.98, centre=False):
    """Rows of heavy letters, each as wide as asked, with a dark edge and shadow."""
    d = ImageDraw.Draw(im); sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh); todo = []
    for text, share, colour in rows:
        f = E._font(400, "Black"); f = E._font(int(400 * width * share / f.getlength(text)), "Black"); a, b, c, e = f.getbbox(text); w = f.getlength(text)
        px = x + (width - w) / 2 if centre else x; todo.append((text, f, (px, y - b), colour)); y += (e - b) * gap + f.size * .13
    for text, f, at, _ in todo:
        ds.text((at[0], at[1] + f.size * .04), text, font=f, fill=235, stroke_width=int(f.size * .07), stroke_fill=235)
    im.paste((0, 8, 38), (0, 0), sh.filter(ImageFilter.GaussianBlur(im.width * .006)))
    for text, f, at, colour in todo:
        d.text(at, text, font=f, fill=colour, stroke_width=int(f.size * .045), stroke_fill=(2, 14, 58))
    return y


def split(words, fmt):
    """Two or three short rows; the first is the hook."""
    if words[0].isdigit():
        return [words[0]] + ([" ".join(words[1:3]), " ".join(words[3:])] if len(words) == 4 else [" ".join(words[1:])])
    n = len(words); return [" ".join(words[: n // 2]), " ".join(words[n // 2:])] if fmt == "short" or n < 4 else [" ".join(words[:2]), " ".join(words[2:])]


def draw(plan, fmt):
    W, H = (v * SS for v in SIZE[fmt]); rows = [r for r in split(str(plan["thumb"]["text"]).upper().split(), fmt) if r]
    im = picture(W, H, fmt, (.50, .09, .955, .86) if fmt == "long" else (.07, .37, .95, .87))
    if fmt == "long":
        lines(im, [(r, .56 if len(r) < 3 else 1., YELLOW if i == 0 else WHITE) for i, r in enumerate(rows)], W * .035, H * .055, W * .47, 1.0)
        at, w = (W * .037, H * .90), W * .24
    else:
        lines(im, [(r, 1., YELLOW if i == 0 else WHITE) for i, r in enumerate(rows)], W * .06, H * .075, W * .88, 1.0, True)
        at, w = (W * .28, H * .945), W * .44
    m = Image.open(HERE / "brand" / "quantum-wordmark.png").convert("RGBA"); m = m.resize((int(w), int(m.height * w / m.width)), Image.LANCZOS)
    pad = int(m.height * .45); bar = Image.new("L", im.size, 0); ImageDraw.Draw(bar).rounded_rectangle([at[0] - pad, at[1] - pad, at[0] + m.width + pad, at[1] + m.height + pad], pad, fill=215); im.paste((3, 16, 40), (0, 0), bar)
    im.paste(m, (int(at[0]), int(at[1])), m)
    return im.resize(SIZE[fmt], Image.LANCZOS)


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text()); im = draw(plan, plan["format"]); im.save(sys.argv[2], quality=92)
    im.resize((160, 160 * im.height // im.width), Image.LANCZOS).save(sys.argv[2].rsplit(".", 1)[0] + "-160.jpg", quality=90)
    print(im.size, f"{Path(sys.argv[2]).stat().st_size / 1e6:.2f} MB")
