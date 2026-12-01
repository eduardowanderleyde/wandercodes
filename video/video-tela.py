# Anúncio estilo "filmado": notebook num quarto escuro com luz azul, site rolando na tela,
# etiquetas brancas de Stories por cima. Sem endereço na tela.
# Uso: python3 -I video/video-tela.py   (a partir de ~/Sites/wandercodes)
import math, pathlib, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageEnhance

W, H, FPS = 1080, 1920, 30
GRAV = pathlib.Path.home() / "Sites/demos/_gravacoes"
OUT = pathlib.Path(__file__).resolve().parent / "anuncio-tela.mp4"
SITES = [("forja-pc", 7.5), ("grao-aurora-pc", 7.5), ("mare-alta-pc", 7.5)]
TOTAL = sum(d for _, d in SITES)
NQ = 675  # quadros de cada gravação

AV = "/System/Library/Fonts/Avenir Next.ttc"
F_ETQ = ImageFont.truetype(AV, 58, index=9)      # Heavy Italic
F_ETQ2 = ImageFont.truetype(AV, 46, index=1)     # Bold Italic
EMOJI = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)

# ── geometria (cena "parada"; a câmera mexe depois) ─────────────────────────
TELA = [(95, 600), (1035, 572), (1080, 1215), (25, 1242)]       # TL TR BR BL
MOLDURA = [(70, 572), (1062, 542), (1110, 1250), (-6, 1280)]
BASE = [(-6, 1280), (1110, 1250), (1700, 2350), (-640, 2420)]      # dobradiça → frente

def coefs(dst, src):
    """coeficientes de Image.PERSPECTIVE que levam dst(saída) → src(entrada)"""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()

def homog(src, dst):
    """função que leva pontos do plano src(quadrado unitário) para dst"""
    c = coefs(src, dst)
    def f(u, v):
        d = c[6] * u + c[7] * v + 1
        return ((c[0] * u + c[1] * v + c[2]) / d, (c[3] * u + c[4] * v + c[5]) / d)
    return f

# ── fundo: quarto escuro, luz azul de LED ──────────────────────────────────
def fundo():
    g = np.zeros((H, W, 3), float)
    yy, xx = np.mgrid[0:H, 0:W]
    g += np.array([6, 7, 22])
    for cx, cy, r, cor, k in [(900, 250, 900, (40, 40, 190), .9), (150, 420, 700, (25, 30, 140), .7),
                              (540, 900, 1100, (18, 22, 90), .6), (1000, 1700, 800, (30, 20, 120), .5)]:
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        g += np.clip(1 - d, 0, 1)[..., None] ** 2 * np.array(cor) * k
    im = Image.fromarray(np.clip(g, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    # parede/cortina ao fundo: faixas suaves
    for x in range(0, W, 140):
        d.line([(x + 40, 0), (x + 10, 560)], fill=(20, 24, 70), width=30)
    im = im.filter(ImageFilter.GaussianBlur(40))
    # base do notebook com teclas
    d = ImageDraw.Draw(im)
    d.polygon(BASE, fill=(16, 17, 30))
    hb = homog([(0, 0), (1, 0), (1, 1), (0, 1)], BASE)
    linhas, colunas = 6, 14
    for i in range(linhas):
        for j in range(colunas):
            u0, u1 = 0.08 + j * 0.84 / colunas + 0.004, 0.08 + (j + 1) * 0.84 / colunas - 0.004
            v0, v1 = 0.06 + i * 0.36 / linhas + 0.006, 0.06 + (i + 1) * 0.36 / linhas - 0.006
            if i == 5 and 4 <= j <= 9:
                if j != 4: continue
                u1 = 0.08 + 10 * 0.84 / colunas - 0.004
            pts = [hb(u0, v0), hb(u1, v0), hb(u1, v1), hb(u0, v1)]
            luz = max(0, 1 - i / 7)
            d.polygon(pts, fill=(int(18 + 9 * luz), int(19 + 10 * luz), int(32 + 26 * luz)))
    # touchpad
    d.polygon([hb(.36, .5), hb(.64, .5), hb(.64, .78), hb(.36, .78)], fill=(20, 22, 40))
    im = im.filter(ImageFilter.GaussianBlur(3.2))
    d = ImageDraw.Draw(im)
    d.polygon(MOLDURA, fill=(4, 4, 8))
    return im

FUNDO = fundo()
MASK_TELA = Image.new("L", (W, H), 0); ImageDraw.Draw(MASK_TELA).polygon(TELA, fill=255)
MASK_TELA = MASK_TELA.filter(ImageFilter.GaussianBlur(1.2))
# brilho da tela caindo sobre a base (fica mais forte perto da dobradiça)
QUEDA = Image.new("L", (W, H), 0)
dq = ImageDraw.Draw(QUEDA)
for k in range(40):
    y = 1250 + k * 18
    dq.rectangle([0, y, W, y + 18], fill=int(150 * (1 - k / 40) ** 2))
QUEDA = QUEDA.filter(ImageFilter.GaussianBlur(30))

def tela(img):
    g = img.convert("RGB")
    g = ImageEnhance.Color(g).enhance(0.9)
    g = g.filter(ImageFilter.GaussianBlur(0.7))           # foco de celular
    # leve tom azulado + realce de luz, como câmera de celular filmando monitor
    g = Image.blend(g, Image.new("RGB", g.size, (40, 60, 160)), 0.10)
    g = ImageEnhance.Brightness(g).enhance(1.08)
    c = coefs(TELA, [(0, 0), (g.width, 0), (g.width, g.height), (0, g.height)])
    return g.transform((W, H), Image.PERSPECTIVE, c, Image.BICUBIC)

# ── etiquetas de Stories ───────────────────────────────────────────────────
def raio_png(px):
    e = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(e).text((10, 10), "⚡", font=EMOJI, embedded_color=True)
    e = e.crop(e.getbbox())
    return e.resize((int(e.width * px / e.height), px), Image.LANCZOS)

def etiqueta(linhas, fonte, raio=False, pad=(22, 10), r=16):
    """cada linha num retângulo branco arredondado, centralizado, texto preto"""
    alts = [fonte.getbbox(l) for l in linhas]
    lh = fonte.size + 14
    largs = [b[2] - b[0] + (fonte.size + 8 if raio and i == 0 else 0) for i, b in enumerate(alts)]
    LW = max(largs) + 2 * pad[0] + 20
    im = Image.new("RGBA", (LW, len(linhas) * (lh + 2) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (l, lw) in enumerate(zip(linhas, largs)):
        x0 = (LW - lw) // 2 - pad[0]; y0 = i * (lh + 2)
        d.rounded_rectangle([x0, y0, x0 + lw + 2 * pad[0], y0 + lh + pad[1]], r, fill=(255, 255, 255))
        x = x0 + pad[0]
        if raio and i == 0:
            rp = raio_png(fonte.size); im.alpha_composite(rp, (x - 4, y0 + 10)); x += rp.width + 4
        d.text((x, y0 + 4 + pad[1] // 2), l, font=fonte, fill=(0, 0, 0))
    return im

ETQ_TOPO = etiqueta(["Olha esse site", "que eu fiz!"], F_ETQ, raio=True)
ETQ_BAIXO = etiqueta(["Quer um site assim pro", "seu negócio em Recife?", "Chama no WhatsApp"], F_ETQ2)

# ── ruído de câmera ────────────────────────────────────────────────────────
random.seed(3)
RUIDOS = [Image.effect_noise((W // 2, H // 2), 18).resize((W, H)).convert("RGB") for _ in range(6)]

def camera(t):
    dx = 9 * math.sin(t * 1.1) + 5 * math.sin(t * 2.7 + 1) + 2 * math.sin(t * 6.1)
    dy = 7 * math.sin(t * 0.9 + 2) + 4 * math.sin(t * 2.3) + 2 * math.sin(t * 5.3 + 1)
    ang = 0.45 * math.sin(t * 0.7) + 0.2 * math.sin(t * 1.9 + 1)
    zoom = 1.06 + 0.015 * math.sin(t * 0.5)
    return dx, dy, ang, zoom

def quadro(t):
    # qual site e qual quadro da gravação
    acc = 0
    for slug, dur in SITES:
        if t < acc + dur or slug == SITES[-1][0]:
            p = min(1, max(0, (t - acc) / dur))
            break
        acc += dur
    p = 0.5 - 0.5 * math.cos(math.pi * p) if False else p
    k = 1 + int(p * (NQ - 1))
    img = Image.open(GRAV / slug / f"q_{k:04d}.jpg")
    cena = FUNDO.copy()
    tl = tela(img)
    # brilho da tela no ambiente (glow) e na base
    pequeno = tl.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(10)).resize((W, H))
    cena = ImageChops.add(cena, ImageEnhance.Brightness(pequeno).enhance(0.55))
    cor_media = img.resize((1, 1)).getpixel((0, 0))
    luz = Image.new("RGB", (W, H), tuple(int(c * 0.5 + 20) for c in cor_media))
    cena = Image.composite(ImageChops.screen(cena, luz), cena, QUEDA)
    cena.paste(tl, (0, 0), MASK_TELA)
    # corte entre sites: "whip" rápido
    corte = 0
    for _, dur in SITES[:-1]:
        corte += dur
        if abs(t - corte) < 0.18:
            a = 1 - abs(t - corte) / 0.18
            cena = cena.filter(ImageFilter.BoxBlur(int(2 + 26 * a)))
    # câmera na mão
    dx, dy, ang, z = camera(t)
    cena = cena.rotate(ang, Image.BICUBIC, center=(W / 2, H / 2), translate=(dx, dy))
    cw, ch = int(W / z), int(H / z)
    cena = cena.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    # vinheta + grão
    cena = Image.blend(cena, ImageChops.multiply(cena, VINHETA), 0.8)
    cena = Image.blend(cena, ImageChops.overlay(cena, RUIDOS[int(t * FPS) % 6]), 0.25)
    # etiquetas (paradas, como no Stories)
    cena = cena.convert("RGBA")
    cena.alpha_composite(ETQ_TOPO, ((W - ETQ_TOPO.width) // 2, 250))
    if t > 1.2:
        a = min(1, (t - 1.2) / 0.25)
        e = ETQ_BAIXO if a >= 1 else Image.blend(Image.new("RGBA", ETQ_BAIXO.size, (0, 0, 0, 0)), ETQ_BAIXO, a)
        cena.alpha_composite(e, ((W - ETQ_BAIXO.width) // 2, 1420))
    rgb = cena.convert("RGB")
    if t > TOTAL - 0.4:
        rgb = Image.blend(rgb, Image.new("RGB", (W, H)), (t - (TOTAL - 0.4)) / 0.4)
    return rgb

yy, xx = np.mgrid[0:H, 0:W]
dv = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .45) / (H * .7)) ** 2)
VINHETA = Image.fromarray((np.clip(1.15 - dv * .75, 0.25, 1) * 255).astype("uint8")).convert("RGB")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "teste":
        for t in [0.5, 3, 7, 10.5, 14, 19]:
            quadro(t).save(f"/private/tmp/claude-501/-Users-Wander/cbef3266-5c91-443d-a1b9-88ab47890bee/scratchpad/ref/t{t}.jpg", quality=85)
        sys.exit()
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for i in range(n):
        pr.stdin.write(quadro(i / FPS).tobytes())
        if i % 60 == 0: print(f"{i}/{n}", flush=True)
    pr.stdin.close(); pr.wait()
    print(OUT, f"{TOTAL}s")
