"""Render a monochrome Keplerian orbit, sampled uniformly in mean anomaly.

The orbit has eccentricity e=0.36. Its instantaneous speed follows
Kepler's second law; the animation is not a literal record of lunar motion.
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 360, 162
N = 60
E = 0.36
A = 133
B = A * math.sqrt(1 - E**2)
ANGLE = math.radians(-18)
CX, CY = W * 0.51, H * 0.51
BACKGROUND = (5, 6, 8)
OUT = Path(__file__).resolve().parents[1] / "assets" / "orbit.gif"

def solve_kepler(mean):
    x = float(mean)
    for _ in range(12):
        x -= (x - E * math.sin(x) - mean) / (1 - E * math.cos(x))
    return x

def rotate(x, y):
    return CX + x * math.cos(ANGLE) - y * math.sin(ANGLE), CY + x * math.sin(ANGLE) + y * math.cos(ANGLE)

# Orbit is centered at the origin; attracting body occupies the right focus.
def position(eccentric_anomaly):
    return rotate(A * math.cos(eccentric_anomaly), B * 0.47 * math.sin(eccentric_anomaly))

# Compress one axis to present the orbit at an oblique angle.
orbit = [position(x) for x in np.linspace(0, 2 * math.pi, 721)]
focus = rotate(A * E, 0)
means = np.linspace(0, 2 * math.pi, N, endpoint=False)
positions = [position(solve_kepler(m)) for m in means]
# Render at 2x then antialias down.
S = 2
def xy(p): return tuple(round(c * S) for c in p)
def line(draw, points, fill, width=1):
    draw.line([xy(p) for p in points], fill=fill, width=width*S)
def circle(draw, p, radius, fill):
    x,y=xy(p); r=round(radius*S)
    draw.ellipse((x-r,y-r,x+r,y+r),fill=fill)

base = Image.new("RGB", (W*S,H*S), BACKGROUND)
d = ImageDraw.Draw(base)
line(d, orbit, (47, 49, 52))
# Central body and its small diffuse halo.
halo = Image.new("RGB", base.size, (0,0,0))
hd = ImageDraw.Draw(halo)
circle(hd, focus, 14, (80, 84, 89))
halo=halo.filter(ImageFilter.GaussianBlur(11*S))
base=Image.fromarray(np.maximum(np.asarray(base),np.asarray(halo)))
d=ImageDraw.Draw(base)
circle(d, focus, 6, (216, 217, 215))
frames=[]
for i,p in enumerate(positions):
    frame=base.copy()
    d=ImageDraw.Draw(frame)
    # A short fading trail emphasizes the speed variation without extra labels.
    for j in range(12,0,-1):
        alpha=(13-j)/13
        tint=round(54+alpha*113)
        line(d,[positions[(i-j)%N],positions[(i-j+1)%N]],(tint,tint,tint),1)
    glow=Image.new("RGB",frame.size,(0,0,0))
    gd=ImageDraw.Draw(glow)
    circle(gd,p,8,(135,137,139))
    glow=glow.filter(ImageFilter.GaussianBlur(4*S))
    frame=Image.fromarray(np.maximum(np.asarray(frame),np.asarray(glow)))
    d=ImageDraw.Draw(frame)
    circle(d,p,3.8,(245,245,242))
    frames.append(frame.resize((W,H),Image.Resampling.LANCZOS).convert("P",palette=Image.Palette.ADAPTIVE,colors=32))
frames[0].save(OUT,save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True,disposal=1)
print(f"{OUT}: {OUT.stat().st_size} bytes, {len(frames)} frames")
