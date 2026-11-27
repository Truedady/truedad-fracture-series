"""Place every cutout into identical tiles/stages: same frame, same margins."""
import numpy as np, glob, os
from PIL import Image, ImageFilter
def bg(w,h):
    y=np.linspace(0,1,h)[:,None]; x=np.linspace(-1,1,w)[None,:]
    top=np.array([150,152,156.]); bot=np.array([96,98,103.])
    base=top*(1-y[...,None])+bot*y[...,None]
    r=np.sqrt((x*0.8)**2+((y-0.45)*1.6)**2)
    base=base*(1.08-0.18*np.clip(r,0,1))[...,None]
    return Image.fromarray(np.clip(base,0,255).astype(np.uint8))
def place(cut,W,H,fw,fh):
    out=bg(W,H).convert('RGBA')
    c=cut.copy(); s=min(fw*W/c.width, fh*H/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
    x=(W-c.width)//2; y=(H-c.height)//2
    a=c.split()[3].point(lambda v:int(v*0.45))
    sh=Image.new('RGBA',c.size,(0,0,0,0)); sh.putalpha(a)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); lay.paste(sh,(x+int(W*0.006),y+int(H*0.03)),sh)
    out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(W*0.008)))
    out.alpha_composite(c,(x,y)); return out.convert('RGB')
os.makedirs('thumbs',exist_ok=True); os.makedirs('stage',exist_ok=True)
for f in sorted(glob.glob('cut/*.png')):
    i=os.path.basename(f)[:-4]
    if i.startswith('_'): continue
    c=Image.open(f)
    place(c,552,400,0.88,0.72).save(f'thumbs/{i}.png')
    place(c,2400,1016,0.86,0.70).save(f'stage/{i}.png')
