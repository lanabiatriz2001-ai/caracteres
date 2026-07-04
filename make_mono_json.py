#!/usr/bin/env python3
# Ícones MONO (normais): glifo Material Symbol em cor única (carvão) no transparente. JSON-driven + manifest.
# Uso: python3 make_mono_json.py <input.json> <outdir> [sheet.png] [hexcor]
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.expanduser("~/Documents/FONTES/MaterialSymbolsOutlined_Filled-Bold.ttf")
CPTS = "/Users/lanab/Downloads/material-design-icons-master 2/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"
cp = {}
for line in open(CPTS):
    p=line.split()
    if len(p)==2: cp[p[0]]=int(p[1],16)

def hx(h): h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)

SS=3; SZ=200*SS; ICON=int(SZ*0.86)
iconfont=ImageFont.truetype(FONT,ICON)

def mono_img(icon, color):
    if icon not in cp: return None
    t=Image.new("RGBA",(SZ,SZ),(0,0,0,0))
    ImageDraw.Draw(t).text((SZ//2,SZ//2),chr(cp[icon]),font=iconfont,fill=color,anchor="mm")
    b=t.getbbox()
    if b is None: return None
    return t.crop(b)

def quantize_save(img,path,side=176,colors=16):
    w,h=img.size; s=side/max(w,h)
    im=img.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
    q=im.quantize(colors=colors,method=Image.FASTOCTREE,dither=Image.NONE)
    q.save(path,optimize=True)

def run_json(inp,outdir,sheet=None,color="#2A2A2E"):
    os.makedirs(outdir,exist_ok=True)
    col=hx(color)
    items=json.load(open(inp)); man=[]; miss=[]; thumbs=[]
    for it in items:
        img=mono_img(it["icon"],col)
        if img is None: miss.append(f'{it["slug"]}({it["icon"]})'); continue
        quantize_save(img,os.path.join(outdir,it["slug"]+".png"))
        man.append({"file":it["slug"]+".png","label":it["label"],"kw":it.get("kw","")})
        if sheet and len(thumbs)<24: thumbs.append(img)
    json.dump(man,open(os.path.join(outdir,"manifest.json"),"w"),ensure_ascii=False)
    print(f"{outdir}: {len(man)}/{len(items)} mono")
    if miss: print("  faltou:", ", ".join(miss[:25]))
    if sheet and thumbs:
        cols=6; cell=120; rows=(len(thumbs)+cols-1)//cols
        s=Image.new("RGBA",(cols*cell,rows*cell),(250,248,244,255))
        for k,o in enumerate(thumbs):
            oo=o.copy(); oo.thumbnail((cell-24,cell-24),Image.LANCZOS)
            r,cc=divmod(k,cols); s.alpha_composite(oo,(cc*cell+(cell-oo.width)//2,r*cell+(cell-oo.height)//2))
        s.convert("RGB").save(sheet)
    return len(man)

if __name__=="__main__":
    if len(sys.argv)>=3:
        run_json(sys.argv[1],sys.argv[2], sys.argv[3] if len(sys.argv)>3 else None,
                 sys.argv[4] if len(sys.argv)>4 else "#2A2A2E")
    else: print("uso: python3 make_mono_json.py <input.json> <outdir> [sheet.png] [hexcor]")
