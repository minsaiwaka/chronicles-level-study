"""Build products are confined to the local build tree."""
import os
from pathlib import Path

W = Path(__file__).resolve().parent
ROOT = W.parents[1]
BUILD = ROOT / 'build'
OUT = BUILD / 'bin' / 'Art'
G = BUILD / 'authoring'
T = G / 'surfaces'
GEN = BUILD / 'include'
for directory in (OUT, T, GEN):
    directory.mkdir(parents=True, exist_ok=True)

font_dir = Path(os.environ.get('WINDIR', 'Windows')) / 'Fonts'
fonts = {face: font_dir / file for face, file in
         [('serif', 'simsun.ttc'), ('sans', 'msyh.ttc'),
          ('latin', 'arial.ttf'), ('key', 'georgiab.ttf')]}
if os.environ.get('GALLERY_FONT'):
    fonts = dict.fromkeys(fonts, Path(os.environ['GALLERY_FONT']))
