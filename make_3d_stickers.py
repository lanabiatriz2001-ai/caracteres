#!/usr/bin/env python3
# Stickers 3D (estilo "emoji 3D" brilhante): esfera com gradiente + sombra + brilho especular,
# ícone Material Symbols (Filled) branco em relevo. PNG transparente p/ resumos no Freenotes.
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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

OUTSZ = 256
SS = 4                      # supersample
D = OUTSZ*SS               # esfera
PAD = int(D*0.11)          # espaço p/ sombra
W = D + PAD*2

def vgrad(size, top, bot):
    g = Image.new("RGB",(1,size))
    px = g.load()
    for y in range(size):
        px[0,y] = lerp(top,bot,y/(size-1))
    return g.resize((size,size))

def sphere(color):
    base = hx(color)
    img = Image.new("RGBA",(W,W),(0,0,0,0))
    cx = W//2; cy = PAD + D//2

    # 1) sombra projetada
    sh = Image.new("RGBA",(W,W),(0,0,0,0))
    ds = ImageDraw.Draw(sh)
    sy = PAD + int(D*0.60)
    ds.ellipse([cx-D//2, sy, cx+D//2, sy+int(D*0.62)], fill=(0,0,0,120))
    sh = sh.filter(ImageFilter.GaussianBlur(D*0.05))
    img.alpha_composite(sh)

    # 2) esfera: gradiente vertical (topo claro -> base escura) recortado por círculo
    grad = vgrad(D, lighten(base,0.34), darken(base,0.34)).convert("RGBA")
    mask = Image.new("L",(D,D),0)
    ImageDraw.Draw(mask).ellipse([0,0,D-1,D-1], fill=255)
    grad.putalpha(mask)
    img.alpha_composite(grad, (cx-D//2, cy-D//2))

    # 3) oclusão de ambiente na base (aro escuro inferior)
    ao = Image.new("RGBA",(W,W),(0,0,0,0))
    da = ImageDraw.Draw(ao)
    da.ellipse([cx-D//2, cy-D//2, cx+D//2, cy+D//2], outline=darken(base,0.55)+(150,), width=int(D*0.03))
    ao = ao.filter(ImageFilter.GaussianBlur(D*0.02))
    aom = Image.new("L",(W,W),0)
    ImageDraw.Draw(aom).ellipse([cx-D//2, cy-D//2, cx+D//2, cy+D//2], fill=255)
    img.alpha_composite(Image.composite(ao,Image.new("RGBA",(W,W),(0,0,0,0)),aom))

    # 4) brilho especular grande (glossy) na parte de cima
    hl = Image.new("RGBA",(W,W),(0,0,0,0))
    dh = ImageDraw.Draw(hl)
    hw,hh = int(D*0.62), int(D*0.40)
    hxx, hyy = cx, cy-int(D*0.20)
    dh.ellipse([hxx-hw//2, hyy-hh//2, hxx+hw//2, hyy+hh//2], fill=(255,255,255,150))
    hl = hl.filter(ImageFilter.GaussianBlur(D*0.045))
    # recorta o brilho ao disco
    dm = Image.new("L",(W,W),0)
    ImageDraw.Draw(dm).ellipse([cx-D//2+int(D*0.02), cy-D//2+int(D*0.02), cx+D//2-int(D*0.02), cy+D//2-int(D*0.02)], fill=255)
    img.alpha_composite(Image.composite(hl,Image.new("RGBA",(W,W),(0,0,0,0)),dm))

    # 5) glint pequeno e nítido
    gl = Image.new("RGBA",(W,W),(0,0,0,0))
    dg = ImageDraw.Draw(gl)
    gw,gh = int(D*0.20), int(D*0.12)
    gx,gy = cx-int(D*0.16), cy-int(D*0.28)
    dg.ellipse([gx-gw//2, gy-gh//2, gx+gw//2, gy+gh//2], fill=(255,255,255,220))
    gl = gl.filter(ImageFilter.GaussianBlur(D*0.012))
    img.alpha_composite(Image.composite(gl,Image.new("RGBA",(W,W),(0,0,0,0)),dm))
    return img, (cx,cy)

def glyph_img(cpv, size):
    f = ImageFont.truetype(FONT, size)
    t = Image.new("RGBA",(size*2,size*2),(0,0,0,0))
    ImageDraw.Draw(t).text((size,size), chr(cpv), font=f, fill=(255,255,255,255), anchor="mm")
    b = t.getbbox()
    return t.crop(b) if b else t

def make(name, icon, color):
    if icon not in cp: return None
    img,(cx,cy) = sphere(color)
    g = glyph_img(cp[icon], int(D*0.52))
    # sombra do ícone (relevo)
    sh = Image.new("RGBA",img.size,(0,0,0,0))
    gs = g.copy()
    # tinge de escuro p/ sombra
    dark = Image.new("RGBA",g.size,(0,0,0,0))
    dm = g.split()[3]
    dark.putalpha(dm.point(lambda a:int(a*0.45)))
    gx = cx-g.width//2; gy = cy-g.height//2
    sh.alpha_composite(dark,(gx, gy+int(D*0.02)))
    sh = sh.filter(ImageFilter.GaussianBlur(D*0.012))
    img.alpha_composite(sh)
    img.alpha_composite(g,(gx,gy))
    out = img.resize((OUTSZ+PAD*2//SS, OUTSZ+PAD*2//SS), Image.LANCZOS) if False else img.resize((W//SS, W//SS), Image.LANCZOS)
    b = out.getbbox()
    if b: out = out.crop(b)
    out.save(os.path.join(OUT, name+".png"))
    return out

# conjunto curado p/ resumos (nome_arquivo, ícone Material, cor, palavras-chave)
ICONS = [
 # fluxo / setas
 ("seta_direita","arrow_forward","#3B82F6","seta direita logo então portanto"),
 ("seta_cima","arrow_upward","#22C55E","seta cima sobe aumenta"),
 ("seta_baixo","arrow_downward","#EF4444","seta baixo desce diminui"),
 ("sobe","trending_up","#16A34A","tendencia sobe cresce alta"),
 ("desce","trending_down","#DC2626","tendencia desce cai baixa"),
 ("troca","swap_horiz","#6366F1","troca troca compara versus"),
 ("volta","undo","#64748B","voltar desfazer anterior"),
 ("proximo","east","#0EA5E9","proximo avancar continua"),
 # marcações
 ("check","check_circle","#22C55E","certo ok correto sim feito"),
 ("feito","task_alt","#15803D","feito concluido pronto done"),
 ("erro","cancel","#EF4444","errado nao x incorreto falso"),
 ("bloqueado","block","#6B7280","proibido bloqueado nao pode"),
 ("verdadeiro","verified","#0D9488","verdadeiro verificado confirmado"),
 ("duvida","help","#F59E0B","duvida pergunta questao ajuda"),
 ("feito_tudo","done_all","#0891B2","tudo feito completo revisado"),
 # alertas
 ("atencao","warning","#F59E0B","atencao cuidado alerta"),
 ("importante","priority_high","#EF4444","importante urgente prioridade"),
 ("cuidado","report","#DC2626","cuidado perigo problema"),
 ("cai_muito","local_fire_department","#F97316","cai muito quente prova hot"),
 ("novo","new_releases","#EC4899","novo novidade recente"),
 ("aviso","campaign","#2563EB","aviso anuncio comunicado"),
 # estudo / direito
 ("dica","lightbulb","#EAB308","dica ideia insight"),
 ("macete","tips_and_updates","#22C55E","macete truque atalho"),
 ("estrela","star","#F59E0B","estrela favorito destaque"),
 ("chave","key","#B45309","chave ponto chave essencial"),
 ("fixar","push_pin","#EC4899","fixar lembrar pin"),
 ("marcador","bookmark","#E11D48","marcador salvar bookmark"),
 ("decoreba","psychology","#8B5CF6","decoreba memorizar mente"),
 ("livro","menu_book","#0F766E","livro doutrina leitura"),
 ("resumo","summarize","#2563EB","resumo sintese resumir"),
 ("escola","school","#4F46E5","escola aula estudo faculdade"),
 ("balanca","balance","#7C3AED","balanca justica jurisprudencia"),
 ("lei","gavel","#1E3A8A","lei martelo julgamento sentenca"),
 ("tribunal","account_balance","#1D4ED8","tribunal stf stj corte"),
 ("prazo","schedule","#F97316","prazo tempo relogio deadline"),
 ("historia","history","#0891B2","historia revisar recente tempo"),
 ("alvo","ads_click","#DC2626","alvo objetivo foco meta"),
 ("coracao","favorite","#F43F5E","coracao amor gosto"),
 ("raio","bolt","#EAB308","raio rapido energia poder"),
 ("foguete","rocket_launch","#6366F1","foguete lancar comecar rapido"),
 ("trofeu","emoji_events","#D97706","trofeu premio vitoria melhor"),
 ("grifar","edit","#CA8A04","grifar marcar editar anotar"),
 ("citacao","format_quote","#0284C7","citacao aspas quote transcricao"),
 ("lista","checklist","#3B82F6","lista checklist itens tarefas"),
 ("prova","quiz","#4338CA","prova questao teste exame"),
]

if __name__ == "__main__":
    saved, missing, made = 0, [], []
    for n,i,c,kw in ICONS:
        o=make(n,i,c)
        if o is None: missing.append(f"{n}({i})")
        else: saved+=1; made.append((n,o))
    print(f"stickers 3D: {saved}/{len(ICONS)} -> {OUT}")
    if missing: print("ícones não achados:", ", ".join(missing))
    # contact sheet (primeiros 15) p/ inspeção
    imgs=made[:15]
    if imgs:
        cell=160; cols=5; rows=(len(imgs)+cols-1)//cols
        sheet=Image.new("RGBA",(cols*cell,rows*cell),(240,236,228,255))
        for k,(n,o) in enumerate(imgs):
            oo=o.copy(); oo.thumbnail((cell-22,cell-22),Image.LANCZOS)
            r,cc=divmod(k,cols)
            sheet.alpha_composite(oo,(cc*cell+(cell-oo.width)//2, r*cell+(cell-oo.height)//2))
        sheet.convert("RGB").save("/tmp/3d_sample.png")
        print("amostra -> /tmp/3d_sample.png")
