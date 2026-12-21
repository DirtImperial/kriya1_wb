#!/usr/bin/env python3
"""Re-export the practice's oversized runtime images as WebP.

The full-size originals live in source/asset-originals/ (same relative paths as
under public/assets/). This script writes the deployed copies into
public/assets/. Run it from the repository root:

    python3 source/asset-tools/export_runtime_webp.py

Needs `cwebp` (libwebp) and Pillow. Settings per group:

- Figure frames, stills and video posters: lossy WebP q90 with sharp RGB->YUV
  and lossless alpha, at the original size. The figure fills 650-730 CSS px
  of a 1440x900 screen, so 1024-1400 px files are already about 2x their
  displayed size and are not scaled.
- Environment day/night scenes: lossy q90 at 1536x1024. The scene covers the
  whole viewport (about 1850 CSS px wide on a 1440x900 screen), so it is not
  scaled down.
- Closing portrait: 640x640 (2x its largest displayed height, 320 CSS px).
- grove.svg: its embedded PNG, cropped to the SVG viewBox.
- Empty-vessel traces: animated WebP, lossy q60 with alpha q40, same 1024 px
  canvas, frame timing and loop.
"""
import base64
import io
import re
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ORIG = ROOT / 'source' / 'asset-originals'
OUT = ROOT / 'public' / 'assets'

FIGURES = [
    *[f'avatars/man/breathing/frame-{i}.png' for i in range(5)],
    *[f'avatars/man/poses/{name}.png' for name in ('side-cushion', 'side-upright', 'front-palms-up', 'front-hands-lap')],
    'avatars/woman.png', 'avatars/boy.png', 'avatars/girl.png',
    *[f'avatars/woman/breathing/frame-{i}.png' for i in range(5)],
    *[f'avatars/woman/breathing/continuous-pixel/frame-{i}.png' for i in range(5)],
    'animations/shoulders-relaxed-man-v2-approved/frame-01-raised.png',
    'animations/shoulders-relaxed-man-v2-approved/frame-02-release.png',
    'animations/shoulders-relaxed-man-v2-approved/frame-03-relaxed.png',
    'animations/spine-upright-man-v4/frame-01-rounded.png',
    'animations/spine-upright-man-v4/frame-02-lengthening.png',
    'animations/spine-upright-man-v4/frame-03-upright.png',
    *[f'animations/head-position-chin-down-man-v1/{name}.png' for name in (
        'frame-01-head-high', 'frame-02-lower-1', 'frame-03-lower-2', 'frame-04-near-rest',
        'frame-05-rest', 'frame-06-hold-1', 'frame-07-hold-2', 'frame-08-rest-final')],
    'animations/spine-awakening-man-v1/smooth-breath-sequence/inhale-23.png',
    'avatars/man/breathing/continuous-anatomical-breath-v1-poster.png',
    'avatars/woman/breathing/continuous-anatomical-breath-v3-poster.png',
    'avatars/boy/breathing/continuous-anatomical-breath-v1-poster.png',
    'avatars/girl/breathing/continuous-anatomical-breath-v4-poster.png',
]
SCENES = ['grove', 'mountain', 'office',
          'studio-background-20261106-123129-2856d1',
          'studio-background-20261109-141952-3d9fcb',
          'studio-background-20261109-152609-13f36f']
EMPTY_VESSELS = ['man-v10', 'woman-v4', 'boy-v4', 'girl-v4']


def cwebp(src, dst, *args):
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['cwebp', '-quiet', '-mt', *args, str(src), '-o', str(dst)], check=True)


def webp_path(rel):
    return OUT / Path(rel).with_suffix('.webp')


def main():
    for rel in FIGURES:
        cwebp(ORIG / rel, webp_path(rel), '-q', '90', '-m', '6', '-sharp_yuv', '-alpha_q', '100', '-exact')
    for scene in SCENES:
        for variant in ('day', 'night'):
            rel = f'environments/{scene}/{variant}.png'
            cwebp(ORIG / rel, webp_path(rel), '-q', '90', '-m', '6', '-sharp_yuv')
    cwebp(ORIG / 'babaji-mountain-v1.png', OUT / 'babaji-mountain-v1.webp',
          '-q', '85', '-m', '6', '-sharp_yuv', '-resize', '640', '640')

    svg = (ORIG / 'grove.svg').read_text()
    x, y, w, h = (float(n) for n in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    data = re.search(r'href="data:image/png;base64,([^"]+)"', svg).group(1)
    crop = Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB').crop((int(x), int(y), int(x + w), int(y + h)))
    tmp = OUT / 'grove-v1.png'
    crop.save(tmp)
    cwebp(tmp, OUT / 'grove-v1.webp', '-q', '85', '-m', '6', '-sharp_yuv')
    tmp.unlink()

    for name in EMPTY_VESSELS:
        rel = f'animations/empty-vessel-smooth-loop-trace-{name}/empty-vessel-single-trace-preview.webp'
        src = Image.open(ORIG / rel)
        frames, durations = [], []
        for index in range(src.n_frames):
            src.seek(index)
            frames.append(src.convert('RGBA').copy())
            durations.append(src.info.get('duration', 125))
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        frames[0].save(dst, save_all=True, append_images=frames[1:], duration=durations,
                       loop=src.info.get('loop', 0), lossless=False, quality=60, alpha_quality=40,
                       method=6, kmin=0, kmax=0)


if __name__ == '__main__':
    main()
