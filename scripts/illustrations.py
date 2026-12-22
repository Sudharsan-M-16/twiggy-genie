"""Draw original top-down menu illustrations using only vector primitives."""

from math import cos, sin, tau
from pathlib import Path
from random import Random

OUT = Path("frontend/public/plates")
OUT.mkdir(exist_ok=True)
CREAM = "#fff9df"
GOLD = "#ffbf35"
GREEN = "#318456"
RED = "#e7522e"


def disk(x, y, r, color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def tile(x, y, w, h, r, color, angle=0):
    return f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" rx="{r}" fill="{color}" transform="rotate({angle} {x} {y})"/>'


def scatter(rng, x, y, r, n, palette, w, h):
    out = ""
    for _ in range(n):
        a = rng.random() * tau
        d = r * rng.random() ** 0.5
        out += tile(
            round(x + d * cos(a)),
            round(y + d * sin(a)),
            w,
            h,
            h // 3,
            rng.choice(palette),
            rng.randrange(180),
        )
    return out


def bowl(x, y, r, color):
    return (
        disk(x + 2, y + 4, r, "#63371b44")
        + disk(x, y, r, "#fffef6")
        + disk(x, y, r - 4, color)
    )


def lime(x, y):
    return (
        disk(x, y, 15, "#789d2b")
        + disk(x, y, 13, CREAM)
        + disk(x, y, 11, "#dfe963")
        + "".join(tile(x, y, 24, 2, 1, CREAM, i) for i in range(0, 180, 45))
    )


def garnish(x, y):
    return "".join(
        tile(x + dx, y + dy, 20, 9, 5, c, a)
        for dx, dy, c, a in [
            (7, -6, GREEN, -40),
            (-6, -6, "#75ab3b", 45),
            (8, 4, "#4f972f", 28),
        ]
    )


def plate(kind):
    rng = Random(kind)
    s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><defs><radialGradient id="rim"><stop offset=".77" stop-color="#e3dbbf"/><stop offset=".92" stop-color="#fffffa"/><stop offset="1" stop-color="#f4edd8"/></radialGradient></defs>'
    s += (
        disk(164, 108, 91, "#5f372124")
        + disk(160, 100, 91, "url(#rim)")
        + disk(160, 100, 78, "#fbf4db")
    )
    if kind in ("idli", "vada", "dosa", "mysore"):
        for x, y, col in [
            (114, 68, "#e78a24"),
            (160, 48, "#faf1d4"),
            (204, 66, "#9ac65c"),
        ]:
            s += bowl(x, y, 23, col) + scatter(
                rng, x, y, 13, 6, [GREEN, "#743f23"], 5, 3
            )
        if kind in ("idli", "vada"):
            for x, y in [(126, 118), (191, 115), (161, 145)]:
                v = kind == "vada"
                s += (
                    disk(x, y + 3, 31, "#a7622c70")
                    + disk(x, y, 31, "#b85a17" if v else "#e3d5af")
                    + disk(x - 1, y - 3, 29, "#e6922c" if v else "#fffef2")
                )
                s += scatter(
                    rng,
                    x,
                    y,
                    25,
                    23,
                    ["#ab5216", GOLD, GREEN] if v else ["#eee5cb"],
                    4,
                    3,
                )
                if v:
                    s += disk(x, y, 10, "#884215") + disk(x, y + 1, 8, CREAM)
        else:
            s += '<g transform="rotate(-23 160 120)">'
            for y in (103, 141):
                s += tile(162, y + 4, 155, 37, 15, "#98441c") + tile(
                    160, y, 155, 36, 15, "#ce6217" if kind == "mysore" else "#eea12c"
                )
                s += (
                    tile(160, y - 9, 141, 7, 4, "#ffd174")
                    + tile(97, y, 18, 30, 10, "#903518")
                    + tile(99, y, 14, 21, 7, GOLD)
                )
                for x in range(115, 223, 10):
                    s += tile(x, y + 3, 3, 18, 2, "#9c461d66", 15)
            s += "</g>"
    elif kind == "thali":
        s += disk(160, 100, 78, "#447548")
        for i, c in enumerate([RED, GOLD, CREAM, "#97b047", "#ad4c22", "#ffa444"]):
            x, y = (
                round(160 + 57 * cos(i * tau / 6)),
                round(100 + 57 * sin(i * tau / 6)),
            )
            s += bowl(x, y, 23, c) + scatter(rng, x, y, 12, 7, [GREEN, "#7f421e"], 6, 3)
        s += disk(160, 100, 32, CREAM) + scatter(
            rng, 160, 100, 27, 42, ["#edcc90"], 7, 3
        )
    else:
        salad = kind in ("quinoa", "salad", "sprouts")
        base = dict(
            upma="#edce91",
            lemon="#ffc52e",
            millet="#ed9e28",
            quinoa="#dfbb83",
            salad="#76a634",
            sprouts="#a0b559",
        ).get(kind, "#f5a043")
        s += disk(160, 100, 75, base)
        s += scatter(
            rng,
            160,
            100,
            69,
            175,
            [CREAM, GOLD, "#d57521", CREAM]
            if not salad
            else [GREEN, "#bee882", "#ffac45", CREAM],
            13 if salad else 9,
            8 if salad else 4,
        )
        s += scatter(rng, 160, 100, 66, 42, [GREEN, RED, "#7d4620"], 7, 6)
        if kind in ("salad", "paneer"):
            for x, y in [(125, 69), (175, 68), (143, 123), (196, 115), (171, 149)]:
                s += (
                    tile(x, y, 27, 26, 4, "#a34318", 23)
                    + tile(x, y - 3, 24, 21, 3, "#ffe190", 23)
                    + tile(x, y - 1, 21, 5, 2, "#cb681e", 23)
                )
        elif kind in ("dum", "sprouts", "millet"):
            s += scatter(rng, 160, 100, 62, 17, [GREEN, "#e55b29", "#93b932"], 14, 11)
        elif kind == "egg":
            for x in (130, 190):
                s += disk(x, 100, 22, CREAM) + disk(x, 100, 13, GOLD)
        elif kind == "upma":
            for x, y in [(132, 70), (158, 133), (196, 96)]:
                s += f'<path d="M{x} {y}q-9 16 13 12" stroke="#fff1b1" stroke-width="8" stroke-linecap="round" fill="none"/>'
        if kind in ("lemon", "sprouts", "dum", "quinoa"):
            s += lime(112, 138)
    s += garnish(158, 98)
    return s + "</svg>\n"


if __name__ == "__main__":
    for name in "idli vada dosa mysore thali upma lemon millet quinoa salad sprouts paneer dum egg".split():
        (OUT / f"{name}.svg").write_text(plate(name))
