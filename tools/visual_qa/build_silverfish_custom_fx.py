"""Original procedural pixel sprites + synthesized mono Vorbis, no borrowed audio/images.

Requires the existing bundled numpy/Pillow and Blender's local libsndfile DLL.
Refuses existing output files. Does not edit sounds.json or any creature atlas/model.
"""
import ctypes as ct
import hashlib
import json
import math
import os
from pathlib import Path
import wave

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT/'src/main/resources/assets/usless_mobs'
OUT = ROOT/'output/silverfish-custom-fx-20261013'
RATE = 44100
PROFILES = {'ambient':(.72,3),'hurt':(.27,2),'attack':(.24,2),'escape':(.65,1),
            'death':(1.1,1),'step':(.13,3),'charge':(.48,1),'lunge':(.26,1),'nova':(.75,1),'panic':(.52,1)}


class Info(ct.Structure):
    _fields_ = [('frames',ct.c_int64),('samplerate',ct.c_int),('channels',ct.c_int),
                ('format',ct.c_int),('sections',ct.c_int),('seekable',ct.c_int)]


def encoder():
    folder = Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.shared')
    handle = os.add_dll_directory(str(folder))
    lib = ct.CDLL(str(folder/'sndfile.dll'))
    lib.sf_open.argtypes=[ct.c_char_p,ct.c_int,ct.POINTER(Info)]; lib.sf_open.restype=ct.c_void_p
    lib.sf_close.argtypes=[ct.c_void_p]; lib.sf_close.restype=ct.c_int
    for name in ('sf_writef_float','sf_readf_float'):
        fn=getattr(lib,name); fn.argtypes=[ct.c_void_p,ct.POINTER(ct.c_float),ct.c_int64]; fn.restype=ct.c_int64
    lib.sf_strerror.argtypes=[ct.c_void_p]; lib.sf_strerror.restype=ct.c_char_p
    return lib,handle


def synthesized(kind, variant):
    duration=PROFILES[kind][0]
    rng=np.random.default_rng(0x51F150 + list(PROFILES).index(kind)*100+variant)
    t=np.arange(round(duration*RATE))/RATE
    n=len(t); pitch=1+(variant-1)*.057
    white=rng.normal(0,1,n)
    grain=np.convolve(white,np.ones(9)/9,'same')-np.convolve(white,np.ones(121)/121,'same')
    out=np.zeros(n)
    def fracture(at, base, weight=1, decay=20):
        q=np.maximum(t-at,0)
        envelope=(t>=at)*(1-np.exp(-q*2400))*np.exp(-q*decay)
        modes=sum(np.sin(2*np.pi*base*pitch*ratio*q+index*.17)/(1+index*.7)
                  for index,ratio in enumerate((1,1.47,2.19,2.93,4.17)))
        return weight*envelope*(.24*modes+.8*grain*np.exp(-q*90))
    if kind in ('ambient','step','attack','hurt','panic','death'):
        times={'ambient':(.04,.19,.35,.50),'step':(.006,.042,.075),'attack':(.008,.07),
               'hurt':(.008,.042,.105),'panic':(.01,.085,.18,.30),
               'death':(.012,.07,.17,.30,.48,.72)}[kind]
        bases={'ambient':720,'step':1250,'attack':580,'hurt':1600,'panic':980,'death':820}
        for i,at in enumerate(times):
            base=bases[kind]*(1.0+.08*i if kind!='death' else 1-.095*i)
            out+=fracture(at,base, .7 if kind in ('ambient','step') else 1, 30 if kind=='step' else 18)
        if kind in ('attack','hurt','death'):
            out+=.25*np.sin(2*np.pi*(145*t-35*t*t))*np.exp(-t*11)
    elif kind=='charge':
        # Rising crystal tension completes within the shortest 10-tick windup.
        out=.23*np.sin(2*np.pi*(210*t+660*t*t))*(t/duration)**1.3
        out+=.16*grain*(t/duration)
        for at in (.015,.11,.21,.32): out+=fracture(at,1100+at*1400,.3,32)
    elif kind=='lunge':
        out=.5*grain*np.sin(np.pi*t/duration)**2
        out+=.26*np.sin(2*np.pi*(600*t-800*t*t))*np.exp(-t*12)
        out+=fracture(.02,920,.45,24)
    elif kind=='nova':
        out=.48*np.sin(2*np.pi*(88*t-28*t*t))*np.exp(-t*7)
        out+=.8*grain*np.exp(-t*17)
        for at,base in ((.008,470),(.027,1310),(.09,1870),(.18,890)):
            out+=fracture(at,base,.65,13)
    elif kind=='escape':
        out=.42*grain*np.sin(np.pi*t/duration)**2
        out+=.22*np.sin(2*np.pi*(240*t+940*t*t))*np.sin(np.pi*t/duration)**2
        out+=fracture(.34,1460,.7,17)
    fade=min(round(.006*RATE),n//4)
    out-=out.mean()
    out[:fade]*=np.linspace(0,1,fade);out[-fade:]*=np.linspace(1,0,fade)
    out=out/max(abs(out))*.56
    return out.astype(np.float32)


def save_ogg(lib,path,samples):
    assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    info=Info(0,RATE,1,0x200000|0x0060,0,0) # SF_FORMAT_OGG | SF_FORMAT_VORBIS
    ptr=lib.sf_open(str(path).encode(),0x20,ct.byref(info))
    if not ptr: raise RuntimeError(lib.sf_strerror(None))
    try: assert lib.sf_writef_float(ptr,samples.ctypes.data_as(ct.POINTER(ct.c_float)),len(samples))==len(samples)
    finally: assert lib.sf_close(ptr)==0
    decoded_info=Info();ptr=lib.sf_open(str(path).encode(),0x10,ct.byref(decoded_info))
    if not ptr: raise RuntimeError(lib.sf_strerror(None))
    decoded=np.empty(decoded_info.frames,dtype=np.float32)
    try: assert lib.sf_readf_float(ptr,decoded.ctypes.data_as(ct.POINTER(ct.c_float)),len(decoded))==len(decoded)
    finally: lib.sf_close(ptr)
    assert decoded_info.channels==1 and decoded_info.samplerate==RATE and len(decoded)==len(samples)
    peak=float(max(abs(decoded)));rms=float(np.sqrt(np.mean(decoded**2)))
    assert .1<peak<.85 and .01<rms<.4 and np.isfinite(decoded).all()
    return {'frames':len(decoded),'channels':1,'rate':RATE,'duration':len(decoded)/RATE,'decoded_peak':peak,'decoded_rms':rms}


def pixel_sprite(kind,frame):
    size=32 if kind=='pulse' else 16
    im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im)
    dark=(81,23,104,255);mid=(190,35,134,255);bright=(255,105,209,255);core=(174,244,255,255)
    if kind=='shard':
        width=(4,3,2,3)[frame]
        d.polygon([(8,1),(8+width,6),(8+width-1,11),(6,15),(8-width,8)],fill=dark)
        d.polygon([(8,2),(8+width-1,6),(7,13),(7,6)],fill=mid)
        d.line([(8,2),(6,7),(7,11)],fill=bright,width=1)
        d.point((8,3),fill=core)
    elif kind=='spark':
        radius=(5,4,3,1)[frame]
        d.line([(8-radius,8),(8+radius,8)],fill=mid,width=1)
        d.line([(8,8-radius),(8,8+radius)],fill=bright,width=1)
        d.rectangle((7,7,9,9),fill=bright)
        d.point((8,8),fill=core)
        if frame<2:
            d.point((4,4),fill=mid);d.point((12,12),fill=mid)
    elif kind=='rune':
        d.line([(7,1),(12,6),(9,9),(13,13),(7,14),(3,9),(6,6),(3,3),(7,1)],fill=mid,width=2)
        d.line([(7,2),(10,5),(7,8),(10,11)],fill=bright,width=1)
        d.point((7,2+frame*3),fill=core)
    else:
        points=[(9,2),(22,2),(29,9),(29,22),(22,29),(9,29),(2,22),(2,9),(9,2)]
        for i in range(8):
            if frame==3 and i%2:continue
            d.line([points[i],points[i+1]],fill=bright if (i+frame)%3 else core,width=1 if frame>1 else 2)
        for x,y in ((9,4),(27,9),(22,27),(4,22)):
            d.rectangle((x,y,x+1,y+1),fill=mid)
    return im


def main():
    asset_manifest=OUT/'generated-assets.json'
    assert not asset_manifest.exists()
    lib,dll_scope=encoder();records=[];preview=[]
    for kind,(_,count) in PROFILES.items():
        for variant in range(1,count+1):
            pcm=synthesized(kind,variant)
            path=ASSETS/f'sounds/entity/corrupted_silverfish/{kind}_{variant}.ogg'
            stats=save_ogg(lib,path,pcm)
            records.append({'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),**stats})
            if variant==1 and kind in ('ambient','charge','lunge','nova','death'):
                preview.extend((pcm,np.zeros(RATE//3,dtype=np.float32)))
    for kind in ('shard','spark','rune','pulse'):
        textures=[]
        for frame in range(4):
            name=f'silverfish_{kind}_{frame}'
            path=ASSETS/f'textures/particle/{name}.png';assert not path.exists()
            path.parent.mkdir(parents=True,exist_ok=True);pixel_sprite(kind,frame).save(path)
            textures.append('usless_mobs:'+name)
            records.append({'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
        path=ASSETS/f'particles/silverfish_{kind}.json';assert not path.exists()
        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps({'textures':textures},indent=2)+'\n',encoding='utf8')
    with wave.open(str(OUT/'custom-sounds-preview.wav'),'wb') as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(RATE)
        wav.writeframes((np.concatenate(preview)*32767).astype('<i2').tobytes())
    asset_manifest.write_text(json.dumps({'provenance':'Original deterministic synthesis and pixel geometry; no recordings, vanilla samples or external pixels.',
        'producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'assets':records},indent=2),encoding='utf8')
    print('SILVERFISH_CUSTOM_ASSETS_PASS',len(records),'assets')


if __name__=='__main__':main()
