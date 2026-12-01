# Anúncio 9:16 com os 3 sites de demonstração (skill cinematográfica) gravados no celular.
# Uso: python3 -I video/video-demos.py <emblema.png>  -> video/anuncio-demos.mp4 (mudo; música é colocada depois)
# Gravações: ~/Sites/demos/_gravacoes/<slug>/q_*.jpg (gravar_demo.mjs, 405x720 @2x).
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
GRAV = pathlib.Path.home() / "Sites/demos/_gravacoes"
ATE = 430  # só a abertura cinematográfica e o começo da 1ª seção

CENAS = [
    ("gancho", 2.8, ["Já imaginou", "o seu negócio", "com um site *assim?*"]),
    ("grao-aurora", 6.5, "cafeteria"),
    ("mare-alta", 6.5, "barbearia"),
    ("clinica-mirante", 6.5, "consultório"),
    ("fim", 4.6, None),
]
TOTAL = sum(c[1] for c in CENAS)

def quadro_site(slug, t, dur):
    k = 1 + min(ATE - 1, round(t / dur * (ATE - 1)))
    return Image.open(GRAV / slug / f"q_{k:04d}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)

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
    txt = "MODELO  ·  " + rotulo
    w = d.textlength(txt, font=ft) + 50 + 28
    x = (W - w) / 2
    d.rounded_rectangle((x, y, x + w, y + 58), 29, outline=(60, 62, 70), width=2, fill=(18, 18, 22))
    pis = 0.5 + 0.5 * math.sin(t * 7)
    cor = tuple(round(c * (0.55 + 0.45 * pis)) for c in ACENTO)
    d.ellipse((x + 22, y + 21, x + 38, y + 37), fill=cor)
    d.text((x + 50, y + 11), txt, font=ft, fill=TEXTO)


def cena_gancho(t, dur, linhas, tg):
    fundo = quadro_site("grao-aurora", 0, 1)
    base = Image.blend(FUNDO_IMG, fundo.filter(ImageFilter.GaussianBlur(14)), 0.22)
    topo(base, tg)
    frase(base, linhas, t, 740, tam=96, passo=0.12, adianto=0.3)
    return base

def cena_site(slug):
    def f(t, dur, rotulo, tg):
        base = quadro_site(slug, t, dur)
        d = ImageDraw.Draw(base)
        d.rectangle((0, 0, W, 12), fill=(10, 10, 13))
        d.rectangle((0, 0, max(10, W * min(1, tg / TOTAL)), 12), fill=ACENTO)
        selo(base, 250, rotulo, t)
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

FUNCOES = {"gancho": cena_gancho, "fim": cena_fim,
           "grao-aurora": cena_site("grao-aurora"), "mare-alta": cena_site("mare-alta"), "clinica-mirante": cena_site("clinica-mirante")}

saida = R / "video" / "anuncio-demos.mp4"
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(saida)]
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
