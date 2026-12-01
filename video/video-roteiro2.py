# Anúncio 9:16 (roteiro 2): gancho em pergunta + 3 sites reais rolando + chamada pro WhatsApp.
# Uso: python3 -I video/video-roteiro2.py <emblema.png> <capa.png>  -> video/anuncio-roteiro2.mp4
# Cena 1 (gancho): "Seu negócio só existe no Instagram?" sobre a capa com o notebook apagado.
# Cena 2: o notebook "acende" e o site da wandercodes rola na tela.
# Cena 3: Toca do Cuco rolando numa janela de navegador.
# Cena 4: Casa Bacurau rolando numa janela de navegador.
# Cena 5: chamada final (WhatsApp, telefone, site, frase-marca).
import pathlib, subprocess, sys, math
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

emblema = Image.open(sys.argv[1]).convert("RGB")
capa = Image.open(sys.argv[2]).convert("RGB")
capa = capa.resize((capa.width * 2, capa.height * 2), Image.LANCZOS)
CAPA_BASE = capa
TELA = (370, 1074, 1260, 1634)       # tela do notebook na capa (2x)
CELULAR = (1178, 1304, 1466, 1896)   # celular na frente do notebook (fica por cima)
cel_img = capa.crop(CELULAR)
cel_mask = Image.new("L", cel_img.size, 0)
ImageDraw.Draw(cel_mask).rounded_rectangle((0, 0, *cel_img.size), 52, fill=255)

def quadros(video, ini, fim, n, larg, alt, x="(iw-ow)/2"):
    """n quadros do trecho ini..fim do vídeo (acelerado (fim-ini)/dur vezes), cortados para larg x alt."""
    dur = fim - ini
    vf = f"fps={n / dur:.5f},scale=-2:{alt},crop={larg}:{alt}:{x}:0"
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ini), "-t", str(dur), "-i", str(video),
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    tam = larg * alt * 3
    fr = [Image.frombytes("RGB", (larg, alt), out[i:i + tam]) for i in range(0, len(out) - tam + 1, tam)]
    return (fr + [fr[-1]] * n)[:n]

# (nome, duração, linhas da frase; palavras entre * ficam em verde)
CENAS = [
    ("gancho", 3.0, ["Seu negócio", "só existe", "*no Instagram?*"]),
    ("wc", 3.2, ["Eu faço *sites*", "com design moderno", "aqui em Recife."]),
    ("toca", 4.3, ["Banda?", "Show, galeria", "e *WhatsApp.*"]),
    ("bacurau", 4.0, ["Espaço cultural?", "Agenda, ingresso", "e *lojinha.*"]),
    ("fim", 4.5, None),
]
TOTAL = sum(c[1] for c in CENAS)
nq = lambda i: round(CENAS[i][1] * FPS)
CARD = (1000, 562)  # vídeo 16:9 dentro da janela do navegador
# Trechos com rolagem de verdade; aceleração = (fim-ini)/duração da cena (<= 3x)
SITE_WC = quadros(R / "video" / "wandercodes-tour-16x9.mp4", 8, 17.5, nq(1), TELA[2] - TELA[0], TELA[3] - TELA[1], x=24)  # ~2.3x, para antes do rosto (23 s)
# Toca: ~2,25x (25% mais lenta), banda e depois galeria, pulando a agenda vazia (21–25 s da gravação)
_n1 = nq(2) // 2
SITE_TOCA = quadros(R / "fonte" / "toca-do-cuco-vitrine-16x9.mp4", 15, 15 + _n1 / FPS * 2.25, _n1, *CARD) + \
            quadros(R / "fonte" / "toca-do-cuco-vitrine-16x9.mp4", 25.5, 25.5 + (nq(2) - _n1) / FPS * 2.25, nq(2) - _n1, *CARD)
# Bacurau: ~2,25x, agenda -> lojinha
SITE_BAC = quadros(R / "fonte" / "casa-bacurau-vitrine-16x9.mp4", 24.5 - nq(3) / FPS * 2.25, 24.5, nq(3), *CARD)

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
    """Palavras entram uma a uma, subindo e aparecendo."""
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
    """Etiqueta mono acima da janela: ● NO AR · rótulo (ponto verde piscando)."""
    d = ImageDraw.Draw(base); ft = mono(32)
    txt = "NO AR  ·  " + rotulo
    w = d.textlength(txt, font=ft) + 50 + 28
    x = (W - w) / 2
    d.rounded_rectangle((x, y, x + w, y + 58), 29, outline=(60, 62, 70), width=2, fill=(18, 18, 22))
    pis = 0.5 + 0.5 * math.sin(t * 7)
    cor = tuple(round(c * (0.55 + 0.45 * pis)) for c in ACENTO)
    d.ellipse((x + 22, y + 21, x + 38, y + 37), fill=cor)
    d.text((x + 50, y + 11), txt, font=ft, fill=TEXTO)

def janela(base, img, cy, url):
    """Vídeo do site dentro de uma janela de navegador com brilho verde."""
    bw, bh = CARD; barra = 58
    x = (W - bw) // 2; y = cy - (bh + barra) // 2
    s = Image.new("L", (W, H), 0)
    ImageDraw.Draw(s).rounded_rectangle((x - 6, y - 6, x + bw + 6, y + bh + barra + 6), 34, fill=110)
    base.paste(ACENTO, (0, 0), s.filter(ImageFilter.GaussianBlur(45)))
    jan = Image.new("RGB", (bw, bh + barra), (28, 28, 34))
    dj = ImageDraw.Draw(jan)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        dj.ellipse((24 + i * 30, 20, 42 + i * 30, 38), fill=c)
    if url:
        ft = mono(26); tw = dj.textlength(url, font=ft)
        dj.rounded_rectangle(((bw - tw) / 2 - 26, 12, (bw + tw) / 2 + 26, 46), 17, fill=(44, 44, 52))
        dj.text(((bw - tw) / 2, 15), url, font=ft, fill=(205, 206, 212))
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
    # mantém a tela do notebook no mesmo lugar enquanto o zoom cresce (zoom "na tela")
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
    recorte = ImageEnhance.Brightness(recorte).enhance(0.35)   # cenário escurecido: o foco é a pergunta
    base.paste(recorte, (0, 150), m)
    topo(base, tg)
    # texto grande no meio, primeira palavra já visível no quadro 0
    frase(base, linhas, t, 640, tam=124, passo=0.12, adianto=0.3)
    return base

def cena_wc(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    k = min(round(t * FPS), len(SITE_WC) - 1)
    liga = ease(t / 0.35)  # tela "acende"
    recorte, m = capa_recortada(SITE_WC[k], 1.0 + 0.22 * ease(t / dur), brilho_tela=0.15 + 0.85 * liga)
    base.paste(recorte, (0, 150), m)
    topo(base, tg)
    frase(base, linhas, t, 1340)
    return base

def cena_site(quadros_site, url, rotulo):
    def f(t, dur, linhas, tg):
        base = FUNDO_IMG.copy()
        topo(base, tg)
        selo(base, 250, rotulo, t)
        janela(base, quadros_site[min(round(t * FPS), len(quadros_site) - 1)], 700, url)
        frase(base, linhas, t, 1200, tam=100)
        return base
    return f

def cena_fim(t, dur, linhas, tg):
    base = FUNDO_IMG.copy()
    # emblema pequeno com brilho
    p = emblema.resize((340, round(emblema.height * 340 / emblema.width)), Image.LANCZOS)
    mk = Image.new("L", p.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, *p.size), 30, fill=255)
    x, y = (W - p.width) // 2, 200
    s = Image.new("L", (W, H), 0); ImageDraw.Draw(s).rounded_rectangle((x - 6, y - 6, x + p.width + 6, y + p.height + 6), 36, fill=110)
    base.paste(ACENTO, (0, 0), s.filter(ImageFilter.GaussianBlur(45)))
    base.paste(p, (x, y), mk)
    topo(base, tg)
    frase(base, ["Bora colocar", "o seu *no ar?*"], t, 640, tam=104)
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
    "wc": cena_wc,
    "toca": cena_site(SITE_TOCA, "", "banda · Toca do Cuco"),
    "bacurau": cena_site(SITE_BAC, "", "espaço cultural · Casa Bacurau"),
    "fim": cena_fim,
}

saida = R / "video" / "anuncio-roteiro2.mp4"
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
       "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "96k", str(saida)]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
tg = 0.0; anterior = None
for nome, dur, linhas in CENAS:
    n = round(dur * FPS)
    for k in range(n):
        t = k / FPS
        fr = FUNCOES[nome](t, dur, linhas, tg)
        if anterior is not None and k < 6:
            fr = Image.blend(anterior, fr, (k + 1) / 7)
        p.stdin.write(fr.tobytes())
        ultimo = fr; tg += 1 / FPS
    anterior = ultimo
p.stdin.close(); p.wait()
print(saida, f"{TOTAL:.1f}s")
