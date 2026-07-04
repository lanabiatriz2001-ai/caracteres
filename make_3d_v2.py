#!/usr/bin/env python3
# 3D v2 — ícones 3D "matte" estilo 3dicons: objeto extrudado + faces com bevel/inflate
# (mapa de altura via distance-transform -> normais -> sombreamento) + sombra de contato.
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

FONT = os.path.expanduser("~/Documents/FONTES/MaterialSymbolsOutlined_Filled-Bold.ttf")
CPTS = "/Users/lanab/Downloads/material-design-icons-master 2/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"
OUT  = os.path.expanduser("~/Downloads/Freenotes-3D")
os.makedirs(OUT, exist_ok=True)

cp = {}
for line in open(CPTS):
    p = line.split()
    if len(p) == 2: cp[p[0]] = int(p[1], 16)

def hx(h): h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16))
def lerp(a,b,t): return tuple(int(round(a[i]+(b[i]-a[i])*t)) for i in range(3))
def lighten(c,f): return lerp(c,(255,255,255),f)
def darken(c,f):  return lerp(c,(0,0,0),f)

C   = 680          # canvas do objeto (alta res)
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
    R = max(8.0, dist.max()*0.62)                 # raio do bevel ~ espessura do traço
    t = np.clip(dist/R, 0, 1)
    h = np.sqrt(np.clip(1-(1-t)**2, 0, 1))        # bevel arredondado nas bordas
    h = ndimage.gaussian_filter(h, sigma=C*0.006)
    hs = h*(R*1.15)
    gy,gx = np.gradient(hs)
    nz = np.ones_like(hs)
    ln = np.sqrt(gx*gx+gy*gy+nz*nz)+1e-6
    nx,ny,nzn = -gx/ln,-gy/ln,nz/ln
    diff = np.clip(nx*LIGHT[0]+ny*LIGHT[1]+nzn*LIGHT[2],0,1)
    ao   = np.clip(0.52+0.48*np.clip(t*1.6,0,1),0,1)   # bordas levemente mais escuras (oclusão)
    shade= np.clip(0.42+0.86*diff,0,1.3)*ao
    V=np.array([0,0,1.0]); Hh=(LIGHT+V); Hh/=np.linalg.norm(Hh)
    spec=np.clip(nx*Hh[0]+ny*Hh[1]+nzn*Hh[2],0,1)**28 * 0.30   # brilho suave (matte)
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

def make(name, icon, base, depth=0.085, ddir=(0.55,0.80)):
    if icon not in cp: return None
    if isinstance(base,str): base=hx(base)
    px=int(C*0.60)
    mask=glyph_mask(cp[icon],px)
    if mask.max()<0.1: return None
    top=shade_top(mask,base)
    if top is None: return None
    D=int(C*depth); ux,uy=ddir
    # corpo extrudado (união de silhuetas deslocadas) com gradiente lateral escuro
    body=np.zeros_like(mask)
    for k in range(1,D+1):
        body=np.maximum(body, shift_int(mask, int(round(k*ux)), int(round(k*uy))))
    side_top=np.array(darken(base,0.28),dtype=np.float32)/255.0
    side_bot=np.array(darken(base,0.46),dtype=np.float32)/255.0
    yv=np.linspace(0,1,C)[:,None,None]            # (C,1,1)
    side_rgb=side_top[None,None,:]*(1-yv)+side_bot[None,None,:]*yv   # (C,1,3)
    side_rgb=np.broadcast_to(side_rgb,(C,C,3))
    body_rgba=(np.dstack([side_rgb, body])*255).astype(np.uint8)

    PAD=int(C*0.16); W=C+2*PAD
    canvas=Image.new("RGBA",(W,W),(0,0,0,0))
    # sombra de contato (silhueta borrada, achatada, embaixo)
    full=np.maximum(mask,body)
    sh=Image.fromarray((full*255).astype(np.uint8),"L")
    sh=sh.resize((W,int(W*0.5)),Image.LANCZOS)
    shimg=Image.new("L",(W,W),0); shimg.paste(sh,(0,int(W*0.42)))
    shimg=shimg.filter(ImageFilter.GaussianBlur(C*0.03))
    sha=np.asarray(shimg,dtype=np.float32)/255.0*0.42
    shl=Image.fromarray((np.dstack([np.zeros((W,W,3)),sha])*255).astype(np.uint8),"RGBA")
    canvas.alpha_composite(shl)
    # corpo (deslocado p/ trás/baixo) e face de topo
    canvas.alpha_composite(Image.fromarray(body_rgba,"RGBA"),(PAD,PAD))
    canvas.alpha_composite(Image.fromarray(top,"RGBA"),(PAD,PAD))
    out=canvas.resize((int(W*OUTSZ/C), int(W*OUTSZ/C)),Image.LANCZOS)
    b=out.getbbox()
    if b: out=out.crop(b)
    out.save(os.path.join(OUT,name+".png"))
    return out

# ---- conjunto GERAL (mesmos nomes/cores da categoria 3D já integrada) ----
GENERAL=[
 ("seta_direita","arrow_forward","#3B82F6"),("seta_cima","arrow_upward","#22C55E"),
 ("seta_baixo","arrow_downward","#EF4444"),("sobe","trending_up","#16A34A"),
 ("desce","trending_down","#DC2626"),("troca","swap_horiz","#6366F1"),
 ("volta","undo","#64748B"),("proximo","east","#0EA5E9"),
 ("check","check_circle","#22C55E"),("feito","task_alt","#15803D"),
 ("erro","cancel","#EF4444"),("bloqueado","block","#6B7280"),
 ("verdadeiro","verified","#0D9488"),("duvida","help","#F59E0B"),
 ("feito_tudo","done_all","#0891B2"),("atencao","warning","#F59E0B"),
 ("importante","priority_high","#EF4444"),("cuidado","report","#DC2626"),
 ("cai_muito","local_fire_department","#F97316"),("novo","new_releases","#EC4899"),
 ("aviso","campaign","#2563EB"),("dica","lightbulb","#EAB308"),
 ("macete","tips_and_updates","#22C55E"),("estrela","star","#F59E0B"),
 ("chave","key","#B45309"),("fixar","push_pin","#EC4899"),
 ("marcador","bookmark","#E11D48"),("decoreba","psychology","#8B5CF6"),
 ("livro","menu_book","#0F766E"),("resumo","summarize","#2563EB"),
 ("escola","school","#4F46E5"),("balanca","balance","#7C3AED"),
 ("lei","gavel","#1E3A8A"),("tribunal","account_balance","#1D4ED8"),
 ("prazo","schedule","#F97316"),("historia","history","#0891B2"),
 ("alvo","ads_click","#DC2626"),("coracao","favorite","#F43F5E"),
 ("raio","bolt","#EAB308"),("foguete","rocket_launch","#6366F1"),
 ("trofeu","emoji_events","#D97706"),("grifar","edit","#CA8A04"),
 ("citacao","format_quote","#0284C7"),("lista","checklist","#3B82F6"),
 ("prova","quiz","#4338CA"),
]
# ---- conjunto JURÍDICO (Direito) ----
LAW=[
 ("dir_martelo","gavel","#5B4636","martelo juiz sentenca julgar"),
 ("dir_balanca","balance","#C99A2E","balanca justica equidade"),
 ("dir_tribunal","account_balance","#1E3A8A","tribunal forum stf stj corte"),
 ("dir_codigo","menu_book","#7F1D1D","codigo lei livro vade mecum"),
 ("dir_escudo","gpp_good","#166534","escudo garantia protecao seguranca"),
 ("dir_acordo","handshake","#0F766E","acordo contrato negocio pacto"),
 ("dir_diploma","history_edu","#B45309","diploma pergaminho oab formatura"),
 ("dir_contrato","description","#334155","contrato documento peticao"),
 ("dir_selo","verified","#B91C1C","selo autenticado firma reconhecida"),
 ("dir_medalha","workspace_premium","#CA8A04","medalha honra merito premio"),
 ("dir_digital","fingerprint","#4338CA","digital identidade prova pericia"),
 ("dir_policia","local_police","#1D4ED8","policia delegacia autoridade"),
 ("dir_voto","how_to_vote","#7C3AED","voto eleicao urna democracia"),
 ("dir_sigilo","lock","#374151","sigilo segredo confidencial"),
 ("dir_chave","key","#A16207","chave acesso solucao"),
 ("dir_prova","fact_check","#0E7490","prova checagem verificacao"),
 ("dir_partes","diversity_3","#9333EA","partes autor reu litigantes"),
 ("dir_apolice","policy","#155E75","apolice politica norma regulamento"),
 ("dir_caneta","stylus_note","#0369A1","caneta assinar redigir peticao"),
 ("dir_urgente","gpp_maybe","#DC2626","cautela ressalva pegadinha"),
]

def sheet(imgs, path, cols=5):
    if not imgs: return
    cell=170; rows=(len(imgs)+cols-1)//cols
    s=Image.new("RGBA",(cols*cell,rows*cell),(244,240,232,255))
    for k,(n,o) in enumerate(imgs):
        oo=o.copy(); oo.thumbnail((cell-18,cell-18),Image.LANCZOS)
        r,cc=divmod(k,cols); s.alpha_composite(oo,(cc*cell+(cell-oo.width)//2,r*cell+(cell-oo.height)//2))
    s.convert("RGB").save(path)

if __name__=="__main__":
    which = sys.argv[1] if len(sys.argv)>1 else "all"
    if which in ("all","general"):
        os.makedirs(OUT,exist_ok=True); g=[]; miss=[]
        for n,i,c in GENERAL:
            o=make(n,i,c)
            (g.append((n,o)) if o is not None else miss.append(n))
        print(f"GERAL: {len(g)}/{len(GENERAL)} -> {OUT}"); miss and print(" faltou:",miss)
        sheet(g[:15],"/tmp/3d_general.png")
    if which in ("all","law"):
        LOUT=os.path.expanduser("~/Downloads/Freenotes-3D-Direito"); os.makedirs(LOUT,exist_ok=True)
        global OUT2
        l=[]; miss=[]
        for n,i,c,kw in LAW:
            # salva no diretório jurídico
            saved=make(n,i,c)
            if saved is not None:
                saved.save(os.path.join(LOUT,n+".png")); l.append((n,saved))
            else: miss.append(f"{n}({i})")
        print(f"JURÍDICO: {len(l)}/{len(LAW)} -> {LOUT}"); miss and print(" faltou:",miss)
        sheet(l,"/tmp/3d_law.png")
