"""Package actual damage renders; preserve all original images and assets."""
import importlib.util
from pathlib import Path
import sys

sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('damage_overlay',Path(__file__).with_name('damage_overlay.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
b=d.b


def main():
    from PIL import Image,ImageDraw,ImageFont,ImageChops
    report=b.load(d.OUT/'evidence/render.json');binding=b.load(d.OUT/'evidence/source.json')
    assert b.sha(report['native_path'])==report['native_sha256']
    for row in binding['inputs']+binding['runtime_guard']:assert b.sha(row['path'])==row['sha256'],row['path']
    original=b.load(b.OUT/'evidence/render-report.json')['captures']
    for row in report['captures']+original:
        assert b.sha(row['path'])==row['sha256']
        with Image.open(row['path']) as im:im.load();assert im.size==(512,512)
    baseline=Image.open(b.OUT/'preview/frames/hurt-000.png').convert('RGB')
    tinted=Image.open(d.OUT/'frames/hurt-000.png').convert('RGB')
    reset=Image.open(d.OUT/'frames/hurt-010.png').convert('RGB')
    corners=[(0,0,80,80),(432,0,512,80),(0,432,80,512),(432,432,512,512)]
    assert ImageChops.difference(baseline,tinted).getbbox() is not None
    assert all(ImageChops.difference(baseline.crop(r),tinted.crop(r)).getbbox() is None for r in corners)
    reset_error=ImageChops.difference(baseline,reset)
    maximum_reset_difference=max(high for low,high in reset_error.getextrema())
    assert maximum_reset_difference<=1
    labels={'idle':'Ruhe','walk':'Laufen','attack':'Angriff','hurt':'Treffer · Vanilla-Rot','death':'Tod · Vanilla-Rot'}
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    groups={n:[c for c in (report['captures'] if n in ('hurt','death') else original) if c['clip']==n] for n in labels}
    swatch=Image.new('RGB',(1024,512));swatch.paste(baseline,(0,0));swatch.paste(tinted,(512,0))
    palette=swatch.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    def frame(path,label):
        with Image.open(path) as im:im=im.convert('RGB')
        draw=ImageDraw.Draw(im);draw.rounded_rectangle((14,14,256,46),radius=5,fill=(22,25,31));draw.text((24,19),label,font=font,fill=(238,240,244))
        return im.quantize(palette=palette,dither=Image.Dither.NONE)
    all_frames=[];all_durations=[];damage_frames=[];damage_durations=[];encoded=[]
    for name,rows in groups.items():
        frames=[frame(c['path'],labels[name]) for c in rows]
        if name in ('idle','walk'):frames=frames[:-1]
        durations=[50]*len(frames)
        if name in ('hurt','death'):
            normal=b.OUT/'preview/frames'/f'{name}-000.png'
            frames.insert(0,frame(normal,labels[name]));durations.insert(0,350)
            durations[-1]=600
            path=d.OUT/f'{name}-vanilla.gif';assert not path.exists()
            frames[0].save(path,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2,optimize=False)
            encoded.append({'path':str(path),'sha256':b.sha(path)})
            damage_frames+=frames;damage_durations+=durations
        repeat=3 if name=='walk' else 1
        all_frames+=frames*repeat;all_durations+=durations*repeat
    for name,frames,durations in [('hit-and-death.gif',damage_frames,damage_durations),('silverfish-animations.gif',all_frames,all_durations)]:
        path=d.OUT/name;assert not path.exists()
        frames[0].save(path,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2,optimize=False)
        encoded.append({'path':str(path),'sha256':b.sha(path)})
    for row in encoded:
        with Image.open(row['path']) as im:
            for i in range(im.n_frames):im.seek(i);im.load()
    b.save(d.OUT/'evidence/verification.json',{'encoded':encoded,'new_render_frames':len(report['captures']),
        'source_hashes_and_1060_runtime_files_unchanged':True,'background_four_corners_exact':True,
        'normal_after_hit_max_RGB_error':maximum_reset_difference,'all_gif_frames_decoded':True,
        'limits':'Local preview plus inspected existing renderer path. No new Java code, no runtime integration/client test, no pixel parity to Minecraft colour management.'})
    print('DAMAGE_PREVIEW_VERIFIED',len(report['captures']),'frames; reset RGB error',maximum_reset_difference)


if __name__=='__main__':main()
