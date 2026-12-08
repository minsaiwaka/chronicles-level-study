"""Build the public desktop version and optionally run the gameplay checks."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
ART=ROOT/'tools'/'art'
BIN=ROOT/'build'/'bin'

def run(*args):
    env=dict(os.environ, PYTHONUTF8='1')
    subprocess.run([str(x) for x in args],cwd=ROOT,env=env,check=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender',default=os.environ.get('BLENDER_EXE') or shutil.which('blender'))
    parser.add_argument('--code-only',action='store_true',help='reuse previously generated art')
    parser.add_argument('--verify',action='store_true',help='exercise the graphics device and playable route')
    args=parser.parse_args()
    if sys.platform!='win32':parser.error('the desktop renderer requires Windows')
    if not args.code_only:
        if not args.blender:parser.error('pass --blender or set BLENDER_EXE to the Blender executable')
        for script in ('museum_route','textures','character_clips','sound_design','gallery_audio'):
            run(sys.executable,ART/(script+'.py'))
        for script in ('curios_blender','museum_blender'):
            run(args.blender,'--background','--factory-startup','--disable-autoexec',
                '--python-exit-code','1','--python',ART/(script+'.py'))
    elif not (BIN/'Art'/'gallery.geometry').exists():
        parser.error('generate assets once before using --code-only')
    for shader in ('Gallery.hlsl','Cabinet.hlsl'):
        shutil.copyfile(ROOT/'src'/shader,BIN/'Art'/shader)
    run('cmd.exe','/d','/c',r'tools\compile.cmd')
    if args.verify:
        run(BIN/'Gallery.exe','--verify')
        print('Presentation, patrol, devices, gate, cross-plane cover and three-part route passed.')
    print(BIN/'Gallery.exe')

if __name__=='__main__':main()
