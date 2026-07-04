#!/usr/bin/env python3
# Ícones FLAT (planos): tile colorido arredondado + ícone branco centrado. JSON-driven + manifest.
# Uso: python3 make_flat_json.py <input.json> <outdir> [sheet.png]
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.expanduser("~/Documents/FONTES/MaterialSymbolsOutlined_Filled-Bold.ttf")
CPTS = "/Users/lanab/Downloads/material-design-icons-master 2/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"
cp = {}
for line in open(CPTS):
    p=line.split()
    if len(p)==2: cp[p[0]]=int(p[1],16)

def hx(h): h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)

SS=3; SZ=220*SS; RAD=int(SZ*0.235); ICON=int(SZ*0.58)
iconfont=ImageFont.truetype(FONT,ICON)

def glyph(cpv):
    t=Image.new("RGBA",(ICON*2,ICON*2),(0,0,0,0))
    ImageDraw.Draw(t).text((ICON,ICON),chr(cpv),font=iconfont,fill=(255,255,255,255),anchor="mm")
    b=t.getbbox(); return t.crop(b) if b else t

def flat_img(icon, color):
    if icon not in cp: return None
    img=Image.new("RGBA",(SZ,SZ),(0,0,0,0))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle([0,0,SZ-1,SZ-1],radius=RAD,fill=hx(color))
    g=glyph(cp[icon])
    if g.getbbox() is None: return None
    img.paste(g,((SZ-g.width)//2,(SZ-g.height)//2),g)
    return img

def quantize_save(img,path,side=200,colors=48):
    im=img.resize((side,side),Image.LANCZOS)
    q=im.quantize(colors=colors,method=Image.FASTOCTREE,dither=Image.NONE)
    q.save(path,optimize=True)

def run_json(inp,outdir,sheet=None):
    os.makedirs(outdir,exist_ok=True)
    items=json.load(open(inp)); man=[]; miss=[]; thumbs=[]
    for it in items:
        img=flat_img(it["icon"],it["color"])
        if img is None: miss.append(f'{it["slug"]}({it["icon"]})'); continue
        quantize_save(img,os.path.join(outdir,it["slug"]+".png"))
        man.append({"file":it["slug"]+".png","label":it["label"],"kw":it.get("kw","")})
        if sheet and len(thumbs)<24: thumbs.append(img)
    json.dump(man,open(os.path.join(outdir,"manifest.json"),"w"),ensure_ascii=False)
    print(f"{outdir}: {len(man)}/{len(items)} flat")
    if miss: print("  faltou:", ", ".join(miss[:25]))
    if sheet and thumbs:
        cols=6; cell=130; rows=(len(thumbs)+cols-1)//cols
        s=Image.new("RGBA",(cols*cell,rows*cell),(244,240,232,255))
        for k,o in enumerate(thumbs):
            oo=o.copy(); oo.thumbnail((cell-18,cell-18),Image.LANCZOS)
            r,cc=divmod(k,cols); s.alpha_composite(oo,(cc*cell+(cell-oo.width)//2,r*cell+(cell-oo.height)//2))
        s.convert("RGB").save(sheet)
    return len(man)

if __name__=="__main__":
    if len(sys.argv)>=3: run_json(sys.argv[1],sys.argv[2], sys.argv[3] if len(sys.argv)>3 else None)
    else: print("uso: python3 make_flat_json.py <input.json> <outdir> [sheet.png]")
