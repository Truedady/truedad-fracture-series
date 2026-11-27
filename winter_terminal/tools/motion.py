import sys, subprocess, numpy as np
path, fps = sys.argv[1], sys.argv[2]
W,H=640,360
p=subprocess.Popen(["ffmpeg","-v","error","-i",path,"-vf",f"fps={fps},scale={W}:{H}","-pix_fmt","gray","-f","rawvideo","-"],stdout=subprocess.PIPE)
prev=None; ref=None; out=[]
win=np.outer(np.hanning(120),np.hanning(400))
def shift(a,b):
    A=np.fft.fft2(a*win); B=np.fft.fft2(b*win)
    R=A*np.conj(B); R/=np.abs(R)+1e-9
    r=np.fft.ifft2(R).real
    # subpixel via upsample peak neighborhood
    y,x=np.unravel_index(r.argmax(),r.shape)
    def sp(c,l,rr): 
        d=(l-rr)/(2*(l-2*c+rr)+1e-9); return d
    dy=sp(r[y,x],r[(y-1)%r.shape[0],x],r[(y+1)%r.shape[0],x]); dx=sp(r[y,x],r[y,(x-1)%r.shape[1]],r[y,(x+1)%r.shape[1]])
    y=y if y<r.shape[0]//2 else y-r.shape[0]; x=x if x<r.shape[1]//2 else x-r.shape[1]
    return y+dy, x+dx
i=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    f=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32)
    crop=f[100:220,120:520]   # desk area, above UI panel
    if ref is None: ref=crop
    dy,dx=shift(crop,ref)
    d = 0 if prev is None else np.abs(crop-prev).mean()
    out.append((i,dx*4,dy*4,d)); prev=crop; i+=1
a=np.array(out)
print("frames",len(a))
print("abs shift vs first frame (px @2560): x mean %.2f max %.2f | y mean %.2f max %.2f"%(np.abs(a[:,1]).mean(),np.abs(a[:,1]).max(),np.abs(a[:,2]).mean(),np.abs(a[:,2]).max()))
jx=np.abs(np.diff(a[:,1])); jy=np.abs(np.diff(a[:,2]))
print("frame-to-frame jump: x mean %.2f max %.2f | y mean %.2f max %.2f"%(jx.mean(),jx.max(),jy.mean(),jy.max()))
print("mean abs pixel diff between frames %.2f"%a[1:,3].mean())
print("first 30 (dx,dy):", " ".join("%.1f,%.1f"%(r[1],r[2]) for r in a[:30]))
