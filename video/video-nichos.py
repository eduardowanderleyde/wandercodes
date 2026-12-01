# Anúncio 9:16 (nichos): gancho pra consultório + lista de profissões + sites reais + WhatsApp.
# Uso: python3 -I video/video-nichos.py [emblema.png] [capa.png]  -> video/anuncio-nichos.mp4
# Não mostra endereço (nem duckdns, nem domínio, nem barra de URL, nem URL no CTA).
# Nichos sem site real entram só como texto (não como cliente). Sites reais: Dra. Niedja, Toca, Bacurau.
import pathlib, subprocess, sys, math, tempfile, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

R = pathlib.Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
FUNDO, TEXTO, SUAVE, ACENTO, ROXO = (10, 10, 13), (246, 244, 238), (150, 152, 160), (200, 240, 49), (124, 92, 255)
AV = "/System/Library/Fonts/Avenir Next.ttc"
MONO = "/System/Library/Fonts/SFNSMono.ttf"
heavy = lambda s: ImageFont.truetype(AV, s, index=8)
demi = lambda s: ImageFont.truetype(AV, s, index=2)
mono = lambda s: ImageFont.truetype(MONO, s)
ease = lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3

emb_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R / "divulgacao" / "ia" / "emblema-ia.png"
capa_path = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else R / "divulgacao" / "ia" / "capa-site-ia.png"
emblema = Image.open(emb_path).convert("RGB")
capa = Image.open(capa_path).convert("RGB")
capa = capa.resize((capa.width * 2, capa.height * 2), Image.LANCZOS)
CAPA_BASE = capa
TELA = (370, 1074, 1260, 1634)
CELULAR = (1178, 1304, 1466, 1896)
cel_img = capa.crop(CELULAR)
cel_mask = Image.new("L", cel_img.size, 0)
ImageDraw.Draw(cel_mask).rounded_rectangle((0, 0, *cel_img.size), 52, fill=255)

def quadros(video, ini, fim, n, larg, alt, x="(iw-ow)/2"):
    dur = fim - ini
    vf = f"fps={n / dur:.5f},scale=-2:{alt},crop={larg}:{alt}:{x}:0"
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ini), "-t", str(dur), "-i", str(video),
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    tam = larg * alt * 3
    fr = [Image.frombytes("RGB", (larg, alt), out[i:i + tam]) for i in range(0, len(out) - tam + 1, tam)]
    return (fr + [fr[-1]] * n)[:n]

# (nome, duração, linhas; palavras entre * ficam em verde)
CENAS = [
    ("gancho", 2.4, ["Seu consultório", "só existe", "*no Instagram?*"]),
    ("nichos", 4.2, ["Eu faço *sites*", "aqui em Recife."]),
    ("niedja", 4.6, ["Consultório?", "*Agendamento*", "no WhatsApp."]),
    ("outros", 3.8, ["Banda e espaço", "*cultural.*"]),
    ("fim", 4.8, None),
]
TOTAL = sum(c[1] for c in CENAS)
nq = lambda i: round(CENAS[i][1] * FPS)
CARD = (1000, 562)
# Rolagem ~2,25x, trechos com conteúdo (sem agenda vazia, sem rodapé).
SITE_NIEDJA = quadros(R / "fonte" / "dra-niedja-tour.mp4", 1.0, 1.0 + nq(2) / FPS * 2.25, nq(2), *CARD)
_n_out = nq(3)
_n_half = _n_out // 2
SITE_TOCA = quadros(R / "fonte" / "toca-do-cuco-vitrine-16x9.mp4", 26.0, 26.0 + _n_half / FPS * 2.25, _n_half, *CARD)
SITE_BAC = quadros(R / "fonte" / "casa-bacurau-vitrine-16x9.mp4", 22.5, 22.5 + (_n_out - _n_half) / FPS * 2.25, _n_out - _n_half, *CARD)

NICHOS = [
    "Médico?",
    "Psicólogo?",
    "Dentista?",
    "Advogado?",
    "Nutricionista?",
    "Personal trainer?",
    "Salão e estética?",
]

def fazer_fundo():
    im = Image.new("RGB", (W, H), FUNDO)
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    d.ellipse((-200, -700, W + 200, 500), fill=55)
    im.paste(ROXO, (0, 0), g.filter(ImageFilter.GaussianBlur(220)))
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    d.ellipse((150, 1650, W - 150, 2300), fill=45)
    im.paste(ACENTO, (0, 0), g.filter(ImageFilter.GaussianBlur(240)))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(16, 16, 20))
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(16, 16, 20))
    return im
FUNDO_IMG = fazer_fundo()

def topo(base, t_global):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((70, 70, W - 70, 78), 4, fill=(40, 40, 48))
    d.rounded_rectangle((70, 70, 70 + max(10, (W - 140) * min(1, t_global / TOTAL)), 78), 4, fill=ACENTO)
    d.text((70, 104), ">_ wandercodes", font=mono(34), fill=ACENTO)

def centro(d, y, txt, ft, cor):
    w = d.textlength(txt, font=ft); d.text(((W - w) / 2, y), txt, font=ft, fill=cor)

def frase(base, linhas, t, y0, tam=94, passo=0.11, adianto=0.0):
    d = ImageDraw.Draw(base); ft = heavy(tam); alt = round(tam * 1.2)
    n = 0
    for i, linha in enumerate(linhas):
        palavras = linha.split(" ")
        larg = d.textlength(" ".join(p.strip("*") for p in palavras), font=ft)
        x = (W - larg) / 2; y = y0 + i * alt
        verde = False
        for p in palavras:
            if p.startswith("*"): verde = True
            limpa = p.strip("*")
            a = ease((t + adianto - passo * n) / 0.3)
            if a > 0:
                cor = ACENTO if verde else TEXTO
                camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(camada)
                dd.text((x, y + 26 * (1 - a)), limpa, font=ft, fill=cor + (round(255 * a),))
                base.paste(camada, (0, 0), camada)
            if p.endswith("*"): verde = False
            x += d.textlength(limpa + " ", font=ft); n += 1

def selo(base, y, rotulo, t):
    d = ImageDraw.Draw(base); ft = mono(32)
    txt = "NO AR  ·  " + rotulo
    w = d.textlength(txt, font=ft) + 50 + 28
    x = (W - w) / 2
    d.rounded_rectangle((x, y, x + w, y + 58), 29, outline=(60, 62, 70), width=2, fill=(18, 18, 22))
    pis = 0.5 + 0.5 * math.sin(t * 7)
    cor = tuple(round(c * (0.55 + 0.45 * pis)) for c in ACENTO)
    d.ellipse((x + 22, y + 21, x + 38, y + 37), fill=cor)
    d.text((x + 50, y + 11), txt, font=ft, fill=TEXTO)

def janela(base, img, cy):
    # Janela de navegador sem barra de endereço.
    bw, bh = CARD; barra = 58
    x = (W - bw) // 2; y = cy - (bh + barra) // 2
    s = Image.new("L", (W, H), 0)
    ImageDraw.Draw(s).rounded_rectangle((x - 6, y - 6, x + bw + 6, y + bh + barra + 6), 34, fill=110)
    base.paste(ACENTO, (0, 0), s.filter(ImageFilter.GaussianBlur(45)))
    jan = Image.new("RGB", (bw, bh + barra), (28, 28, 34))
    dj = ImageDraw.Draw(jan)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        dj.ellipse((24 + i * 30, 20, 42 + i * 30, 38), fill=c)
    jan.paste(img, (0, barra))
    m = Image.new("L", jan.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *jan.size), 28, fill=255)
    base.paste(jan, (x, y), m)

def capa_recortada(tela_img, z, brilho_tela=1.0):
    capa = CAPA_BASE.copy()
    if tela_img is not None:
        if brilho_tela < 1: tela_img = ImageEnhance.Brightness(tela_img).enhance(brilho_tela)
        capa.paste(tela_img, TELA[:2])
        capa.paste(cel_img, CELULAR[:2], cel_mask)
    s = W / capa.width * z
    p = capa.resize((round(capa.width * s), round(capa.height * s)), Image.LANCZOS)
    s1 = W / capa.width; cy = (TELA[1] + TELA[3]) / 2
    x = round(((TELA[0] + TELA[2]) / 2) * s - W / 2) if z > 1 else (p.width - W) // 2
    y = round(cy * s - (cy * s1 - round(capa.height * s1 * 0.1)))
    recorte = p.crop((x, y, x + W, y + 1180))
    m = Image.new("L", (W, 1180), 255); dm = ImageDraw.Draw(m)
    for yy in range(0, 140): dm.line([(0, yy), (W, yy)], fill=round(255 * yy / 140))
    for yy in range(800, 1180): dm.line([(0, yy), (W, yy)], fill=round(255 * (1 - (yy - 800) / 380)))
    return recorte, m

TELA_APAGADA = Image.new("RGB", (TELA[2] - TELA[0], TELA[3] - TELA[1]), (6, 6, 8))

def cena_gancho(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    recorte, m = capa_recortada(TELA_APAGADA, 1.0)
    recorte = ImageEnhance.Brightness(recorte).enhance(0.35)
    base.paste(recorte, (0, 150), m)
    topo(base, tg)
    frase(base, linhas, t, 640, tam=110, passo=0.12, adianto=0.85)
    return base

def cena_nichos(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    topo(base, tg)
    # rótulo: deixa claro que é lista de profissões, não clientes
    a0 = ease((t + 0.2) / 0.28)
    if a0 > 0:
        camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(camada)
        ft = mono(32); txt = "pra você que é"
        w = dd.textlength(txt, font=ft)
        dd.text(((W - w) / 2, 210), txt, font=ft, fill=SUAVE + (round(255 * a0),))
        base.paste(camada, (0, 0), camada)
    ft = heavy(78); alt = 94; y0 = 290
    for i, nome in enumerate(NICHOS):
        a = ease((t + 0.18 - i * 0.24) / 0.28)
        if a <= 0:
            continue
        stem, q = nome[:-1], nome[-1]
        larg = ft.getlength(stem + q) if hasattr(ft, "getlength") else ImageDraw.Draw(base).textlength(stem + q, font=ft)
        x = (W - larg) / 2
        y = y0 + i * alt
        camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(camada)
        aa = round(255 * a)
        dy = y + 22 * (1 - a)
        dd.text((x, dy), stem, font=ft, fill=TEXTO + (aa,))
        dd.text((x + dd.textlength(stem, font=ft), dy), q, font=ft, fill=ACENTO + (aa,))
        base.paste(camada, (0, 0), camada)
    frase(base, linhas, t - 1.55, 1480, tam=72, passo=0.10, adianto=0.2)
    return base

def pick(qs, t):
    return qs[min(max(0, round(t * FPS)), len(qs) - 1)]

def cena_niedja(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    topo(base, tg)
    selo(base, 250, "pediatra  ·  Dra. Niedja", t)
    janela(base, pick(SITE_NIEDJA, t), 700)
    frase(base, linhas, t, 1200, tam=100, adianto=0.55)
    return base

def cena_outros(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    topo(base, tg)
    mid = dur / 2
    fade = 0.18
    if t <= mid - fade / 2:
        img, rotulo, tt = pick(SITE_TOCA, t), "banda  ·  Toca do Cuco", t
    elif t >= mid + fade / 2:
        img, rotulo, tt = pick(SITE_BAC, t - mid), "espaço cultural  ·  Casa Bacurau", t - mid
    else:
        a = ease((t - (mid - fade / 2)) / fade)
        img = Image.blend(pick(SITE_TOCA, mid - fade / 2), pick(SITE_BAC, 0), a)
        rotulo = "banda  ·  Toca do Cuco" if a < 0.5 else "espaço cultural  ·  Casa Bacurau"
        tt = t
    selo(base, 250, rotulo, t)
    janela(base, img, 700)
    frase(base, linhas, t, 1200, tam=100, adianto=0.55)
    return base

def cena_fim(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    p = emblema.resize((340, round(emblema.height * 340 / emblema.width)), Image.LANCZOS)
    mk = Image.new("L", p.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, *p.size), 30, fill=255)
    x, y = (W - p.width) // 2, 200
    s = Image.new("L", (W, H), 0); ImageDraw.Draw(s).rounded_rectangle((x - 6, y - 6, x + p.width + 6, y + p.height + 6), 36, fill=110)
    base.paste(ACENTO, (0, 0), s.filter(ImageFilter.GaussianBlur(45)))
    base.paste(p, (x, y), mk)
    topo(base, tg)
    frase(base, ["Bora colocar", "o seu *no ar?*"], t, 640, tam=104, adianto=0.70)
    d = ImageDraw.Draw(base)
    a = ease((t - 0.45) / 0.35)
    if a > 0:
        pulso = 1 + 0.035 * (0.5 + 0.5 * math.sin(t * 5))
        bw, bh = round(800 * pulso), round(140 * pulso)
        cy = 1010 + round(30 * (1 - a))
        d.rounded_rectangle(((W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2), bh // 2, fill=ACENTO)
        centro(d, cy - 40, "Chame no WhatsApp", heavy(60), FUNDO)
        centro(d, 1130, "(81) 99490-8227", heavy(82), TEXTO)
    b = ease((t - 0.9) / 0.4)
    if b > 0:
        ft = heavy(56); txt1, txt2 = "Sites que dão vontade de ", "entrar."
        w = d.textlength(txt1 + txt2, font=ft); x0 = (W - w) / 2
        d.line([(W / 2 - 60, 1400), (W / 2 + 60, 1400)], fill=(60, 62, 70), width=3)
        d.text((x0, 1440), txt1, font=ft, fill=TEXTO)
        d.text((x0 + d.textlength(txt1, font=ft), 1440), txt2, font=ft, fill=ACENTO)
    return base

FUNCOES = {
    "gancho": cena_gancho,
    "nichos": cena_nichos,
    "niedja": cena_niedja,
    "outros": cena_outros,
    "fim": cena_fim,
}

saida = R / "video" / "anuncio-nichos.mp4"
musica = R / "fonte" / "musica" / "tropic-fuse.mp3"
fd, mute_path = tempfile.mkstemp(suffix=".mp4"); os.close(fd)
mute = pathlib.Path(mute_path)
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mute)]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
tg = 0.0
for nome, dur, linhas in CENAS:
    n = round(dur * FPS)
    for k in range(n):
        t = k / FPS
        fr = FUNCOES[nome](t, dur, linhas, tg)
        p.stdin.write(fr.tobytes())
        tg += 1 / FPS
p.stdin.close(); rc = p.wait()
if rc != 0:
    mute.unlink(missing_ok=True)
    raise SystemExit(f"ffmpeg vídeo falhou: {rc}")

D = TOTAL
FO = round(D - 1.5, 2)
mux = ["ffmpeg", "-loglevel", "error", "-y", "-i", str(mute), "-i", str(musica),
       "-map", "0:v", "-map", "1:a", "-c:v", "copy",
       "-af", f"atrim=0:{D},afade=t=in:d=0.3,afade=t=out:st={FO}:d=1.5,loudnorm=I=-15:TP=-2,volume=-2.5dB",
       "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", str(saida)]
subprocess.run(mux, check=True)
mute.unlink(missing_ok=True)
print(saida, f"{TOTAL:.1f}s")
