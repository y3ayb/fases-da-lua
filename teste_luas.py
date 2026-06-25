#!/usr/bin/env python3
"""
As fases da Lua — e de onde você as vê.   (app didático)

Orientação igual à do relógio: Áries no topo, signos em sentido horário.
O Sol fica na direção do signo do MÊS (aqui, Escorpião ~7h), então a luz
chega INCLINADA de lá — a Terra e a Lua a encaram.

Quatro variáveis DISCRETAS:
  - mês     : 12 signos — clique num signo move o Sol pra lá;
  - ângulo  : 28 dias (define a fase; dia 0 = Lua nova, junto do Sol);
  - distância: 6 níveis (significado em aberto);
  - latitude : 5 lugares — gira a fase aparente (polos "em pé",
               Equador "deitada", a lua-barco).

Na órbita, a Lua REAL (metade voltada pro Sol). No canto, a fase como
você a vê do lugar escolhido. Lá em cima é o mesmo; muda de onde se olha.

    python3 teste_luas.py
    python3 teste_luas.py --preview
"""

import math
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 940, 720
TCX, TCY = 380, 344
DAYS, DISTS = 28, 6
RMIN, RMAX = 72, 188
R_SIGNS = 234
R_SUN = 292
NAMES = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
ZODG = "♈♉♊♋♌♍♎♏♐♑♒♓"
ZODN = ["Áries", "Touro", "Gêmeos", "Câncer", "Leão", "Virgem",
        "Libra", "Escorpião", "Sagitário", "Capricórnio", "Aquário", "Peixes"]
MONTH = 7                      # mês = signo onde o Sol está (Escorpião)
SUN_ANG = MONTH * 30           # direção do Sol = posição do signo no relógio
LATS = [("Círculo Polar Ártico", 0), ("Trópico de Câncer", 45),
        ("Equador", 90), ("Trópico de Capricórnio", 135),
        ("Círculo Polar Antártico", 180)]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PANX, PANY, PANR = 802, 152, 54

SKY = (18, 20, 36)
LIT = (243, 239, 224)
DARK = (46, 64, 102)
EDGE = (86, 92, 130)
SUN = (245, 185, 66)
EARTH = (70, 130, 180)
EARTH_NIGHT = (22, 42, 70)
EARTH_EDGE = (150, 200, 230)
MARK = (60, 66, 100)
MARK_WK = (150, 160, 210)
TXT = (230, 232, 247)
TXT2 = (158, 164, 198)
BTN_BG = (30, 33, 54)
BTN_EDGE = (72, 78, 112)
SEL_BG = (66, 54, 28)


def fnt(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()


def text_center(d, x, y, t, f, fill):
    try:
        w, h = d.textsize(t, font=f)
    except Exception:
        w, h = (len(t) * 7, 12)
    d.text((x - w / 2.0, y - h / 2.0), t, font=f, fill=fill)


def pos(rad, ang):
    """0 = topo, sentido horário (igual ao relógio)."""
    a = math.radians(ang)
    return (TCX + rad * math.sin(a), TCY - rad * math.cos(a))


def phase_img(k, wax, r, rot):
    s = int(2 * r + 8)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2.0
    d.ellipse([c - r, c - r, c + r, c + r], fill=DARK, outline=EDGE)
    if k >= 1:
        d.ellipse([c - r, c - r, c + r, c + r], fill=LIT)
    elif k > 0:
        n = 48
        limbo, term = [], []
        for i in range(n + 1):
            yy = -r + 2.0 * r * i / n
            h = math.sqrt(max(0.0, 1.0 - (yy / r) ** 2))
            xl, xt = r * h, r * (1.0 - 2.0 * k) * h
            if wax:
                limbo.append((c + xl, c + yy)); term.append((c + xt, c + yy))
            else:
                limbo.append((c - xl, c + yy)); term.append((c - xt, c + yy))
        d.polygon(limbo + term[::-1], fill=LIT)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC)
    return im


def draw_lit(d, cx, cy, r, sun_pil, day_c, night_c, edge):
    """Corpo iluminado: metade voltada pro Sol (sun_pil, graus PIL) clara."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=night_c)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], sun_pil - 90, sun_pil + 90, fill=day_c)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=edge)


def glow(r, color, blur, alpha):
    pad = int(blur * 3) + 2
    size = int(2 * r + 2 * pad)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size / 2.0
    ImageDraw.Draw(im).ellipse([c - r, c - r, c + r, c + r], fill=color + (alpha,))
    return im.filter(ImageFilter.GaussianBlur(blur))


def paste(base, ov, x, y):
    base.paste(ov, (int(x - ov.width / 2), int(y - ov.height / 2)), ov)


def ang_lua(day, month):
    return (month * 30.0 + day * 360.0 / DAYS) % 360.0


def phase_k(day):
    return (1.0 - math.cos(2 * math.pi * day / DAYS)) / 2.0


def phase_name(di):
    return {0: "Lua nova", 7: "Quarto crescente", 14: "Lua cheia",
            21: "Quarto minguante"}.get(di, (
        "Crescente côncava" if di < 7 else "Crescente gibosa" if di < 14
        else "Minguante gibosa" if di < 21 else "Minguante côncava"))


def sign_angle(i):
    return (i * 30.0) % 360.0


def moon_sign(day, month):
    return ZODN[int(round(ang_lua(day, month) / 30.0)) % 12]


def dist_radius(lv):
    return RMIN + lv * (RMAX - RMIN) / (DISTS - 1)


def lat_box(i):
    y = 246 + i * 40
    return (PANX - 96, y, PANX + 96, y + 32)


def sun_pos(month):
    return pos(R_SUN, month * 30.0)


def sun_pil(month):
    sx, sy = sun_pos(month)
    return math.degrees(math.atan2(sy - TCY, sx - TCX))


BG_CACHE = {}


def get_bg(month):
    if month not in BG_CACHE:
        BG_CACHE[month] = render_bg(month)
    return BG_CACHE[month]


def render_bg(month):
    im = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(im)

    sx, sy = sun_pos(month)
    spil = sun_pil(month)
    for rr, al in [(150, 22), (112, 32), (80, 46), (54, 66)]:
        paste(im, glow(rr, SUN, rr * 0.5, al), sx, sy)
    ux, uy = TCX - sx, TCY - sy
    nrm = math.hypot(ux, uy)
    ux, uy = ux / nrm, uy / nrm
    perpx, perpy = -uy, ux
    for kk in range(-3, 4):
        ofx, ofy = perpx * kk * 28, perpy * kk * 28
        x1, y1 = sx + ux * 28 + ofx, sy + uy * 28 + ofy
        x2, y2 = sx + ux * 150 + ofx, sy + uy * 150 + ofy
        d.line([x1, y1, x2, y2], fill=(96, 76, 48), width=1)
    text_center(d, sx + ux * 8, sy + uy * 8 - 64, "Sol", fnt(13), TXT2)
    text_center(d, sx + ux * 8, sy + uy * 8 - 46, "(em %s)" % ZODN[month], fnt(10), TXT2)

    for lv in range(DISTS):
        rr = dist_radius(lv)
        d.ellipse([TCX - rr, TCY - rr, TCX + rr, TCY + rr], outline=MARK)
    for dd in range(DAYS):
        a = math.radians(ang_lua(dd, month))
        wk = dd % 7 == 0
        r1, r2 = RMAX + 5, RMAX + (16 if wk else 9)
        d.line([TCX + r1 * math.sin(a), TCY - r1 * math.cos(a),
                TCX + r2 * math.sin(a), TCY - r2 * math.cos(a)],
               fill=(MARK_WK if wk else MARK), width=(2 if wk else 1))

    for i in range(12):
        x, y = pos(R_SIGNS, sign_angle(i))
        on = i == month
        d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(20, 22, 40))
        if on:
            d.ellipse([x - 15, y - 15, x + 15, y + 15], outline=SUN)
        text_center(d, x, y, ZODG[i], fnt(20 if on else 16), SUN if on else (162, 168, 208))

    paste(im, glow(38, EARTH, 18, 70), TCX, TCY)
    draw_lit(d, TCX, TCY, 34, spil, EARTH, EARTH_NIGHT, EARTH_EDGE)
    text_center(d, TCX, TCY + 50, "Terra", fnt(13), TXT2)
    return im


def render_scene(day, dist, lat, month):
    im = get_bg(month).copy()
    d = ImageDraw.Draw(im)
    spil = sun_pil(month)

    text_center(d, W // 2, 26, "As fases da Lua — e de onde você as vê", fnt(17), TXT)
    text_center(d, W // 2, 50, "lá em cima o sistema é o mesmo; muda só a sua latitude",
                fnt(12), TXT2)

    mx, my = pos(dist_radius(dist), ang_lua(day, month))
    d.line([TCX, TCY, mx, my], fill=(120, 126, 170), width=1)
    draw_lit(d, mx, my, 13, spil, LIT, DARK, EDGE)

    di = day % DAYS
    k = phase_k(day)
    wax = di < DAYS / 2.0

    d.rectangle([PANX - 96, PANY - 92, PANX + 96, PANY + 92], outline=BTN_EDGE)
    text_center(d, PANX, PANY - 76, "como você vê daqui", fnt(12), TXT2)
    paste(im, phase_img(k, wax, PANR, LATS[lat][1]), PANX, PANY + 4)
    text_center(d, PANX, PANY + 116, phase_name(di), fnt(15), TXT)

    text_center(d, PANX, 228, "de onde você olha:", fnt(12), TXT2)
    for i, (nome, _) in enumerate(LATS):
        x0, y0, x1, y1 = lat_box(i)
        on = i == lat
        d.rectangle([x0, y0, x1, y1], fill=(SEL_BG if on else BTN_BG),
                    outline=(SUN if on else BTN_EDGE))
        text_center(d, PANX, (y0 + y1) // 2, nome, fnt(12), SUN if on else TXT2)

    text_center(d, TCX, H - 70, "Mês de %s · a Lua está em %s"
                % (ZODN[month], moon_sign(day, month)), fnt(15), TXT)
    text_center(d, TCX, H - 46, "Dia %d · %s · semana %d   ·   distância %d de %d"
                % (di, NAMES[di % 7], di // 7 + 1, dist + 1, DISTS), fnt(13), TXT2)
    text_center(d, TCX, H - 23,
                "arraste a Lua  ·  clique num signo para mover o Sol  ·  escolha a latitude →",
                fnt(11), (120, 126, 160))
    return im


def run_preview(out="/tmp/preview_luas.png"):
    render_scene(4, 3, 2, MONTH).save(out)
    print("preview salvo em", out)


def run_gui():
    import tkinter as tk
    from PIL import ImageTk

    root = tk.Tk()
    root.title("As fases da Lua")
    root.configure(bg="#0c0d16")
    canvas = tk.Canvas(root, width=W, height=H, bg="#0c0d16", highlightthickness=0)
    canvas.pack()

    st = {"day": 0, "dist": 3, "lat": 2, "month": MONTH, "img": None}
    item = canvas.create_image(0, 0, anchor="nw")

    def show():
        st["img"] = ImageTk.PhotoImage(
            render_scene(st["day"], st["dist"], st["lat"], st["month"]))
        canvas.itemconfig(item, image=st["img"])

    def on_press(e):
        for i in range(len(LATS)):                      # latitude
            x0, y0, x1, y1 = lat_box(i)
            if x0 <= e.x <= x1 and y0 <= e.y <= y1:
                st["lat"] = i
                show()
                return
        dx, dy = e.x - TCX, e.y - TCY
        if abs(math.hypot(dx, dy) - R_SIGNS) < 26:      # clique num signo -> move o Sol (mês)
            ang = math.degrees(math.atan2(dx, -dy)) % 360.0
            st["month"] = int(round(ang / 30.0)) % 12
            show()
            return
        on_drag(e)

    def on_drag(e):
        dx, dy = e.x - TCX, e.y - TCY
        r = math.hypot(dx, dy)
        if r < 8 or r > RMAX + 22:                      # fora da órbita da Lua -> ignora
            return
        ang = math.degrees(math.atan2(dx, -dy)) % 360.0
        st["day"] = int(round((ang - st["month"] * 30.0) / (360.0 / DAYS))) % DAYS
        st["dist"] = max(0, min(DISTS - 1,
                                int(round((r - RMIN) / (RMAX - RMIN) * (DISTS - 1)))))
        show()

    canvas.bind("<Button-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    show()
    if __import__("os").environ.get("RELOGIO_SELFTEST"):
        root.after(800, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    if "--preview" in sys.argv:
        run_preview()
    else:
        run_gui()
