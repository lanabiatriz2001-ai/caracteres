#!/usr/bin/env python3
# 3D v2 — ícones 3D "matte" estilo 3dicons: objeto extrudado + faces com bevel/inflate
# (mapa de altura via distance-transform -> normais -> sombreamento) + sombra de contato.
# Uso: python3 make_3d_v2.py <input.json> <outdir>
#   input.json = [{"slug","icon","color","label","kw"}...]  -> grava <slug>.png (quantizado) + manifest.json
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

FONT = os.path.expanduser("~/Documents/FONTES/MaterialSymbolsOutlined_Filled-Bold.ttf")
CPTS = "/Users/lanab/Downloads/material-design-icons-master 2/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"

cp = {}
for line in open(CPTS):
    p = line.split()
    if len(p) == 2: cp[p[0]] = int(p[1], 16)

def hx(h): h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16))
def lerp(a,b,t): return tuple(int(round(a[i]+(b[i]-a[i])*t)) for i in range(3))
def lighten(c,f): return lerp(c,(255,255,255),f)
def darken(c,f):  return lerp(c,(0,0,0),f)

C   = 640
OUTSZ = 300
LIGHT = np.array([-0.42,-0.58,0.70]); LIGHT/=np.linalg.norm(LIGHT)

def glyph_mask(cpv, px):
    f = ImageFont.truetype(FONT, px)
    im = Image.new("L",(C,C),0)
    ImageDraw.Draw(im).text((C//2,C//2), chr(cpv), font=f, fill=255, anchor="mm")
    return np.asarray(im,dtype=np.float32)/255.0

def shade_top(mask, base):
    solid = mask>0.4
    if not solid.any(): return None
    dist = ndimage.distance_transform_edt(solid).astype(np.float32)
    R = max(8.0, dist.max()*0.62)
    t = np.clip(dist/R, 0, 1)
    h = np.sqrt(np.clip(1-(1-t)**2, 0, 1))
    h = ndimage.gaussian_filter(h, sigma=C*0.006)
    hs = h*(R*1.15)
    gy,gx = np.gradient(hs)
    nz = np.ones_like(hs)
    ln = np.sqrt(gx*gx+gy*gy+nz*nz)+1e-6
    nx,ny,nzn = -gx/ln,-gy/ln,nz/ln
    diff = np.clip(nx*LIGHT[0]+ny*LIGHT[1]+nzn*LIGHT[2],0,1)
    ao   = np.clip(0.52+0.48*np.clip(t*1.6,0,1),0,1)
    shade= np.clip(0.42+0.86*diff,0,1.3)*ao
    V=np.array([0,0,1.0]); Hh=(LIGHT+V); Hh/=np.linalg.norm(Hh)
    spec=np.clip(nx*Hh[0]+ny*Hh[1]+nzn*Hh[2],0,1)**28 * 0.30
    b=np.array(base,dtype=np.float32)/255.0
    rgb=np.clip(b[None,None,:]*shade[...,None]+spec[...,None],0,1)
    rgba=np.dstack([rgb, mask]).clip(0,1)
    return (rgba*255).astype(np.uint8)

def shift_int(a,dx,dy):
    out=np.zeros_like(a); H,W=a.shape
    ys0,ys1=max(0,dy),H+min(0,dy); yd0,yd1=max(0,-dy),H+min(0,-dy)
    xs0,xs1=max(0,dx),W+min(0,dx); xd0,xd1=max(0,-dx),W+min(0,-dx)
    out[ys0:ys1,xs0:xs1]=a[yd0:yd1,xd0:xd1]
    return out

def make_img(icon, base, depth=0.085, ddir=(0.55,0.80)):
    if icon not in cp: return None
    if isinstance(base,str): base=hx(base)
    px=int(C*0.60)
    mask=glyph_mask(cp[icon],px)
    if mask.max()<0.1: return None
    top=shade_top(mask,base)
    if top is None: return None
    D=int(C*depth); ux,uy=ddir
    body=np.zeros_like(mask)
    for k in range(1,D+1):
        body=np.maximum(body, shift_int(mask, int(round(k*ux)), int(round(k*uy))))
    side_top=np.array(darken(base,0.28),dtype=np.float32)/255.0
    side_bot=np.array(darken(base,0.46),dtype=np.float32)/255.0
    yv=np.linspace(0,1,C)[:,None,None]
    side_rgb=side_top[None,None,:]*(1-yv)+side_bot[None,None,:]*yv
    side_rgb=np.broadcast_to(side_rgb,(C,C,3))
    body_rgba=(np.dstack([side_rgb, body])*255).astype(np.uint8)
    PAD=int(C*0.16); W=C+2*PAD
    canvas=Image.new("RGBA",(W,W),(0,0,0,0))
    full=np.maximum(mask,body)
    sh=Image.fromarray((full*255).astype(np.uint8))
    sh=sh.resize((W,int(W*0.5)),Image.LANCZOS)
    shimg=Image.new("L",(W,W),0); shimg.paste(sh,(0,int(W*0.42)))
    shimg=shimg.filter(ImageFilter.GaussianBlur(C*0.03))
    sha=np.asarray(shimg,dtype=np.float32)/255.0*0.42
    shl=Image.fromarray((np.dstack([np.zeros((W,W,3)),sha])*255).astype(np.uint8))
    canvas.alpha_composite(shl)
    canvas.alpha_composite(Image.fromarray(body_rgba),(PAD,PAD))
    canvas.alpha_composite(Image.fromarray(top),(PAD,PAD))
    out=canvas.resize((int(W*OUTSZ/C),int(W*OUTSZ/C)),Image.LANCZOS)
    b=out.getbbox()
    if b: out=out.crop(b)
    return out

def quantize_save(img, path, side=240, colors=200):
    im=img.convert("RGBA")
    w,h=im.size; s=side/max(w,h)
    im=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
    q=im.quantize(colors=colors,method=Image.FASTOCTREE,dither=Image.FLOYDSTEINBERG)
    q.save(path,optimize=True)

def run_json(inp, outdir, sheet_path=None):
    os.makedirs(outdir,exist_ok=True)
    items=json.load(open(inp))
    man=[]; miss=[]; thumbs=[]
    for it in items:
        img=make_img(it["icon"], it["color"])
        if img is None: miss.append(f'{it["slug"]}({it["icon"]})'); continue
        quantize_save(img, os.path.join(outdir, it["slug"]+".png"))
        man.append({"file":it["slug"]+".png","label":it["label"],"kw":it.get("kw","")})
        if sheet_path and len(thumbs)<24: thumbs.append(img)
    json.dump(man, open(os.path.join(outdir,"manifest.json"),"w"), ensure_ascii=False)
    print(f"{outdir}: {len(man)}/{len(items)} gerados")
    if miss: print("  faltou:", ", ".join(miss[:25]))
    if sheet_path and thumbs:
        cols=6; cell=150; rows=(len(thumbs)+cols-1)//cols
        s=Image.new("RGBA",(cols*cell,rows*cell),(244,240,232,255))
        for k,o in enumerate(thumbs):
            oo=o.copy(); oo.thumbnail((cell-16,cell-16),Image.LANCZOS)
            r,cc=divmod(k,cols); s.alpha_composite(oo,(cc*cell+(cell-oo.width)//2,r*cell+(cell-oo.height)//2))
        s.convert("RGB").save(sheet_path)
    return len(man)

if __name__=="__main__":
    if len(sys.argv)>=3:
        sheet = sys.argv[3] if len(sys.argv)>3 else None
        run_json(sys.argv[1], sys.argv[2], sheet)
    else:
        print("uso: python3 make_3d_v2.py <input.json> <outdir> [sheet.png]")
