#!/usr/bin/env python3
# Picker de caracteres estilo macOS / SF Symbols, com importacao de fontes (HTML unico).
# Uso:  python3 build_picker.py          -> versao local completa (~/Downloads/CharPicker)
#       python3 build_picker.py public   -> versao publicavel, so fontes livres (~/Documents/caracteres)
import unicodedata, json, os, base64, struct, sys
PUBLIC = 'public' in sys.argv
# fontes comprovadamente redistribuiveis (Apache/OFL/MIT/dominio publico)
FREE = {"MaterialSymbolsOutlined-Regular.ttf","_MaterialSymbolsRounded-Regular.ttf","_MaterialSymbolsSharp-Regular.ttf",
        "_MaterialIcons-Regular.ttf","FontAwesome.otf","devicons-regular.ttf","octicons-regular.ttf",
        "CATPfeile.ttf","Arrows.ttf",
        "tabler-icons.ttf","Phosphor.ttf","bootstrap-icons.ttf",
        "NotoSansSymbols2-Regular.ttf"}  # Google Noto: OFL

CATS = [
    ("Rostos & emoção","😀", [(0x1F600,0x1F64F)]),
    ("Transporte",   "🚀", [(0x1F680,0x1F6FF)]),
    ("Símbolos",     "☀", [(0x2600,0x26FF)]),
    ("Pictogramas", "🎨", [(0x1F300,0x1F5FF),(0x1F900,0x1F9FF),(0x1FA70,0x1FAFF)]),
    ("Dingbats",     "✦", [(0x2700,0x27BF)]),
    ("Setas",        "→", "SETAS"),
    ("Marcadores",   "•", "MARCADORES"),
    ("Matematica",   "∑", [(0x2200,0x22FF),(0x2A00,0x2AFF),(0x27C0,0x27EF),(0x2300,0x23FF)]),
    ("Frações",      "½", [(0x00BC,0x00BE),(0x2044,0x2044),(0x2150,0x215F),(0x2189,0x2189),(0x2215,0x2215),(0x00B2,0x00B3),(0x00B9,0x00B9),(0x2070,0x209C)]),
    ("Romanos",      "Ⅹ", [(0x2160,0x2188)]),
    ("Números cercados","①", "CIRC_NUM"),
    ("Letras cercadas", "Ⓐ", "CIRC_LET"),
    ("Formas",       "◆", "FORMAS"),
    ("Caixas/Blocos","▦", [(0x2500,0x257F),(0x2580,0x259F)]),
    ("Sobrescritos", "ˣ", [(0x00AA,0x00AA),(0x00BA,0x00BA),(0x02B0,0x02FF),(0x1D2C,0x1D6A)]),
    ("Negrito",      "𝐀", "STY_BOLD"),
    ("Itálico",      "𝐴", "STY_ITALIC"),
    ("Sans-serif",   "𝖠", "STY_SANS"),
    ("Script/Cursiva","𝒜", "STY_SCRIPT"),
    ("Fraktur/Gótica","𝔄", "STY_FRAKTUR"),
    ("Caixa dupla",  "𝔸", "STY_DOUBLE"),
    ("Monoespaçada", "𝙰", "STY_MONO"),
    ("Editorial",    "§", [(0x00A7,0x00A7),(0x00A9,0x00A9),(0x00AB,0x00AB),(0x00AE,0x00AE),(0x00B0,0x00B0),(0x00B6,0x00B6),(0x00BB,0x00BB),(0x2100,0x214F)]),
    # só símbolos genuinamente legais (universais © ® ™ ✓ ☑ ⚔⚕ ⚐⚑ ☞ ficam nas categorias gerais)
    ("Jurídico",     "⚖", [(0x00A7,0x00A7),(0x00B6,0x00B6),(0x204B,0x204B),(0x2020,0x2021),(0x203B,0x203B),(0x2042,0x2042),(0x2116,0x2117),(0x2696,0x2696),(0x00AB,0x00AB),(0x00BB,0x00BB),(0x2039,0x203A),(0x2030,0x2030),(0x2032,0x2033),(0x2051,0x2051),(0x203D,0x203D)]),
    ("Moeda",        "€", [(0x20A0,0x20BF)]),
    ("Pontuacao",    "¶", [(0x2000,0x206F),(0x2E00,0x2E7F)]),
    ("Espaços",      "␣", "ESPACOS"),
    ("Braille",      "⠿", [(0x2800,0x28FF)]),
    ("Musica",       "♫", [(0x1D100,0x1D1FF),(0x2669,0x266F)]),
    ("Jogos",        "♟", [(0x2654,0x2667),(0x1F000,0x1F02F),(0x1F030,0x1F09F),(0x1F0A0,0x1F0FF),(0x2680,0x2685)]),
    ("Alquimia",     "⚗", [(0x1F700,0x1F77F)]),
    ("Grego",        "Ω", [(0x0370,0x03FF),(0x1F00,0x1FFF)]),
    ("Latim+",       "Á", [(0x0100,0x024F),(0x1E00,0x1EFF)]),
    ("Cirilico",     "Я", [(0x0400,0x04FF)]),
    ("Arabe",        "ع", [(0x0600,0x06FF)]),
    ("Hebraico",     "א", [(0x0590,0x05FF)]),
    ("Yijing/Kangxi","䷀", [(0x4DC0,0x4DFF),(0x2F00,0x2FDF)]),
    ("Yi",           "ꀀ", [(0xA000,0xA4CF)]),
    ("Vai",          "ꔀ", [(0xA500,0xA62B)]),
    ("Glagolitico",  "Ⰰ", [(0x2C00,0x2C5F)]),
    ("Copta",        "Ⲁ", [(0x2C80,0x2CFF)]),
    ("CJK (amostra)","字", [(0x4E00,0x4FFF)]),
]

def collect(ranges):
    out=[]
    for s,e in ranges:
        for cp in range(s,e+1):
            ch=chr(cp); cat=unicodedata.category(ch)
            if cat in ("Cc","Cn","Cs","Co"): continue
            name=unicodedata.name(ch,"")
            if not name and not (0x1F000<=cp<=0x1FAFF or 0x1D100<=cp<=0x1D1FF): continue
            if not name: name="U+%04X"%cp
            out.append([ch,name])
    return out

# ---------- categorias por TIPO (varredura pelo nome Unicode) ----------
# Cada símbolo vive num lugar só: o que "Setas"/"Marcadores"/"Formas" reivindicam
# some das categorias por bloco (Dingbats, Pictogramas, Pontuacao, ...).
def collect_kw(ranges,keywords):
    # \b evita falsos positivos (NARROW ≠ ARROW); ignora acentos combinantes — não servem soltos
    import re as _re
    return [it for it in collect(ranges)
            if any(_re.search(r'\b'+k,it[1]) for k in keywords) and unicodedata.category(it[0]) not in ("Mn","Me")]
_claimed=set()
def _claim(items):
    out=[]
    for ch,nm in items:
        if ch not in _claimed:
            _claimed.add(ch); out.append([ch,nm])
    return out
# marcadores de lista comuns que o nome Unicode não chama de BULLET
_BULLET_EXTRA=[0x00B7,0x25A0,0x25A1,0x25AA,0x25AB,0x25B8,0x25B9,0x25BA,0x25BB,0x25C2,0x25C3,
               0x25C6,0x25C7,0x25C8,0x25CB,0x25CE,0x25CF,0x261B,0x261E,0x2726,0x2727,0x2756,0x26AA,0x26AB]
_SPECIAL={}
_SPECIAL["SETAS"]=_claim(collect_kw([(0x2000,0x2BFF),(0x1F100,0x1F1AD),(0x1F300,0x1F5FF),(0x1F800,0x1F8FF),(0xFFE9,0xFFEC)],("ARROW","HARPOON")))
_SPECIAL["MARCADORES"]=_claim(collect_kw([(0x2000,0x29FF)],("BULLET",))
                              +[[chr(c),unicodedata.name(chr(c))] for c in _BULLET_EXTRA])
_SPECIAL["FORMAS"]=_claim(collect([(0x25A0,0x25FF),(0x2B00,0x2BFF)]))
# Estilizadas: parte o bloco Math Alphanumeric (1D400–1D7FF) por estilo de fonte
def _sty(nm):
    if 'SANS-SERIF' in nm: return "STY_SANS"
    if 'DOUBLE-STRUCK' in nm: return "STY_DOUBLE"
    if 'MONOSPACE' in nm: return "STY_MONO"
    if 'FRAKTUR' in nm: return "STY_FRAKTUR"
    if 'SCRIPT' in nm: return "STY_SCRIPT"
    if 'ITALIC' in nm: return "STY_ITALIC"   # inclui negrito itálico
    return "STY_BOLD"                        # negrito serifado (e resto)
for _ch,_nm in collect([(0x1D400,0x1D7FF)]):
    _SPECIAL.setdefault(_sty(_nm),[]).append([_ch,_nm])
# Circulados: separa números de letras
for _ch,_nm in collect([(0x2460,0x24FF),(0x2776,0x2793),(0x3251,0x325F),(0x32B1,0x32BF),(0x1F100,0x1F1AD)]):
    _SPECIAL.setdefault("CIRC_LET" if "LETTER" in _nm else "CIRC_NUM",[]).append([_ch,_nm])
# Espaços: recolhe os invisíveis (espaços tipográficos, largura zero, NBSP) que
# poluíam o início de "Pontuacao" com células em branco
_SPECIAL["ESPACOS"]=[it for it in collect([(0x00A0,0x00A0),(0x2000,0x206F),(0x2E00,0x2E7F)])
                     if unicodedata.category(it[0]) in ('Cf','Zs','Zl','Zp')]
KEEP_DUPES=set()  # nada é overlay: cada símbolo vive num lugar só

# posse: quando duas categorias pegam o mesmo glifo, o "dono" específico fica com ele.
# só afeta sobreposições reais; o resto segue a ordem natural do CATS.
_OWNERS=["Setas","Marcadores","Formas","Números cercados","Letras cercadas",
         "Espaços","Frações","Musica","Jogos","Jurídico"]
_PRIO={t:i for i,t in enumerate(_OWNERS)}
_pos={t:i for i,(t,_ic,_r) in enumerate(CATS)}
def _raw(ranges): return _SPECIAL.get(ranges,[]) if isinstance(ranges,str) else collect(ranges)
_owned=set(); _built={}
for title,icon,ranges in sorted(CATS, key=lambda c:_PRIO.get(c[0], 1000+_pos[c[0]])):
    items=_raw(ranges)
    if title not in KEEP_DUPES:  # Jurídico é overlay temático: não disputa nem cede
        items=[it for it in items if it[0] not in _owned]
        _owned.update(it[0] for it in items)
    _built[title]={"t":title,"ic":icon,"i":items}
data=[_built[t] for t,_ic,_r in CATS]  # exibe na ordem original do CATS
total=sum(len(c["i"]) for c in data)
# categorias jurídicas como GLIFOS da fonte Material Symbols embutida (padrão do app: mono, colorível)
_MSCP={}
try:
    for _l in open("/Users/lanab/Downloads/material-design-icons-master 2/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"):
        _p=_l.split()
        if len(_p)==2: _MSCP[_p[0]]=int(_p[1],16)
except FileNotFoundError: pass
_msavail=None
try:
    from fontTools.ttLib import TTFont as _TT
    _mf=_TT(os.path.expanduser("~/Documents/FONTES/MaterialSymbolsOutlined-Regular.ttf"))
    _msavail=set()
    for _tb in _mf["cmap"].tables: _msavail.update(_tb.cmap.keys())
    _mf.close()
except Exception: _msavail=None
# temáticas curadas primeiro; "Direito" por último recebe só o que sobra (evita duplicar)
LAWCATS=[("Justiça","♎","justica.json"),("Tribunal","🏛","tribunal.json"),
         ("Polícia","🛡","policia.json"),("Advocacia","§","advocacia.json"),
         ("Direito","⚖","direito.json")]
_lawdir=os.path.expanduser("~/Documents/caracteres/lawcats")
_lawseen=set()  # mutuamente exclusivas: 1ª da ordem ganha; "Direito" (último) fica com o resto
for _t,_ic,_fn in LAWCATS:
    _fp=os.path.join(_lawdir,_fn)
    if not (_MSCP and os.path.exists(_fp)): continue
    _its=[]
    for _e in json.load(open(_fp,encoding="utf-8")):
        _cp=_MSCP.get(_e.get("icon"))
        if _cp and (_msavail is None or _cp in _msavail):
            _ch=chr(_cp)
            if _ch not in _lawseen:
                _lawseen.add(_ch); _its.append([_ch, _e.get("label",_e.get("icon"))])
    if _its:
        data.append({"t":_t,"ic":_ic,"i":_its}); total+=len(_its)
DATA_JSON=json.dumps(data,ensure_ascii=False,separators=(",",":"))

# ---------- fontes embutidas (pasta FONTES) ----------
FOLDER="/Users/lanab/Documents/FONTES"
CURATED=[
 ("Material Symbols Outlined","MaterialSymbolsOutlined-Regular.ttf"),
 ("Material Symbols Rounded","_MaterialSymbolsRounded-Regular.ttf"),
 ("Material Symbols Sharp","_MaterialSymbolsSharp-Regular.ttf"),
 ("Material Icons (clássico)","_MaterialIcons-Regular.ttf"),
 ("Font Awesome","FontAwesome.otf"),
 ("Devicons","devicons-regular.ttf"),
 ("Octicons","octicons-regular.ttf"),
 ("Pomicons","pomicons-regular.ttf"),
 ("Programming Languages","programming-languages.ttf"),
 ("Tabler Icons","tabler-icons.ttf"),
 ("Phosphor","Phosphor.ttf"),
 ("Bootstrap Icons","bootstrap-icons.ttf"),
 ("Estudo Símbolos","EstudoSimbolos.ttf"),
 ("Document Symbols","DocumentSymbols.ttf"),
 ("Check Icons","_CheckIcons.ttf"),
 ("Calendar Symbols","CalendarSymbolWizard-Regular.ttf"),
 ("Lana Icons","LanaIcons-Regular.ttf"),
 ("Byom Icons","Byom-Icons-Trial.ttf"),
 ("Font 90 Icons","_Font 90 Icons.ttf"),
 ("KG Flavor & Frames","_KGFlavorAndFramesThree.ttf"),
 ("Garlic Salt Extras","_GarlicSaltExtras-Regular.otf"),
 ("Hussar Motorway","HussarMotorway.otf"),
 ("Symbola","Symbola.ttf"),
 ("Noto Sans Symbols 2","NotoSansSymbols2-Regular.ttf"),
 ("Setas — Arrows","Arrows.ttf"),
 ("Setas — 4rrows","4rrows.otf"),
 ("Setas — PW New Arrows","PWNewArrows.ttf"),
 ("Setas — Peax Webdesign","PeaxWebdesignarrows.ttf"),
 ("Setas — CAT Pfeile","CATPfeile.ttf"),
 ("Setas — Follow The Arrow","FollowTheArrow.ttf"),
 ("Setas — Arrow Symbols","Arrow Symbols 1 2.ttf"),
]
def font_cps(path):
    try:d=open(path,'rb').read()
    except:return []
    try:
        off=struct.unpack('>I',d[12:16])[0] if d[:4]==b'ttcf' else 0
        numT=struct.unpack('>H',d[off+4:off+6])[0]; rec=off+12; co=None
        for i in range(numT):
            if d[rec:rec+4]==b'cmap': co=struct.unpack('>I',d[rec+8:rec+12])[0]
            rec+=16
        if co is None:return []
        n=struct.unpack('>H',d[co+2:co+4])[0]; best=None;bf=-1
        for i in range(n):
            so=struct.unpack('>I',d[co+8+i*8:co+12+i*8])[0]; fmt=struct.unpack('>H',d[co+so:co+so+2])[0]
            if fmt==12:best=co+so;bf=12
            elif fmt==4 and bf<4:best=co+so;bf=4
        if best is None:return []
        cps=set()
        if bf==12:
            ng=struct.unpack('>I',d[best+12:best+16])[0];p=best+16
            for g in range(ng):
                s,e,sg=struct.unpack('>III',d[p:p+12]);p+=12
                if e-s<20000:cps.update(range(s,e+1))
        else:
            segX2=struct.unpack('>H',d[best+6:best+8])[0];seg=segX2//2
            endo=best+14;starto=endo+segX2+2
            ends=struct.unpack('>%dH'%seg,d[endo:endo+segX2]);starts=struct.unpack('>%dH'%seg,d[starto:starto+segX2])
            for s,e in zip(starts,ends):
                if s!=0xFFFF:cps.update(range(s,e+1))
        return sorted(c for c in cps if c>=0x20 and c!=0x7F)[:6000]
    except:return []
def lbl(cp):
    try: nm=unicodedata.name(chr(cp))
    except ValueError: nm=''
    if nm: return nm
    if 0xE000<=cp<=0xF8FF or cp>=0xF0000: return 'Ícone · U+%04X'%cp
    return 'U+%04X'%cp
if PUBLIC:
    CURATED=[(l,f) for (l,f) in CURATED if f in FREE]
bundled=[]; faces=[]; emb_kb=0
for k,(label,fn) in enumerate(CURATED):
    p=os.path.join(FOLDER,fn)
    if not os.path.exists(p): continue
    cps=font_cps(p)
    if not cps: continue
    fam='bf%d'%k
    b=open(p,'rb').read(); emb_kb+=len(b)//1024
    mime='font/otf' if fn.lower().endswith('.otf') else 'font/ttf'
    faces.append('@font-face{font-family:%s;src:url(data:%s;base64,%s);}'%(fam,mime,base64.b64encode(b).decode()))
    bundled.append({"t":label,"fam":fam,"items":[[chr(c),lbl(c)] for c in cps]})
FONTFACE_CSS="\n".join(faces)
BUNDLED_JSON=json.dumps(bundled,ensure_ascii=False,separators=(",",":"))

# ---------- etiquetas (selos PNG p/ resumos) ----------
BADGE_DIR = os.path.expanduser("~/Downloads/Freenotes-Badges")
BADGE_LIST = [("ATENÇÃO","atencao.png"),("CUIDADO","cuidado.png"),("IMPORTANTE","importante.png"),
 ("PEGADINHA","pegadinha.png"),("DICA","dica.png"),("MACETE","macete.png"),("REGRA","regra.png"),
 ("EXCEÇÃO","excecao.png"),("LEI SECA","lei_seca.png"),("JURISPRUDÊNCIA","jurisprudencia.png"),
 ("SÚMULA","sumula.png"),("PRAZO","prazo.png"),("DECOREBA","decoreba.png"),("RESUMO","resumo.png"),
 ("CONCEITO","conceito.png"),("DOUTRINA","doutrina.png"),("LEMBRAR","lembrar.png"),
 ("NÃO CONFUNDIR","nao_confundir.png"),("REVISAR","revisar.png"),("PROVA","prova.png"),
 ("VERDADEIRO","verdadeiro.png"),("FALSO","falso.png"),("EXEMPLO","exemplo.png"),("VIDE","vide.png"),
 ("RECURSO","recurso.png"),("TEORIA","teoria.png"),("PRÁTICA","pratica.png"),("TODO","todo.png"),
 ("FEITO","feito.png"),("DÚVIDA","duvida.png"),("GRIFAR","grifar.png"),("CITAÇÃO","citacao.png"),
 ("PONTO-CHAVE","ponto-chave.png"),("CAI MUITO","cai_muito.png"),("NÃO CAI","nao_cai.png"),
 ("MAJORITÁRIO","majoritario.png"),("MINORITÁRIO","minoritario.png"),("STF","stf.png"),("STJ","stj.png")]
badges=[]
for lab,fn in BADGE_LIST:
    p=os.path.join(BADGE_DIR,fn)
    if os.path.exists(p):
        badges.append({"t":lab,"u":"data:image/png;base64,"+base64.b64encode(open(p,'rb').read()).decode()})
BADGES_JSON=json.dumps(badges,ensure_ascii=False,separators=(",",":"))

# ---------- categorias de imagens (manifesto: <slug>.png + manifest.json) ----------
def load_stickers(folder):
    man=os.path.join(folder,"manifest.json"); out=[]
    if os.path.exists(man):
        for it in json.load(open(man,encoding="utf-8")):
            p=os.path.join(folder,it["file"])
            if os.path.exists(p):
                out.append({"t":it["label"],"kw":it.get("kw",""),
                            "u":"data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()})
    return out
IMG_CATEGORIES = [
  ("3d","3D","◐",True,False,"~/Downloads/Freenotes-3D"),
  ("termos","Termos Jur.","🏷",False,False,"~/Downloads/Freenotes-Termos"),
]
imgcats=[]
for _i,(_cid,_name,_ic,_big,_mono,_folder) in enumerate(IMG_CATEGORIES):
    _items=load_stickers(os.path.expanduser(_folder))
    if _items:
        imgcats.append({"id":_cid,"name":_name,"ic":_ic,"big":_big,"mono":_mono,"idx":-100-_i,"items":_items})
IMGCATS_JSON=json.dumps(imgcats,ensure_ascii=False,separators=(",",":"))

# ---------- kaomoji (emoticons de texto) ----------
KAOMOJI = [["¯\\_(ツ)_/¯","shrug ombro sei la tanto faz da no mesmo"],["(╯°□°)╯︵ ┻━┻","mesa flip raiva revolta table"],
 ["┬─┬ノ( º _ ºノ)","mesa volta calma table"],["(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧","magia brilho feliz sparkle"],["ʕ•ᴥ•ʔ","urso bear fofo"],
 ["(◍•ᴗ•◍)","fofo feliz cute"],["(っ◔◡◔)っ","abraco hug fofo"],["(¬‿¬)","malicioso smirk safado"],["(°□°)","surpresa choque"],
 ["(╥﹏╥)","chorando triste cry"],["(づ｡◕‿‿◕｡)づ","abraco hug"],["ᕕ( ᐛ )ᕗ","correndo animado run"],["( •_•)","serio olhar"],
 ["( •_•)>⌐■-■","oculos deal cool"],["(⌐■_■)","cool oculos deal"],["ヽ(°〇°)ﾉ","surpresa choque"],["(๑•̀ㅂ•́)و✧","determinado forca vamos"],
 ["(；一_一)","desconfiado serio"],["(ノ°益°)ノ","raiva bravo furia"],["(☞ﾟヮﾟ)☞","aponta voce points"],["(ง'̀-'́)ง","luta briga fight"],
 ["(｡◕‿◕｡)","fofo feliz cute"],["(≧◡≦)","feliz sorriso happy"],["(ᵔᴥᵔ)","cachorro dog fofo"],["\\(^o^)/","feliz comemora yay"],
 ["(T_T)","chorando triste cry"],["(^_^)","feliz sorriso happy"],["(-_-)","entediado serio bored"],["(o_o)","surpresa olhos"],
 ["(>_<)","dor frustrado aperto"],["ヽ(´▽`)/","feliz alegre"],["(￣▽￣)","sorriso satisfeito"],["(°ロ°)","choque surpresa"],
 ["щ(ﾟДﾟщ)","porque why desespero"]]
KAOMOJI_JSON=json.dumps(KAOMOJI,ensure_ascii=False,separators=(",",":"))

# ---------- bandeiras ----------
FLAG_CODES=[("Brasil","BR"),("Portugal","PT"),("EUA","US"),("Argentina","AR"),("Espanha","ES"),("França","FR"),
 ("Reino Unido","GB"),("Alemanha","DE"),("Itália","IT"),("Japão","JP"),("China","CN"),("Coreia do Sul","KR"),
 ("México","MX"),("Chile","CL"),("Uruguai","UY"),("Paraguai","PY"),("Canadá","CA"),("Austrália","AU"),
 ("Índia","IN"),("Rússia","RU"),("Holanda","NL"),("Suíça","CH"),("Suécia","SE"),("Noruega","NO"),
 ("Bélgica","BE"),("Áustria","AT"),("Grécia","GR"),("Turquia","TR"),("Egito","EG"),("África do Sul","ZA"),
 ("Colômbia","CO"),("Peru","PE"),("Venezuela","VE"),("Bolívia","BO"),("Equador","EC"),("Irlanda","IE"),
 ("Polônia","PL"),("Ucrânia","UA"),("Israel","IL"),("Dinamarca","DK"),("Finlândia","FI"),("União Europeia","EU")]
def _flag(cc): return ''.join(chr(0x1F1E6+ord(c)-65) for c in cc)
BANDEIRAS=[[n,_flag(cc)] for n,cc in FLAG_CODES]
BANDEIRAS_JSON=json.dumps(BANDEIRAS,ensure_ascii=False,separators=(",",":"))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>caracteres — seletor de Unicode, símbolos e ícones</title>
<meta name="description" content="Seletor de caracteres Unicode, símbolos e ícones com estética macOS/SF Symbols. Busca, favoritos, copiar com 1 clique e importação das suas fontes. Sem instalação.">
<meta name="theme-color" content="#0E0F13" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta property="og:type" content="website">
<meta property="og:title" content="caracteres — seletor de Unicode, símbolos e ícones">
<meta property="og:description" content="Seletor de Unicode/ícones com busca, favoritos e importação de fontes. Sem instalação.">
<meta name="twitter:card" content="summary">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="caracteres">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.svg">
<link rel="apple-touch-icon" href="icon.svg">
<style>
  @font-face{font-family:UD;src:local("Symbola");unicode-range:U+2700-27BF,U+2460-24FF,U+2776-2793,U+1F700-1F77F,U+1F000-1F0FF,U+2654-2668,U+2670-267F;}
  @font-face{font-family:UD;src:local("Noto Music");unicode-range:U+1D100-1D1FF,U+2669-266F;}
  @font-face{font-family:UD;src:local("Unifont");unicode-range:U+A000-A4CF,U+2F00-2FDF,U+4DC0-4DFF;}
  @font-face{font-family:UD;src:local("Quivira");unicode-range:U+A500-A62B,U+2C00-2C5F,U+2C80-2CFF;}
  @font-face{font-family:UD;src:local("Noto Sans Symbols 2");unicode-range:U+1F800-1F8FF,U+1F650-1F67F;}
  @font-face{font-family:UD;src:local("Apple Braille");unicode-range:U+2800-28FF;}
__FONTFACE__

  /* ---- tema branco puro / futurista ---- */
  :root{
    --font:-apple-system,BlinkMacSystemFont,"SF Pro Text","SF Pro","Helvetica Neue",Arial,sans-serif;
    --serif:"New York","Hoefler Text","Iowan Old Style",Georgia,"Times New Roman",serif;
    --accent:#5E5CE6; --accent-soft:rgba(94,92,230,.14);
    --accent-grad:linear-gradient(135deg,#5E5CE6 0%,#7C4DFF 100%);
    --win:#FFFFFF; --panel:#FFFFFF; --sidebar:rgba(250,250,252,.80); --toolbar:rgba(252,252,254,.84); --inspector:rgba(250,250,252,.80);
    --txt:#17181C; --txt2:#6E7180; --txt3:#A8ABBA;
    --cell:#FFFFFF; --cell-b:rgba(22,24,40,.10); --cell-h:rgba(94,92,230,.07);
    --hair:rgba(22,24,40,.10); --field:rgba(22,24,40,.05); --shadow:0 2px 12px rgba(16,18,35,.08);
    --glaze:linear-gradient(180deg,#FFFFFF 0%,#FDFDFF 60%,#F8F9FC 100%);
    --glow1:rgba(94,92,230,.05); --glow2:rgba(64,200,255,.05);
  }
  @media (prefers-color-scheme: dark){
    :root{--accent:#7C7AFF; --accent-soft:rgba(124,122,255,.24);
      --accent-grad:linear-gradient(135deg,#7C7AFF 0%,#9E6BFF 100%);
      --win:#0E0F13; --panel:#16171D; --sidebar:rgba(20,21,28,.72); --toolbar:rgba(22,23,31,.76); --inspector:rgba(19,20,27,.76);
      --txt:#F2F3F7; --txt2:#9EA1B2; --txt3:#5D6070;
      --cell:#1A1B22; --cell-b:rgba(160,165,255,.10); --cell-h:rgba(160,165,255,.09);
      --hair:rgba(200,205,255,.12); --field:rgba(160,165,255,.07); --shadow:0 2px 10px rgba(0,0,0,.50);
      --glaze:linear-gradient(180deg,rgba(160,170,255,.05) 0%,rgba(160,170,255,.02) 60%,rgba(0,0,0,.10) 100%);
      --glow1:rgba(124,122,255,.07); --glow2:rgba(64,200,255,.05);}
  }
  *{box-sizing:border-box;margin:0;-webkit-user-select:none;user-select:none;}
  html,body{height:100%;}
  body{font-family:var(--font);color:var(--txt);font-size:13px;-webkit-font-smoothing:antialiased;overflow:hidden;
    background:radial-gradient(130% 90% at 12% -12%,var(--glow1),transparent 58%),
      radial-gradient(120% 100% at 92% 112%,var(--glow2),transparent 55%),var(--win);}
  .icon{width:15px;height:15px;flex:0 0 auto;}
  #app{display:grid;grid-template-columns:212px 1fr 264px;grid-template-rows:48px 1fr;height:100vh;}

  #toolbar{grid-column:1/-1;display:flex;align-items:center;gap:10px;padding:0 14px;background:var(--toolbar);
    -webkit-backdrop-filter:saturate(180%) blur(24px);backdrop-filter:saturate(180%) blur(24px);
    border-bottom:.5px solid var(--hair);position:relative;z-index:5;}
  /* janela nativa do Mac: barra de título oculta, traz os semáforos por cima do conteúdo */
  html.mac-app #toolbar{padding-left:80px;-webkit-app-region:drag;}
  html.mac-app #toolbar button,html.mac-app #toolbar input,html.mac-app #toolbar .search-wrap,
  html.mac-app #toolbar .seg,html.mac-app #toolbar label{-webkit-app-region:no-drag;}
  .ttl{font-family:var(--font);font-size:16px;font-weight:700;letter-spacing:-.2px;min-width:98px;}
  .search-wrap{flex:1;max-width:380px;display:flex;align-items:center;gap:7px;background:var(--field);border-radius:10px;
    padding:0 10px;height:30px;color:var(--txt2);transition:box-shadow .15s;}
  .search-wrap:focus-within{box-shadow:0 0 0 3px var(--accent-soft);color:var(--accent);}
  #search{flex:1;border:0;background:transparent;outline:0;color:var(--txt);font-size:13px;font-family:var(--font);}
  #search::placeholder{color:var(--txt3);}
  .seg{display:flex;background:var(--field);border-radius:10px;padding:2px;gap:2px;}
  .seg button{border:0;background:transparent;color:var(--txt2);font-size:12px;font-weight:500;font-family:var(--font);
    padding:4px 12px;border-radius:8px;cursor:pointer;transition:.12s;}
  .seg button.on{background:var(--cell);color:var(--txt);box-shadow:var(--shadow);}
  .tbtn{display:flex;align-items:center;gap:6px;border:0;background:var(--field);color:var(--txt);font-size:12px;font-weight:500;
    font-family:var(--font);padding:6px 11px;border-radius:10px;cursor:pointer;transition:.12s;}
  .tbtn:hover{background:var(--cell-h);}
  .tbtn .icon{width:13px;height:13px;color:var(--accent);}

  #sidebar{grid-row:2;overflow-y:auto;padding:8px 8px 16px;background:var(--sidebar);
    -webkit-backdrop-filter:saturate(180%) blur(24px);backdrop-filter:saturate(180%) blur(24px);border-right:.5px solid var(--hair);}
  .sb-head{font-size:11px;font-weight:600;color:var(--txt3);text-transform:uppercase;letter-spacing:.4px;padding:12px 10px 5px;}
  .sb-row{display:flex;align-items:center;gap:9px;padding:6px 9px;border-radius:9px;cursor:pointer;color:var(--txt);font-size:13px;line-height:1.1;}
  .sb-row:hover{background:var(--cell-h);}
  .sb-row.on{background:var(--accent-grad);color:#fff;}
  .sb-row.on .sb-ic,.sb-row.on .sb-ct{color:rgba(255,255,255,.92);}
  .sb-ic{width:22px;height:22px;border-radius:6px;display:flex;align-items:center;justify-content:center;
    font-family:"UD",var(--font);font-size:14px;color:var(--accent);background:var(--field);flex:0 0 auto;}
  .sb-row.on .sb-ic{background:rgba(255,255,255,.22);}
  .sb-tx{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
  .sb-ct{font-size:11px;color:var(--txt3);font-variant-numeric:tabular-nums;}
  .sb-x{width:16px;height:16px;border-radius:5px;display:none;align-items:center;justify-content:center;color:var(--txt2);font-size:13px;}
  .sb-row:hover .sb-x{display:flex;} .sb-x:hover{background:rgba(255,59,48,.18);color:#ff3b30;}
  .sb-row.font-row .sb-x{display:flex;opacity:.4;} .sb-row.font-row:hover .sb-x{opacity:1;}
  .sb-row.on .sb-x{color:rgba(255,255,255,.85);}
  .sb-row.on .sb-x:hover{color:#fff;background:rgba(255,59,48,.30);}
  .sb-add{color:var(--accent);font-weight:500;}
  .sb-add .sb-ic{color:var(--accent);background:var(--accent-soft);}
  .sb-head-row{display:flex;align-items:center;justify-content:space-between;gap:6px;}
  .sb-manage{border:0;background:transparent;color:var(--accent);font:600 10.5px var(--font);text-transform:none;letter-spacing:0;cursor:pointer;padding:2px 5px;border-radius:5px;}
  .sb-manage:hover{background:var(--accent-soft);}
  .sb-row.mrow .sb-chk{width:22px;height:22px;display:flex;align-items:center;justify-content:center;font-size:15px;color:var(--txt2);flex:0 0 auto;}
  .sb-row.mrow.sel{background:var(--accent-soft);} .sb-row.mrow.sel .sb-chk{color:var(--accent);}
  .sb-mfbar{display:flex;gap:6px;padding:6px 9px 2px;}
  .sb-mf-all{flex:0 0 auto;border:1px solid rgba(110,113,128,.3);background:transparent;color:var(--txt2);font:500 12px var(--font);padding:5px 11px;border-radius:8px;cursor:pointer;}
  .sb-mf-all:hover{background:var(--accent-soft);color:var(--accent);border-color:var(--accent-soft);}
  .sb-mf-del{flex:1;border:0;background:rgba(255,59,48,.14);color:#ff3b30;font:600 12px var(--font);padding:5px 11px;border-radius:7px;cursor:pointer;}
  .sb-mf-del:hover:not(:disabled){background:rgba(255,59,48,.24);}
  .sb-mf-del:disabled{opacity:.45;cursor:default;}
  .sb-hid{opacity:.5;}
  .sb-hid:hover{opacity:1;background:var(--cell-h);}
  .sb-plus{width:18px;height:18px;border-radius:5px;display:flex;align-items:center;justify-content:center;
    color:var(--accent);font-size:14px;flex:0 0 auto;}
  .sb-hid:hover .sb-plus{background:var(--accent-soft);}

  #grid{grid-row:2;overflow-y:auto;padding:14px;display:grid;gap:8px;align-content:start;
    grid-template-columns:repeat(auto-fill,minmax(var(--cs,58px),1fr));background:var(--win);}
  #grid.badges{display:flex;flex-wrap:wrap;gap:10px;align-content:flex-start;}
  .cell.badge{aspect-ratio:auto;width:auto;height:auto;padding:6px 8px;border-radius:13px;}
  .cell.badge img{height:26px;width:auto;display:block;}
  .cell.i3d{padding:3px;border-radius:14px;background:transparent;} .cell.i3d img{height:54px;}
  .cell.monoi{background:#FAFAFC;box-shadow:inset 0 0 0 1px rgba(0,0,0,.06);} .cell.monoi img{height:40px;}
  .cell.monoi:hover{background:#fff;}
  .cell.kao{aspect-ratio:auto;width:auto;height:auto;padding:8px 12px;font-size:16px;line-height:1.25;
    white-space:nowrap;font-family:"Hiragino Sans","Apple Symbols",Symbola,var(--font);color:var(--txt);}
  .cell{aspect-ratio:1;display:flex;align-items:center;justify-content:center;border-radius:14px;
    background:var(--glaze);border:.5px solid var(--cell-b);cursor:pointer;position:relative;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.38);
    content-visibility:auto;contain-intrinsic-size:58px 58px;
    font-family:var(--cf,"UD"),var(--font),"Apple Symbols",Quivira,"Noto Sans Symbols 2",Symbola,Unifont,"Noto Music",sans-serif;
    font-size:calc(var(--cs,58px)*0.46);line-height:1;color:var(--txt);transition:background .12s,box-shadow .12s,transform .12s;}
  .cell:has(.cname){aspect-ratio:auto;flex-direction:column;gap:3px;padding:7px 4px 5px;justify-content:center;}
  .cname{font-size:8.5px;color:var(--txt2);max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
    line-height:1.15;font-family:var(--font);letter-spacing:0;}
  .szc{padding:4px 8px;gap:7px;} .szc input[type=range]{width:82px;accent-color:var(--accent);cursor:pointer;}
  body.outline .cell:not(.kao):not(.badge){-webkit-text-fill-color:transparent;-webkit-text-stroke:1.1px var(--txt);}
  body.outline .cell::after{-webkit-text-fill-color:var(--accent);-webkit-text-stroke:0;}
  body.outline .cname{-webkit-text-fill-color:var(--txt2);-webkit-text-stroke:0;}
  body.outline #insGlyph{-webkit-text-fill-color:transparent;-webkit-text-stroke:1.8px var(--txt);}
  .cell:hover{background:var(--cell-h);transform:translateY(-1px);}
  .cell:focus{outline:0;box-shadow:0 0 0 2.5px var(--accent);background:var(--accent-soft);z-index:2;}
  .cell::after{content:'\2605';position:absolute;top:3px;right:5px;font-size:9px;color:var(--accent);opacity:0;transition:opacity .1s;}
  .cell.fav::after{opacity:1;} .cell.fav:focus::after{color:#fff;}
  body.mono .cell,body.mono #insGlyph{font-variant-emoji:text;
    font-family:var(--cf,"UD"),"Noto Emoji","OpenMoji",var(--font),"Apple Symbols",Quivira,"Noto Sans Symbols 2",Symbola,Unifont,"Noto Music",sans-serif;}
  #grid.userfont .cell{font-family:var(--cf),var(--font),sans-serif;}
  #empty{grid-column:1/-1;text-align:center;color:var(--txt3);padding:48px;font-size:14px;}
  #fracbuilder{grid-column:1/-1;display:flex;align-items:center;gap:8px;flex-wrap:wrap;background:var(--field);
    border-radius:12px;padding:10px 14px;margin-bottom:6px;}
  .fb-lbl{font-size:12px;color:var(--txt2);font-weight:500;}
  .fb-in{width:56px;padding:6px 8px;border-radius:8px;border:1px solid var(--hair);background:var(--cell);
    color:var(--txt);font-size:15px;text-align:center;font-family:var(--font);}
  .fb-slash,.fb-eq{font-size:18px;color:var(--txt2);}
  .fb-out{min-width:64px;font-size:22px;font-weight:600;background:var(--accent-grad);color:#fff;border:0;
    border-radius:10px;padding:5px 14px;cursor:pointer;line-height:1.2;}
  .fb-out:hover{filter:brightness(1.08);}

  #inspector{grid-row:2;overflow-y:auto;background:var(--inspector);
    -webkit-backdrop-filter:saturate(180%) blur(24px);backdrop-filter:saturate(180%) blur(24px);
    border-left:.5px solid var(--hair);display:flex;flex-direction:column;align-items:center;padding:22px 18px;gap:4px;}
  #insGlyph{font-family:"UD",var(--font),"Apple Symbols",Symbola;font-size:96px;line-height:1.1;height:120px;display:flex;align-items:center;justify-content:center;color:var(--txt);}
  #insName{font-size:13px;font-weight:600;text-align:center;line-height:1.3;margin-top:6px;-webkit-user-select:text;user-select:text;}
  #insMeta{font-size:11.5px;color:var(--txt2);text-align:center;font-variant-numeric:tabular-nums;-webkit-user-select:text;user-select:text;margin-bottom:4px;}
  .ins-btns{display:flex;flex-direction:column;gap:7px;width:100%;margin-top:14px;}
  .ibtn{border:0;border-radius:10px;padding:8px 12px;font-size:12.5px;font-weight:500;font-family:var(--font);cursor:pointer;
    display:flex;align-items:center;justify-content:center;gap:7px;transition:.12s;}
  .ibtn.primary{background:var(--accent-grad);color:#fff;} .ibtn.primary:hover{filter:brightness(1.08);}
  .ibtn.ghost{background:var(--field);color:var(--txt);} .ibtn.ghost:hover{background:var(--cell-h);}
  .ins-sec{font-size:11px;font-weight:600;color:var(--txt3);text-transform:uppercase;letter-spacing:.4px;width:100%;margin-top:20px;margin-bottom:8px;}
  #insChips{display:flex;flex-wrap:wrap;gap:6px;width:100%;margin-bottom:2px;}
  .chip{border:.5px solid var(--cell-b);background:var(--field);color:var(--txt);border-radius:7px;padding:5px 9px;
    font-size:11px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;cursor:pointer;transition:.12s;}
  .chip:hover{background:var(--cell-h);}
  .ins-row{display:flex;flex-wrap:wrap;gap:7px;width:100%;align-items:center;}
  .clab{display:flex;align-items:center;gap:6px;background:var(--field);color:var(--txt);border-radius:8px;
    padding:4px 9px;font-size:12px;cursor:pointer;}
  .clab input[type=color]{width:20px;height:20px;border:none;background:none;padding:0;cursor:pointer;border-radius:5px;}
  .hint{font-size:10.5px;color:var(--txt3);width:100%;margin-top:6px;line-height:1.3;}
  .palette{display:flex;flex-wrap:wrap;gap:6px;width:100%;margin-top:8px;}
  .csw{width:22px;height:22px;border-radius:50%;border:1px solid var(--hair);cursor:pointer;padding:0;transition:transform .1s;}
  .csw:hover{transform:scale(1.15);}
  #insVars{display:grid;grid-template-columns:repeat(auto-fill,minmax(62px,1fr));gap:7px;width:100%;}
  .vsw{background:var(--field);border-radius:9px;padding:8px 4px 5px;display:flex;flex-direction:column;align-items:center;
    cursor:pointer;transition:.12s;overflow:hidden;}
  .vsw:hover{background:var(--cell-h);}
  .vg{font-size:26px;line-height:1;height:32px;display:flex;align-items:center;justify-content:center;color:var(--txt);}
  .vl{font-size:9px;color:var(--txt2);margin-top:5px;max-width:100%;white-space:nowrap;overflow:hidden;
    text-overflow:ellipsis;line-height:1.2;font-family:var(--font);}
  #insEmpty{color:var(--txt3);font-size:13px;text-align:center;margin-top:60px;}

  #toast{position:fixed;bottom:28px;left:50%;transform:translate(-50%,16px);background:rgba(40,40,42,.92);color:#fff;
    padding:9px 16px;border-radius:11px;font-size:14px;font-weight:600;opacity:0;pointer-events:none;
    transition:opacity .16s,transform .16s;z-index:30;-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);box-shadow:0 8px 28px rgba(0,0,0,.32);}
  #toast.show{opacity:1;transform:translate(-50%,0);} #toast .tg{font-family:"UD",var(--font);font-size:17px;}
  #drop{position:fixed;inset:0;background:rgba(10,132,255,.10);border:3px dashed var(--accent);display:none;
    align-items:center;justify-content:center;font-size:19px;font-weight:600;color:var(--accent);z-index:40;}
  #drop.show{display:flex;}
  @media (max-width:760px){ #app{grid-template-columns:0 1fr 0;} #sidebar,#inspector{display:none;} }
</style>
</head>
<body>
<div id="app">
  <header id="toolbar">
    <div class="ttl">Caracteres</div>
    <label class="search-wrap">
      <svg class="icon" viewBox="0 0 16 16"><circle cx="6.8" cy="6.8" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="10.4" y1="10.4" x2="14" y2="14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
      <input id="search" placeholder="Buscar por nome, hex ou caractere" autocomplete="off" spellcheck="false">
    </label>
    <div class="seg" id="seg"><button data-mode="color">Cor</button><button data-mode="mono" class="on">Mono</button></div>
    <label class="tbtn szc" title="Tamanho dos ícones">
      <svg class="icon" viewBox="0 0 16 16"><rect x="2" y="9" width="4" height="4" rx="1" fill="currentColor"/><rect x="8.5" y="5.5" width="6.5" height="7.5" rx="1.4" fill="currentColor"/></svg>
      <input type="range" id="szRange" min="42" max="104" value="58" aria-label="tamanho">
    </label>
    <button class="tbtn" id="namesBtn" title="Mostrar nomes (SF Symbols)">Nomes</button>
    <button class="tbtn" id="outlineBtn" title="Renderização: contorno / sólido">◌ Contorno</button>
    <button class="tbtn" id="impBtn" title="Importar fonte (.ttf, .otf, .ttc)">
      <svg class="icon" viewBox="0 0 16 16"><line x1="8" y1="3" x2="8" y2="13" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><line x1="3" y1="8" x2="13" y2="8" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
      Fonte
    </button>
    <input type="file" id="fileInput" accept=".ttf,.otf,.ttc,font/ttf,font/otf" multiple style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
  </header>
  <nav id="sidebar"></nav>
  <main id="grid" role="listbox" aria-label="caracteres"></main>
  <aside id="inspector"><div id="insEmpty">Selecione um caractere</div></aside>
</div>
<div id="toast" role="status" aria-live="polite"></div>
<div id="drop">Solte a fonte (.ttf / .otf) para importar</div>
<script>
const DATA = __DATA__;
const BUNDLED = __BUNDLED__;
const BADGES = __BADGES__;
const IMGCATS = __IMGCATS__;
const KAOMOJI = __KAOMOJI__;
const BANDEIRAS = __BANDEIRAS__;
const BIDX = -5, KIDX = -6, FIDX = -7;
const NB = BUNDLED.length;
const UBASE = 3 + DATA.length;
const hex = c => c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0');
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const VARFONTS=[['Apple Symbols','Apple Symbols'],['Symbola','Symbola'],['Quivira','Quivira'],['STIX','STIXGeneral'],
 ['Noto Symbols 2','Noto Sans Symbols 2'],['Zapf Dingbats','Zapf Dingbats'],['Noto Emoji','Noto Emoji'],
 ['Apple Color Emoji','Apple Color Emoji'],['Unifont','Unifont'],['Helvetica Neue','Helvetica Neue'],['Arial','Arial'],
 ['Verdana','Verdana'],['Trebuchet','Trebuchet MS'],['Gill Sans','Gill Sans'],['Futura','Futura'],['Optima','Optima'],
 ['Avenir Next','Avenir Next'],['Times','Times New Roman'],['Georgia','Georgia'],['Palatino','Palatino'],
 ['Hoefler','Hoefler Text'],['Baskerville','Baskerville'],['New York','New York'],['Menlo','Menlo'],['Monaco','Monaco'],
 ['Courier','Courier New'],['SF Mono','SF Mono'],['PT Mono','PT Mono'],['Chancery','Apple Chancery'],['Zapfino','Zapfino'],
 ['Bradley','Bradley Hand'],['Chalkboard','Chalkboard SE'],['PingFang','PingFang SC'],['Hiragino','Hiragino Sans']];
const LS_FAV='cp_favs', LS_REC='cp_recent', LS_HIDE='cp_hidden', LS_COLOR='cp_colors', LS_HIDECAT='cp_hidecats', LS_SIZE='cp_size', LS_NAMES='cp_names', LS_OUTLINE='cp_outline';
function namesOn(){return document.body.classList.contains('names');}
function nameLabel(nm,ch){const s=document.createElement('span');s.className='cname';
  s.textContent=nm.length>18?nm.slice(0,17)+'…':nm;return s;}
function readArr(k){try{const v=JSON.parse(localStorage.getItem(k));return Array.isArray(v)?v:[];}catch(e){return [];}}
function readObj(k){try{const v=JSON.parse(localStorage.getItem(k));return (v&&typeof v==='object'&&!Array.isArray(v))?v:{};}catch(e){return {};}}
const okColor=v=>/^#[0-9a-fA-F]{3,8}$/.test(v);
const toRRGGBB=h=>{if(!okColor(h))return null;let s=h.slice(1);
  if(s.length===3)s=s.split('').map(c=>c+c).join('');
  else if(s.length===4)s=s.slice(0,3).split('').map(c=>c+c).join('');
  else if(s.length>=6)s=s.slice(0,6);else return null;
  return '#'+s.toLowerCase();};
let favs=new Set(readArr(LS_FAV)), recent=readArr(LS_REC), hidden=new Set(readArr(LS_HIDE)), colors=readObj(LS_COLOR), hiddenCats=new Set(readArr(LS_HIDECAT)), sel=null, userFonts=[], curFont=null;
const glyphFont={};  // caractere -> família da fonte de ícone (p/ renderizar favoritos/recentes na fonte certa)
let manageMode=false; const selFonts=new Set(); let removingFonts=false;  // seleção múltipla p/ excluir várias fontes importadas
function learnGlyphFonts(){
  const add=(items,fam)=>{for(const it of items){const c=it[0],cp=c.codePointAt(0);
    if((cp>=0xE000&&cp<=0xF8FF||cp>=0xF0000)&&!glyphFont[c])glyphFont[c]=fam;}};
  (typeof BUNDLED!=='undefined'?BUNDLED:[]).forEach(b=>add(b.items,b.fam));
  userFonts.forEach(f=>add(f.items,f.family));
}
function saveHidden(){localStorage.setItem(LS_HIDE,JSON.stringify([...hidden]));}
function saveColors(){localStorage.setItem(LS_COLOR,JSON.stringify(colors));}
function saveHideCats(){localStorage.setItem(LS_HIDECAT,JSON.stringify([...hiddenCats]));}
const PALETTE=['#ff3b30','#ff9500','#ffcc00','#34c759','#00c7be','#0a84ff','#5856d6','#af52de','#ff2d55','#8e8e93','#000000','#ffffff'];
const grid=document.getElementById('grid'), sidebar=document.getElementById('sidebar'),
      search=document.getElementById('search'), toast=document.getElementById('toast'),
      inspector=document.getElementById('inspector'), fileInput=document.getElementById('fileInput'),
      dropEl=document.getElementById('drop');
let activeCat=3;

const NAMEIDX={}; DATA.forEach(c=>c.i.forEach(([ch,nm])=>NAMEIDX[ch]=nm));
const nameOf=ch=>NAMEIDX[ch]||('U+'+hex(ch));
function charLabel(cp){const ch=String.fromCodePoint(cp);if(NAMEIDX[ch])return NAMEIDX[ch];
  if((cp>=0xE000&&cp<=0xF8FF)||(cp>=0xF0000))return 'Ícone privado · U+'+cp.toString(16).toUpperCase();
  return 'U+'+cp.toString(16).toUpperCase().padStart(4,'0');}

/* ---------- cmap parser (sfnt: ttf/otf/ttc) ---------- */
function parseCmap(buf){
  try{
    const dv=new DataView(buf); let off=0; const tag=dv.getUint32(0);
    if(tag===0x74746366) off=dv.getUint32(12);           // 'ttcf' -> 1a fonte
    const numTables=dv.getUint16(off+4); let cmapOff=0;
    for(let i=0;i<numTables;i++){const rec=off+12+i*16;
      if(dv.getUint32(rec)===0x636d6170){cmapOff=dv.getUint32(rec+8);break;}}
    if(!cmapOff)return [];
    const n=dv.getUint16(cmapOff+2); let best=0,bestFmt=-1;
    for(let i=0;i<n;i++){const so=dv.getUint32(cmapOff+4+i*8+4); const fmt=dv.getUint16(cmapOff+so);
      if(fmt===12){best=cmapOff+so;bestFmt=12;} else if(fmt===4&&bestFmt<4){best=cmapOff+so;bestFmt=4;}}
    const cps=new Set();
    if(bestFmt===12){const ng=dv.getUint32(best+12); let p=best+16;
      for(let g=0;g<ng;g++){const s=dv.getUint32(p),e=dv.getUint32(p+4);p+=12;
        for(let c=s;c<=e&&(c-s)<20000;c++)cps.add(c);}}
    else if(bestFmt===4){const segX2=dv.getUint16(best+6),seg=segX2/2; const endO=best+14, startO=endO+segX2+2;
      for(let i=0;i<seg;i++){const end=dv.getUint16(endO+i*2), start=dv.getUint16(startO+i*2);
        if(start===0xFFFF)continue; for(let c=start;c<=end;c++)cps.add(c);}}
    cps.delete(0);
    return [...cps].filter(c=>c>=0x20&&c!==0x7F).sort((a,b)=>a-b);
  }catch(e){return [];}
}

/* ---------- IndexedDB ---------- */
let db=null;
function openDB(){return new Promise((res,rej)=>{const r=indexedDB.open('charpicker',1);
  r.onupgradeneeded=()=>{r.result.createObjectStore('fonts',{keyPath:'id'});};
  r.onsuccess=()=>res(r.result); r.onerror=()=>rej(r.error);});}
function idbPut(rec){return new Promise((res,rej)=>{const tx=db.transaction('fonts','readwrite');
  tx.objectStore('fonts').put(rec); tx.oncomplete=()=>res(); tx.onerror=()=>rej(tx.error);});}
function idbAll(){return new Promise(res=>{const tx=db.transaction('fonts','readonly');
  const rq=tx.objectStore('fonts').getAll(); rq.onsuccess=()=>res(rq.result||[]); rq.onerror=()=>res([]);});}
function idbDel(id){return new Promise(res=>{ let tx; try{ if(!db)return res();
  tx=db.transaction('fonts','readwrite'); tx.objectStore('fonts').delete(id); }catch(e){ return res(); }
  tx.oncomplete=()=>res(); tx.onerror=()=>res(); tx.onabort=()=>res(); });}

/* ---------- import de fonte ---------- */
async function addFontCore(buf, label, id){
  const cps=parseCmap(buf);
  if(!cps.length) throw new Error('Não consegui ler a tabela de glifos (use .ttf/.otf/.ttc).');
  const family='imp_'+id;
  const face=new FontFace(family, buf.slice(0));
  await face.load(); document.fonts.add(face);
  const items=cps.slice(0,8000).map(c=>[String.fromCodePoint(c), charLabel(c)]);
  userFonts.push({id,label,family,face,items}); return items.length;
}
async function importFile(file){
  if(!/\.(ttf|otf|ttc)$/i.test(file.name)){showToast('','formato não suportado: '+file.name);return;}
  let buf;
  try{ buf=await file.arrayBuffer(); }catch(e){ showToast('','não consegui ler '+file.name); return; }
  const id='f'+Date.now()+Math.floor(Math.random()*1e5);
  const label=file.name.replace(/\.(ttf|otf|ttc)$/i,'');
  try{
    const n=await addFontCore(buf,label,id);
    learnGlyphFonts();
    manageMode=false; selFonts.clear();
    buildSidebar(); select(UBASE+NB+userFonts.length-1);
    showToast('','“'+label+'” · '+n+' glifos');
    try{ if(db) await idbPut({id,label,buf}); }catch(e){}
  }catch(e){ showToast('', (e&&e.message)||'falha ao importar'); }
}
function removeFont(id){ return removeFonts([id]); }
async function removeFonts(ids){
  if(removingFonts) return;                 // evita reentrância (duplo-clique => 2º confirm/execução concorrente)
  ids=[...new Set(ids)].filter(id=>userFonts.some(f=>f.id===id));
  if(!ids.length) return;
  const idSet=new Set(ids);
  const labels=ids.map(id=>userFonts.find(f=>f.id===id).label);
  const msg = ids.length===1
    ? 'Excluir a fonte “'+labels[0]+'”? Os símbolos dela deixarão de aparecer na grade (dá pra reimportar depois).'
    : 'Excluir '+ids.length+' fontes selecionadas?\n'+labels.join(', ')+'\nOs símbolos delas deixarão de aparecer na grade (dá pra reimportar depois).';
  if(!confirm(msg)) return;
  removingFonts=true;
  try{
    const activeFontId=(activeCat>=UBASE+NB && activeCat<UBASE+NB+userFonts.length) ? userFonts[activeCat-UBASE-NB].id : null;
    for(const id of ids){
      const k=userFonts.findIndex(f=>f.id===id); if(k<0) continue;
      const f=userFonts[k];
      try{document.fonts.delete(f.face);}catch(e){}
      for(const c in glyphFont){ if(glyphFont[c]===f.family) delete glyphFont[c]; }
      userFonts.splice(k,1);
      try{ await idbDel(id); }catch(e){}
    }
    learnGlyphFonts();
    selFonts.clear(); manageMode=false;
    if(activeFontId!==null)
      activeCat = idSet.has(activeFontId) ? firstVisibleCat() : UBASE+NB+userFonts.findIndex(f=>f.id===activeFontId);
    buildSidebar();
    if(search.value.trim()) doSearch(); else select(activeCat);
    showToast('', ids.length===1 ? ('fonte “'+labels[0]+'” removida') : (ids.length+' fontes removidas'));
  } finally { removingFonts=false; }
}

/* ---------- sidebar ---------- */
const COLL=[{t:'Recentes',ic:'◷'},{t:'Favoritos',ic:'★'},{t:'Ocultos',ic:'⊘'}];
function head(t){const h=document.createElement('div');h.className='sb-head';h.textContent=t;return h;}
function sbRow(c,idx,opts){
  opts=opts||{};
  const r=document.createElement('div');r.className='sb-row'+(idx===activeCat?' on':'')+(opts.add?' sb-add':'')+(opts.removable?' font-row':'');
  r.dataset.idx=idx; r.setAttribute('role','tab'); r.tabIndex=0;
  const cnt = opts.add ? '' : (c.i?c.i.length:(c.items?c.items.length:(idx===0?notHidden(recent).length:idx===1?notHidden([...favs]).length:hidden.size)));
  r.innerHTML='<div class="sb-ic">'+c.ic+'</div><div class="sb-tx">'+esc(c.t)+'</div>'+
              ((opts.removable||opts.catHide)?'<div class="sb-x" title="'+(opts.removable?'Excluir fonte':'Ocultar')+'">✕</div>':'')+
              (cnt!==''?'<div class="sb-ct">'+cnt+'</div>':'');
  r.onclick=()=>{search.value=''; opts.add?fileInput.click():select(idx);};
  const xb=r.querySelector('.sb-x');
  if(xb&&(opts.removable||opts.catHide)){
    xb.tabIndex=0; xb.setAttribute('role','button');
    xb.setAttribute('aria-label',opts.removable?'Excluir fonte':'Ocultar categoria');
    const act=ev=>{ev.stopPropagation();ev.preventDefault();opts.removable?removeFont(opts.fid):hideCat(opts.catHide);};
    xb.onclick=act;
    xb.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' ')act(e);});
  }
  r.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();r.click();}});
  return r;
}
function firstVisibleCat(){for(let i=0;i<DATA.length;i++)if(!hiddenCats.has(DATA[i].t))return 3+i;return 0;}
function hideCat(t){hiddenCats.add(t);saveHideCats();
  if(activeCat===3+DATA.findIndex(c=>c.t===t)) select(firstVisibleCat());
  buildSidebar();}
function showCat(t){hiddenCats.delete(t);saveHideCats();buildSidebar();}
function fontRow(f,k){
  const idx=UBASE+NB+k;
  if(!manageMode) return sbRow({t:f.label,ic:'ꟿ',items:f.items},idx,{removable:true,fid:f.id});
  const on=selFonts.has(f.id);
  const r=document.createElement('div'); r.className='sb-row font-row mrow'+(on?' sel':'');
  r.dataset.idx=idx; r.setAttribute('role','checkbox'); r.setAttribute('aria-checked',on?'true':'false'); r.tabIndex=0;
  r.innerHTML='<div class="sb-chk">'+(on?'☑':'☐')+'</div><div class="sb-tx">'+esc(f.label)+'</div><div class="sb-ct">'+f.items.length+'</div>';
  const toggle=()=>{ const nowOn=!selFonts.has(f.id); if(nowOn)selFonts.add(f.id); else selFonts.delete(f.id);
    r.classList.toggle('sel',nowOn); r.setAttribute('aria-checked',nowOn?'true':'false'); r.querySelector('.sb-chk').textContent=nowOn?'☑':'☐';
    const d=document.getElementById('mfDel'); if(d){ d.textContent='Excluir'+(selFonts.size?' ('+selFonts.size+')':''); d.disabled=!selFonts.size; }
    const a=sidebar.querySelector('.sb-mf-all'); if(a) a.textContent=userFonts.every(x=>selFonts.has(x.id))?'Limpar':'Todas'; };
  r.onclick=toggle;
  r.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();toggle();}});
  return r;
}
function buildSidebar(){
  sidebar.innerHTML='';
  sidebar.appendChild(head('Coleções'));
  COLL.forEach((c,i)=>sidebar.appendChild(sbRow(c,i)));
  sidebar.appendChild(head('Categorias'));
  if(BADGES.length) sidebar.appendChild(sbRow({t:'Etiquetas',ic:'🏷',items:BADGES},BIDX));
  for(const c of IMGCATS) sidebar.appendChild(sbRow({t:c.name,ic:c.ic,items:c.items}, c.idx));
  if(KAOMOJI.length) sidebar.appendChild(sbRow({t:'Kaomoji',ic:'ツ',items:KAOMOJI},KIDX));
  if(BANDEIRAS.length) sidebar.appendChild(sbRow({t:'Bandeiras',ic:'⚑',items:BANDEIRAS},FIDX));
  DATA.forEach((c,i)=>{ if(!hiddenCats.has(c.t)) sidebar.appendChild(sbRow(c,i+3,{catHide:c.t})); });
  if(hiddenCats.size){
    sidebar.appendChild(head('Categorias ocultas'));
    DATA.forEach(c=>{ if(!hiddenCats.has(c.t))return;
      const r=document.createElement('div');r.className='sb-row sb-hid';r.tabIndex=0;r.setAttribute('role','button');r.title='Restaurar '+c.t;
      r.innerHTML='<div class="sb-ic">'+c.ic+'</div><div class="sb-tx">'+esc(c.t)+'</div><div class="sb-plus">＋</div>';
      const restore=ev=>{if(ev)ev.stopPropagation();showCat(c.t);};
      r.onclick=restore;
      r.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();restore();}});
      sidebar.appendChild(r);
    });
    if(hiddenCats.size>1){const all=document.createElement('div');all.className='sb-row sb-add';all.tabIndex=0;all.setAttribute('role','button');
      all.innerHTML='<div class="sb-ic">⊕</div><div class="sb-tx">Restaurar todas</div>';
      all.onclick=()=>{hiddenCats.clear();saveHideCats();buildSidebar();};
      all.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();all.click();}});
      sidebar.appendChild(all);}
  }
  if(NB){ sidebar.appendChild(head('Fontes incluídas'));
    BUNDLED.forEach((f,k)=>sidebar.appendChild(sbRow({t:f.t,ic:'✣',items:f.items},UBASE+k))); }
  if(!userFonts.length) manageMode=false;
  const mfHead=document.createElement('div'); mfHead.className='sb-head sb-head-row';
  mfHead.innerHTML='<span>Minhas fontes</span>';
  if(userFonts.length){
    const mb=document.createElement('button'); mb.type='button'; mb.className='sb-manage';
    mb.textContent=manageMode?'Concluir':'Gerenciar';
    mb.onclick=()=>{ manageMode=!manageMode; if(!manageMode)selFonts.clear(); buildSidebar(); };
    mfHead.appendChild(mb);
  }
  sidebar.appendChild(mfHead);
  userFonts.forEach((f,k)=>sidebar.appendChild(fontRow(f,k)));
  if(manageMode && userFonts.length){
    const allSel=userFonts.every(f=>selFonts.has(f.id));
    const bar=document.createElement('div'); bar.className='sb-mfbar';
    const allBtn=document.createElement('button'); allBtn.type='button'; allBtn.className='sb-mf-all';
    allBtn.textContent=allSel?'Limpar':'Todas';
    allBtn.onclick=()=>{ if(userFonts.every(f=>selFonts.has(f.id)))selFonts.clear(); else userFonts.forEach(f=>selFonts.add(f.id)); buildSidebar(); };
    const delBtn=document.createElement('button'); delBtn.type='button'; delBtn.id='mfDel'; delBtn.className='sb-mf-del';
    delBtn.textContent='Excluir'+(selFonts.size?' ('+selFonts.size+')':''); delBtn.disabled=!selFonts.size;
    delBtn.onclick=()=>removeFonts([...selFonts]);
    bar.appendChild(allBtn); bar.appendChild(delBtn);
    sidebar.appendChild(bar);
  }
  sidebar.appendChild(sbRow({t:'Importar fonte…',ic:'+'},-1,{add:true}));
}
const notHidden=arr=>arr.filter(x=>!hidden.has(Array.isArray(x)?x[0]:x));
function itemsFor(i){
  if(i===0)return notHidden(recent).map(c=>[c,nameOf(c)]);
  if(i===1)return notHidden([...favs]).map(c=>[c,nameOf(c)]);
  if(i===2)return [...hidden].map(c=>[c,nameOf(c)]);
  if(i<UBASE)return notHidden(DATA[i-3].i);
  const r=i-UBASE;
  if(r<NB)return notHidden(BUNDLED[r].items);
  return notHidden((userFonts[r-NB]||{items:[]}).items);
}
function famFor(i){ if(i<UBASE)return null; const r=i-UBASE;
  return r<NB?BUNDLED[r].fam:(userFonts[r-NB]?userFonts[r-NB].family:null); }

/* ---------- grid ---------- */
function render(items){
  grid.classList.remove('badges');
  grid.classList.toggle('userfont', !!curFont);
  if(curFont) grid.style.setProperty('--cf','"'+curFont+'"'); else grid.style.removeProperty('--cf');
  grid.innerHTML='';
  if(!items.length){grid.innerHTML='<div id="empty">nada aqui</div>';return;}
  const CAP=8000, frag=document.createDocumentFragment();
  for(const [ch,nm] of items.slice(0,CAP)){
    const d=document.createElement('div');d.className='cell'+(favs.has(ch)?' fav':'');
    d.textContent=ch;d.tabIndex=0;d.dataset.ch=ch;d.dataset.nm=nm;
    if(colors[ch]&&okColor(colors[ch]))d.style.color=colors[ch];
    if(!curFont&&glyphFont[ch])d.style.fontFamily='"'+glyphFont[ch]+'",UD';
    d.setAttribute('role','option');d.setAttribute('aria-label',nm+' '+ch);
    if(namesOn())d.appendChild(nameLabel(nm,ch));
    frag.appendChild(d);
  }
  grid.appendChild(frag);
  if(items.length>CAP){const n=document.createElement('div');n.id='empty';
    n.textContent='mostrando os primeiros '+CAP+' de '+items.length+' — refine a busca';grid.appendChild(n);}
}
function select(i){
  activeCat=i;
  curFont=famFor(i);
  [...sidebar.querySelectorAll('.sb-row')].forEach(r=>r.classList.toggle('on',+r.dataset.idx===i));
  if(i===BIDX){renderBadges();grid.scrollTop=0;return;}
  {const imc=IMGCATS.find(c=>c.idx===i); if(imc){renderImgCat(imc.items,imc.big,imc.mono);grid.scrollTop=0;return;}}
  if(i===KIDX){renderKaomoji();grid.scrollTop=0;return;}
  if(i===FIDX){renderFlags();grid.scrollTop=0;return;}
  render(itemsFor(i)); grid.scrollTop=0;
  if(i>=3 && i<UBASE && DATA[i-3] && DATA[i-3].t==='Frações') prependFractionBuilder();
}
function prependFractionBuilder(){
  const bar=document.createElement('div');bar.id='fracbuilder';
  bar.innerHTML='<span class="fb-lbl">Montar fração</span>'+
    '<input class="fb-in" id="fbNum" type="number" value="3" min="0" aria-label="numerador">'+
    '<span class="fb-slash">⁄</span>'+
    '<input class="fb-in" id="fbDen" type="number" value="8" min="1" aria-label="denominador">'+
    '<span class="fb-eq">=</span>'+
    '<button class="fb-out" id="fbOut" title="Copiar fração"></button>';
  grid.insertBefore(bar, grid.firstChild);
  const num=document.getElementById('fbNum'),den=document.getElementById('fbDen'),out=document.getElementById('fbOut');
  const SUP='⁰¹²³⁴⁵⁶⁷⁸⁹',SUB='₀₁₂₃₄₅₆₇₈₉';
  function build(){
    const n=(num.value||'').replace(/[^0-9]/g,''),d=(den.value||'').replace(/[^0-9]/g,'');
    const s=[...n].map(c=>SUP[+c]).join('')+'⁄'+[...d].map(c=>SUB[+c]).join('');
    out.textContent=s; return s;
  }
  num.oninput=build; den.oninput=build;
  out.onclick=()=>copy(build());
  build();
}
function renderBadges(){
  grid.classList.remove('userfont');grid.style.removeProperty('--cf');grid.classList.add('badges');
  grid.innerHTML='';
  const frag=document.createDocumentFragment();
  for(const b of BADGES){
    const d=document.createElement('div');d.className='cell badge';d.tabIndex=0;d.title=b.t;
    const im=document.createElement('img');im.src=b.u;im.alt=b.t;im.draggable=true;
    d.appendChild(im);d.onclick=()=>copyImage(b.u,b.t);
    frag.appendChild(d);
  }
  grid.appendChild(frag);
}
function renderImgCat(list, big, mono){
  grid.classList.remove('userfont');grid.style.removeProperty('--cf');grid.classList.add('badges');
  grid.innerHTML='';
  const frag=document.createDocumentFragment();
  for(const b of list){
    const d=document.createElement('div');d.className='cell badge'+(big?' i3d':'')+(mono?' monoi':'');d.tabIndex=0;d.title=b.t;
    const im=document.createElement('img');im.src=b.u;im.alt=b.t;im.draggable=true;
    d.appendChild(im);d.onclick=()=>copyImage(b.u,b.t);
    frag.appendChild(d);
  }
  grid.appendChild(frag);
}
function renderKaomoji(){
  grid.classList.remove('userfont');grid.style.removeProperty('--cf');grid.classList.add('badges');
  grid.innerHTML='';
  const frag=document.createDocumentFragment();
  for(const k of KAOMOJI){
    const d=document.createElement('div');d.className='cell kao';d.tabIndex=0;d.title=k[0];d.textContent=k[0];
    d.onclick=()=>copyText(k[0]);
    frag.appendChild(d);
  }
  grid.appendChild(frag);
}
function renderMixed(items){
  grid.classList.remove('userfont');grid.style.removeProperty('--cf');
  grid.classList.toggle('badges', items.some(it=>it.k==='badge'||it.k==='kao'));
  grid.innerHTML='';
  if(!items.length){grid.innerHTML='<div id="empty">nada encontrado</div>';return;}
  const frag=document.createDocumentFragment();
  for(const it of items.slice(0,6000)){
    const d=document.createElement('div');d.tabIndex=0;
    if(it.k==='badge'){d.className='cell badge';d.title=it.label;
      const im=document.createElement('img');im.src=it.u;im.alt=it.label;im.draggable=true;d.appendChild(im);d.onclick=()=>copyImage(it.u,it.label);}
    else if(it.k==='kao'){d.className='cell kao';d.title=it.s;d.textContent=it.s;d.onclick=()=>copyText(it.s);}
    else if(it.k==='flag'){d.className='cell';d.title=it.label;d.textContent=it.s;
      d.style.fontFamily='"Apple Color Emoji","Twemoji Mozilla",sans-serif';d.style.fontVariantEmoji='emoji';d.onclick=()=>copyText(it.s);}
    else {d.className='cell'+(favs.has(it.ch)?' fav':'');d.textContent=it.ch;d.dataset.ch=it.ch;d.dataset.nm=it.nm;
      if(colors[it.ch]&&okColor(colors[it.ch]))d.style.color=colors[it.ch];
      if(glyphFont[it.ch])d.style.fontFamily='"'+glyphFont[it.ch]+'",UD';
      d.setAttribute('role','option');d.setAttribute('aria-label',it.nm+' '+it.ch);
      if(namesOn())d.appendChild(nameLabel(it.nm,it.ch));}
    frag.appendChild(d);
  }
  grid.appendChild(frag);
}
function renderFlags(){
  grid.classList.remove('userfont','badges');grid.style.removeProperty('--cf');
  grid.innerHTML='';
  const frag=document.createDocumentFragment();
  for(const bf of BANDEIRAS){
    const d=document.createElement('div');d.className='cell';d.tabIndex=0;d.title=bf[0];d.textContent=bf[1];
    d.style.fontFamily='"Apple Color Emoji","Twemoji Mozilla",sans-serif';d.style.fontVariantEmoji='emoji';
    d.onclick=()=>copyText(bf[1]);
    frag.appendChild(d);
  }
  grid.appendChild(frag);
}
function copyImage(u,label){
  if(window.__nativeCopyImage){try{window.__nativeCopyImage(u);showToast('🏷',label+' copiada');return;}catch(e){}}
  fetch(u).then(r=>r.blob()).then(b=>{
    if(navigator.clipboard&&navigator.clipboard.write&&window.ClipboardItem){
      return navigator.clipboard.write([new ClipboardItem({'image/png':b})]).then(()=>showToast('🏷',label+' copiada'));
    } throw 0;
  }).catch(()=>showToast('','arraste a etiqueta p/ a nota'));
}

/* ---------- inspector ---------- */
function updateInspector(ch,nm){
  sel=ch; const cp=ch.codePointAt(0), h=hex(ch), ech=esc(ch);
  const ifam=curFont||glyphFont[ch];
  const stylep=(ifam?'font-family:&quot;'+esc(ifam)+'&quot;,var(--font);':'')+((colors[ch]&&okColor(colors[ch]))?'color:'+colors[ch]+';':'');
  const gstyle = stylep?' style="'+stylep+'"':'';
  const forms=[['U+'+h,'U+'+h],['&amp;#'+cp+';','&#'+cp+';'],['&amp;#x'+h+';','&#x'+h+';'],['\\u'+h,'\\u'+h],['CSS \\'+h,'\\'+h+' ']];
  const chips=forms.map((f,i)=>'<button class="chip" data-i="'+i+'">'+f[0]+'</button>').join('');
  inspector.innerHTML=
    '<div id="insGlyph"'+gstyle+'>'+ech+'</div>'+
    '<div id="insName">'+esc(nm)+'</div>'+
    '<div id="insMeta">U+'+h+' &nbsp;·&nbsp; &amp;#'+cp+'; &nbsp;·&nbsp; &amp;#x'+h+';</div>'+
    '<div class="ins-btns"><button class="ibtn primary" id="ibCopy">Copiar caractere</button>'+
      '<button class="ibtn ghost" id="ibFav">'+(favs.has(ch)?'★ Favorito':'☆ Favoritar')+'</button></div>'+
    '<div class="ins-sec">Cor &amp; visibilidade</div>'+
    '<div class="ins-row">'+
      '<label class="clab"><input type="color" id="ibColor" value="'+((colors[ch]&&toRRGGBB(colors[ch]))||'#0a84ff')+'"> Colorir</label>'+
      ((colors[ch])?'<button class="chip" id="ibNoColor">Remover cor</button>':'')+
      '<button class="chip" id="ibHide">'+(hidden.has(ch)?'▣ Mostrar':'⊘ Ocultar')+'</button>'+
    '</div>'+
    '<div class="palette">'+PALETTE.map(c=>'<button class="csw" data-c="'+c+'" title="'+c+'" style="background:'+c+'"></button>').join('')+'</div>'+
    ((cp>=0x1F000||(cp>=0x2600&&cp<=0x27BF))?'<div class="hint">A cor não afeta emoji colorido (troque para Mono)</div>':'')+
    '<div class="ins-sec">Copiar como</div><div id="insChips">'+chips+'</div>'+
    '<div class="ins-sec">Variações de fonte</div><div id="insVars"></div>'+
    (('queryLocalFonts' in window)?'<button class="ibtn ghost" id="ibAll" style="margin-top:8px">＋ Todas as fontes do sistema</button>':'');
  document.getElementById('ibCopy').onclick=()=>copy(ch);
  document.getElementById('ibFav').onclick=()=>{toggleFav(ch);updateInspector(ch,nm);};
  inspector.querySelectorAll('.chip').forEach(b=>b.onclick=()=>copyText(forms[+b.dataset.i][1]));
  const ab=document.getElementById('ibAll'); if(ab) ab.onclick=()=>showAllFonts(ch,ab);
  const cin=document.getElementById('ibColor'); if(cin){cin.oninput=()=>setColor(ch,cin.value); cin.onchange=()=>updateInspector(ch,nm);}
  const nc=document.getElementById('ibNoColor'); if(nc) nc.onclick=()=>clearColor(ch,nm);
  const hb=document.getElementById('ibHide'); if(hb) hb.onclick=()=>setHidden(ch,nm,!hidden.has(ch));
  inspector.querySelectorAll('.csw').forEach(b=>b.onclick=()=>{setColor(ch,b.dataset.c);updateInspector(ch,nm);});
  clearTimeout(_varTimer); _varTimer=setTimeout(function(){renderVariations(ch);},16);
}
let _varTimer=null;
function renderVariations(ch){
  if(sel!==ch)return;
  const vars=document.getElementById('insVars'); if(!vars)return;
  const ech=esc(ch);
  const ifam=curFont||glyphFont[ch];
  const fonts = ifam ? [['(esta fonte)',ifam],...VARFONTS] : VARFONTS;
  vars.innerHTML=fonts.map(function(p){return '<div class="vsw" title="'+esc(p[1])+'" style="font-family:&quot;'+esc(p[1])+'&quot;,UD"><div class="vg">'+ech+'</div><div class="vl">'+esc(p[0])+'</div></div>';}).join('');
  vars.querySelectorAll('.vsw').forEach(function(v){v.onclick=function(){copy(ch);};});
}
function setColor(ch,v){if(!okColor(v))return;colors[ch]=v;saveColors();
  const c=grid.querySelector('.cell[data-ch="'+CSS.escape(ch)+'"]');if(c)c.style.color=v;
  const ig=document.getElementById('insGlyph');if(ig)ig.style.color=v;}
function clearColor(ch,nm){delete colors[ch];saveColors();
  const c=grid.querySelector('.cell[data-ch="'+CSS.escape(ch)+'"]');if(c)c.style.color='';
  updateInspector(ch,nm);}
function setHidden(ch,nm,on){if(on)hidden.add(ch);else hidden.delete(ch);saveHidden();
  buildSidebar();
  if(search.value.trim())doSearch();else render(itemsFor(activeCat));
  updateInspector(ch,nm);}
let LOCALFAMS=null;
async function showAllFonts(ch,btn){
  btn.disabled=true; btn.textContent='Carregando…';
  try{
    if(!LOCALFAMS){const arr=await window.queryLocalFonts();
      LOCALFAMS=[...new Set(arr.map(f=>f.family))].sort((a,b)=>a.localeCompare(b));}
    const vars=document.getElementById('insVars'); if(!vars)return;
    vars.innerHTML='';
    const cv=document.createElement('canvas');cv.width=cv.height=26;const x=cv.getContext('2d');
    const seen=new Set();
    for(const fam of LOCALFAMS){
      const ff=fam.replace(/["\\]/g,'');
      x.clearRect(0,0,26,26);x.font='18px "'+ff+'"';x.textBaseline='top';x.fillText(ch,3,3);
      const sig=cv.toDataURL();
      if(seen.has(sig))continue; seen.add(sig);
      const d=document.createElement('div');d.className='vsw';d.title=fam;d.style.fontFamily='"'+ff+'",UD';
      const g=document.createElement('div');g.className='vg';g.textContent=ch;
      const l=document.createElement('div');l.className='vl';l.textContent=fam;
      d.append(g,l);d.onclick=()=>copy(ch);vars.appendChild(d);
    }
    btn.textContent=seen.size+' variações · '+LOCALFAMS.length+' fontes';
  }catch(e){ btn.textContent='Sem permissão de fontes'; btn.disabled=false; }
}

/* ---------- copiar ---------- */
function writeClip(t){t=String(t);
  if(window.__nativeCopy){try{window.__nativeCopy(t);return Promise.resolve();}catch(e){}}
  return (navigator.clipboard&&navigator.clipboard.writeText)?navigator.clipboard.writeText(t):Promise.reject();}
function fallbackCopy(t,ok){const ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';ta.style.opacity='0';
  document.body.appendChild(ta);ta.focus();ta.select();let s=false;try{s=document.execCommand('copy');}catch(e){}ta.remove();
  if(s)ok&&ok();else showToast('','falhou copiar');}
function recordRecent(ch){recent=[ch,...recent.filter(x=>x!==ch)].slice(0,60);localStorage.setItem(LS_REC,JSON.stringify(recent));
  const r=sidebar.querySelector('.sb-row[data-idx="0"] .sb-ct');if(r)r.textContent=recent.length;
  if(activeCat===0)render(itemsFor(0));}
function onCopied(ch){showToast(ch,'copiado');recordRecent(ch);}
function copy(ch){writeClip(ch).then(()=>onCopied(ch)).catch(()=>fallbackCopy(ch,()=>onCopied(ch)));}
function copyText(t){writeClip(t).then(()=>showToast('',t+' copiado')).catch(()=>fallbackCopy(t,()=>showToast('',t+' copiado')));}
function toggleFav(ch){if(favs.has(ch))favs.delete(ch);else favs.add(ch);localStorage.setItem(LS_FAV,JSON.stringify([...favs]));
  const r=sidebar.querySelector('.sb-row[data-idx="1"] .sb-ct');if(r)r.textContent=favs.size;
  if(activeCat===1)render(itemsFor(1));
  else{const c=grid.querySelector('.cell[data-ch="'+CSS.escape(ch)+'"]');if(c)c.classList.toggle('fav',favs.has(ch));}}
let tT;function showToast(g,m){toast.textContent='';
  if(g){const s=document.createElement('span');s.className='tg';s.textContent=g;toast.appendChild(s);toast.appendChild(document.createTextNode(' '));}
  toast.appendChild(document.createTextNode(m));
  toast.classList.add('show');clearTimeout(tT);tT=setTimeout(()=>toast.classList.remove('show'),1150);}

/* ---------- eventos ---------- */
grid.addEventListener('click',e=>{const c=e.target.closest('.cell');if(c&&c.dataset.ch){updateInspector(c.dataset.ch,c.dataset.nm);copy(c.dataset.ch);}});
grid.addEventListener('contextmenu',e=>{const c=e.target.closest('.cell');if(c&&c.dataset.ch){e.preventDefault();toggleFav(c.dataset.ch);}});
grid.addEventListener('focusin',e=>{const c=e.target.closest('.cell');if(c&&c.dataset.ch)updateInspector(c.dataset.ch,c.dataset.nm);});

document.getElementById('impBtn').onclick=()=>fileInput.click();
fileInput.addEventListener('change',async e=>{for(const f of e.target.files)await importFile(f);fileInput.value='';});
let dc=0;
window.addEventListener('dragenter',e=>{e.preventDefault();dc++;dropEl.classList.add('show');});
window.addEventListener('dragover',e=>e.preventDefault());
window.addEventListener('dragleave',e=>{dc--;if(dc<=0)dropEl.classList.remove('show');});
window.addEventListener('drop',async e=>{e.preventDefault();dc=0;dropEl.classList.remove('show');
  for(const f of e.dataTransfer.files)await importFile(f);});

let sT;search.addEventListener('input',()=>{clearTimeout(sT);sT=setTimeout(doSearch,110);});
function doSearch(){const raw=search.value.trim(), q=raw.toLowerCase();
  if(!q){select(activeCat<3?firstVisibleCat():activeCat);return;}
  [...sidebar.querySelectorAll('.sb-row')].forEach(r=>r.classList.remove('on'));
  curFont=null; const res=[], qhex=q.replace(/^(u\+|0x|&#x|\\u)/,'').replace(/;$/,'');
  for(const b of BADGES) if(b.t.toLowerCase().includes(q)) res.push({k:'badge',u:b.u,label:b.t});
  for(const c of IMGCATS) for(const b of c.items) if((b.t+' '+(b.kw||'')).toLowerCase().includes(q)) res.push({k:'badge',u:b.u,label:b.t});
  for(const fl of BANDEIRAS) if(fl[0].toLowerCase().includes(q)) res.push({k:'flag',s:fl[1],label:fl[0]});
  for(const km of KAOMOJI) if((km[1]||'').includes(q)) res.push({k:'kao',s:km[0]});
  for(const c of DATA)for(const [ch,nm] of c.i){
    if(hidden.has(ch))continue;
    if(ch===raw||nm.toLowerCase().includes(q)||hex(ch).toLowerCase().includes(qhex)){res.push({k:'char',ch:ch,nm:nm});if(res.length>=8000)break;}}
  renderMixed(res);}

document.getElementById('seg').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  [...e.currentTarget.children].forEach(x=>x.classList.toggle('on',x===b));
  document.body.classList.toggle('mono',b.dataset.mode==='mono');});

document.addEventListener('keydown',e=>{
  if(e.key==='/'&&document.activeElement!==search){e.preventDefault();search.focus();return;}
  if(e.key==='Escape'){search.value='';search.blur();select(activeCat<3?firstVisibleCat():activeCat);return;}
  if(document.activeElement===search)return;
  const cells=[...grid.querySelectorAll('.cell')];if(!cells.length)return;
  const cur=document.activeElement.classList&&document.activeElement.classList.contains('cell')?cells.indexOf(document.activeElement):-1;
  const cs=parseInt(getComputedStyle(document.documentElement).getPropertyValue('--cs'))||58;
  const cols=Math.max(1,Math.floor((grid.clientWidth-28+8)/(cs+8)));
  let ni=cur;
  if(e.key==='ArrowRight')ni=cur+1;else if(e.key==='ArrowLeft')ni=cur-1;
  else if(e.key==='ArrowDown')ni=cur+cols;else if(e.key==='ArrowUp')ni=cur-cols;
  else if(e.key==='Enter'&&cur>=0){copy(cells[cur].dataset.ch);return;} else return;
  e.preventDefault();if(ni<0)ni=0;if(ni>=cells.length)ni=cells.length-1;cells[ni].focus();});

/* ---------- start ---------- */
const szRange=document.getElementById('szRange'), namesBtn=document.getElementById('namesBtn'), outlineBtn=document.getElementById('outlineBtn');
function reselect(){ if(search.value.trim())doSearch(); else select(activeCat); }
szRange.oninput=()=>{document.documentElement.style.setProperty('--cs',szRange.value+'px');localStorage.setItem(LS_SIZE,szRange.value);};
namesBtn.onclick=()=>{const on=document.body.classList.toggle('names');namesBtn.classList.toggle('on',on);localStorage.setItem(LS_NAMES,on?'1':'0');reselect();};
outlineBtn.onclick=()=>{const on=document.body.classList.toggle('outline');outlineBtn.classList.toggle('on',on);outlineBtn.textContent=on?'● Sólido':'◌ Contorno';localStorage.setItem(LS_OUTLINE,on?'1':'0');};
(function(){const s=localStorage.getItem(LS_SIZE);if(s){szRange.value=s;document.documentElement.style.setProperty('--cs',s+'px');}
  if(localStorage.getItem(LS_NAMES)==='1'){document.body.classList.add('names');namesBtn.classList.add('on');}
  if(localStorage.getItem(LS_OUTLINE)==='1'){document.body.classList.add('outline');outlineBtn.classList.add('on');outlineBtn.textContent='● Sólido';}})();
document.body.classList.add('mono');
learnGlyphFonts();
buildSidebar(); select(firstVisibleCat());
(async()=>{ try{ db=await openDB(); const recs=await idbAll();
  for(const r of recs){ try{ await addFontCore(r.buf, r.label, r.id);}catch(e){} }
  learnGlyphFonts();
  if(userFonts.length){ buildSidebar(); if(activeCat<3) render(itemsFor(activeCat)); }
}catch(e){} })();
if('serviceWorker' in navigator && location.protocol==='https:'){
  addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
}
</script>
</body>
</html>
"""

out_dir=os.path.expanduser("~/Documents/caracteres" if PUBLIC else "~/Downloads/CharPicker")
os.makedirs(out_dir,exist_ok=True)
html_out=(TEMPLATE.replace("__BADGES__",BADGES_JSON)
                  .replace("__IMGCATS__",IMGCATS_JSON)
                  .replace("__KAOMOJI__",KAOMOJI_JSON)
                  .replace("__BANDEIRAS__",BANDEIRAS_JSON)
                  .replace("__FONTFACE__",FONTFACE_CSS)
                  .replace("__BUNDLED__",BUNDLED_JSON)
                  .replace("__DATA__",DATA_JSON))
path=os.path.join(out_dir,"index.html")
open(path,"w",encoding="utf-8").write(html_out)
print("Categorias:",len(data),"| Caracteres:",total)
print("Fontes embutidas:",len(bundled),"| glifos embutidos:",sum(len(b['items']) for b in bundled),"|",emb_kb//1024,"MB de fonte")
print("HTML:",round(len(html_out)/1024/1024,1),"MB |",path)
