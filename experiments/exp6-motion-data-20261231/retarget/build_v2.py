"""Experiment 6 v2 builder for S4. Only shot1 is data-driven.
The 525 tail access units (global frames 175..699) are copied unchanged from final.mp4
using ffmpeg's concat demuxer in stream-copy mode, with auto_convert disabled.
No video filtergraph, decoder or encoder touches the reused tail.
"""
from pathlib import Path
from fractions import Fraction
import argparse
import hashlib
import subprocess
import sys
import av
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import make_s4 as m
V2=m.OUT/'frames_v2'; V2LOG=m.LOGS/'shot1_v2.json'
SRC=m.OUT/'final.mp4'; DEST=m.OUT/'final_v2.mp4'

def render():
    V2.mkdir(parents=True,exist_ok=True);m.LOGS.mkdir(parents=True,exist_ok=True)
    before={n:hashlib.sha256((m.FRAMES/f'{n:04d}.png').read_bytes()).hexdigest() for n in range(175,700)}
    subprocess.run([m.PY,'-B','-X','utf8',str(ROOT/'film.py'),'--shot','0','--frames',str(V2),'--log',str(V2LOG)],cwd=str(ROOT),check=True)
    assert before=={n:hashlib.sha256((m.FRAMES/f'{n:04d}.png').read_bytes()).hexdigest() for n in range(175,700)}

def encode_shot1():
    from PIL import Image
    with av.open(str(m.OUT/'_v2_shot1.mp4'),'w',format='mp4',options={'movflags':'faststart'}) as c:
        out=c.add_stream('libx264',rate=25)
        out.width=1920;out.height=1080;out.pix_fmt='yuv420p';out.codec_tag='avc1'
        out.options={'crf':'17','preset':'slow','profile':'high','level':'4.1','g':'50','keyint_min':'25',
                     'sc_threshold':'40','bf':'2','x264-params':'colorprim=bt709:transfer=bt709:colormatrix=bt709'}
        for i in range(175):
            with Image.open(V2/f'{i:04d}.png') as src:im=src.convert('RGB')
            fr=av.VideoFrame.from_image(im);fr.pts=i
            for p in out.encode(fr):c.mux(p)
        for p in out.encode():c.mux(p)

def splice_checked():
    ff=imageio_ffmpeg.get_ffmpeg_exe();tmp=m.OUT/'_v2_joined_noauto.mp4'
    # Cut the old tail at its IDR (no re-encode). The temp file is only a container
    # reset to zero-based timestamps; its payload and all decode values stay original.
    cmd=[ff,'-hide_banner','-loglevel','warning','-y','-ss','7','-i',str(SRC),'-map','0:v:0','-c:v','copy',
         '-frames:v','525','-an','-avoid_negative_ts','disabled','-movflags','+faststart',
         '-video_track_timescale','12800',str(m.OUT/'_v2_tail.mp4')]
    subprocess.run(cmd,check=True)
    lst=m.OUT/'_v2_concat2.txt'
    lst.write_text("ffconcat version 1.0\nfile '%s'\nfile '%s'\n"%((m.OUT/'_v2_shot1.mp4').as_posix(),(m.OUT/'_v2_tail.mp4').as_posix()),encoding='utf8')
    cmd=[ff,'-hide_banner','-loglevel','warning','-y','-f','concat','-safe','0','-auto_convert','0','-i',str(lst),
         '-map','0:v:0','-c:v','copy','-movflags','+faststart','-video_track_timescale','12800',str(tmp)]
    subprocess.run(cmd,check=True)
    with av.open(str(SRC)) as old, av.open(str(tmp)) as new:
        ap={round(p.pts/512):bytes(p) for p in old.demux(video=0) if p.pts is not None and p.size}
        bp={round(p.pts/512):bytes(p) for p in new.demux(video=0) if p.pts is not None and p.size}
        assert len(ap)==len(bp)==700
        assert all(ap[k]==bp[k] for k in range(175,700)), 'original tail bytes not preserved'
    DEST.write_bytes(tmp.read_bytes())
    return DEST

def main():
    ap=argparse.ArgumentParser();ap.add_argument('step',choices=('render','encode','all'));a=ap.parse_args()
    if a.step in ('render','all'):render()
    if a.step in ('encode','all'):
        encode_shot1();print(splice_checked(),flush=True)

if __name__=='__main__':main()
