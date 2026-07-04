#!/usr/bin/env python3
# Etiquetas (selo: ícone + palavra) JSON-driven, PNG transparente quantizado + manifest.json
# Uso: python3 make_badges_json.py <input.json> <outdir>
#   input.json = [{"slug","icon","color","label","kw"}...]
import os, sys, json, unicodedata
from PIL import Image, ImageDraw, ImageFont

MAT  = os.path.expanduser("~/Documents/FONTES/MaterialSymbolsOutlined_Filled-Bold.ttf")
TXTF = os.path.expanduser("~/Documents/FONTES/Inter_24pt-Bold.ttf")
CPTS = "/Users/lanab/Downloads/material-design-icons-master 2/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"

cp = {}
for line in open(CPTS):
    p = line.split()
    if len(p) == 2: cp[p[0]] = int(p[1], 16)

S=2; IC=54*S; TS=42*S; PADX,GAP,VPAD=32*S,16*S,18*S
WHITE=(255,255,255,255)
txtfont=ImageFont.truetype(TXTF,TS); iconfont=ImageFont.truetype(MAT,IC)
def hx(h): h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)

def glyph(cpv):
    t=Image.new("RGBA",(IC*2,IC*2),(0,0,0,0))
    ImageDraw.Draw(t).text((IC,IC),chr(cpv),font=iconfont,fill=WHITE,anchor="mm")
    b=t.getbbox(); return t.crop(b) if b else t

def badge_img(word, icon, color):
    if icon not in cp: return None
    tb=txtfont.getbbox(word); tw,th=tb[2]-tb[0],tb[3]-tb[1]
    H=max(IC,th)+2*VPAD; W=PADX+IC+GAP+tw+PADX
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle([0,0,W-1,H-1],radius=H//2,fill=hx(color))
    g=glyph(cp[icon]); img.paste(g,(PADX+(IC-g.width)//2,(H-g.height)//2),g)
    d.text((PADX+IC+GAP,H//2),word,font=txtfont,fill=WHITE,anchor="lm")
    return img

def quantize_save(img,path,h=72,colors=64):
    w0,h0=img.size; s=h/h0
    im=img.resize((max(1,int(w0*s)),h),Image.LANCZOS)
    q=im.quantize(colors=colors,method=Image.FASTOCTREE,dither=Image.NONE)
    q.save(path,optimize=True)

def run_json(inp,outdir):
    os.makedirs(outdir,exist_ok=True)
    items=json.load(open(inp)); man=[]; miss=[]
    for it in items:
        img=badge_img(it["label"],it["icon"],it["color"])
        if img is None: miss.append(f'{it["slug"]}({it["icon"]})'); continue
        quantize_save(img,os.path.join(outdir,it["slug"]+".png"))
        man.append({"file":it["slug"]+".png","label":it["label"],"kw":it.get("kw","")})
    json.dump(man,open(os.path.join(outdir,"manifest.json"),"w"),ensure_ascii=False)
    print(f"{outdir}: {len(man)}/{len(items)} etiquetas")
    if miss: print("  faltou:", ", ".join(miss[:25]))
    return len(man)

if __name__=="__main__":
    if len(sys.argv)>=3: run_json(sys.argv[1],sys.argv[2])
    else: print("uso: python3 make_badges_json.py <input.json> <outdir>")
