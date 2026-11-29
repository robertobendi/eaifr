"""Rebuild the homepage network maps in uploads/svg/.

  world-network.svg      research collaborations worldwide
  network-ictp.svg       ICTP partner institutes (Trieste and Kigali in gold)
  network-africa.svg     collaborations on the African continent (zoomed)
  network-lecturers.svg  visiting lecturers' home institutions
  network-rwanda.svg     collaborations within Rwanda (zoomed, needs shapely)

World maps reuse the land dots of uploads/svg/world-dots-teal.svg and place
markers with that map's own projection. Pale single-colour land, dark-green
dots, gold Kigali with its name, no arrows.

Edit the lists below and rerun: python assets-source/build_network_map.py
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "uploads/svg/world-dots-teal.svg"
SVG_DIR = ROOT / "uploads/svg"

LAND, LAND_OPACITY = "#0d8080", "0.26"
PARTNER, GOLD, INK, HALO = "#143d28", "#d4a843", "#1b2838", "#f7f6f2"

KIGALI = (30.06, -1.94)
TRIESTE = (13.77, 45.65)

# (longitude, latitude, institution). Catherine's research collaborations list,
# November 2026; keep in sync with the research_collaborations seed entries.
PARTNERS = [
    (5.37, 43.30, "IRD, Marseille"),
    (36.82, -1.29, "IRD, Nairobi"),
    (11.34, 44.49, "INGV, Bologna"),
    (13.77, 45.65, "INGV, Trieste"),
    (12.51, 41.90, "CNR, Rome"),
    (6.57, 46.52, "CECAM, Lausanne"),
    (-1.26, 51.75, "Earth Sciences, University of Oxford"),
    (4.38, 50.81, "Universite Libre de Bruxelles"),
    (-0.58, 44.84, "INSERM and LOMA, Bordeaux"),
    (2.21, 48.71, "Ecole Polytechnique, Palaiseau"),
    (2.36, 48.85, "Sorbonne University, Paris"),
    (5.87, 45.64, "ISTerre, Chambery"),
    (0.12, 52.20, "University of Cambridge"),
    (-2.60, 51.46, "University of Bristol"),
    (14.51, 46.05, "Slovenian Environment Agency, Ljubljana"),
    (-78.90, 35.97, "North Carolina Central University, Durham"),
    (-105.22, 39.75, "Colorado School of Mines, Golden"),
    (-117.25, 32.87, "Scripps Institution of Oceanography, San Diego"),
    (-119.85, 34.41, "University of California, Santa Barbara"),
    (73.05, 33.68, "Centre for Earthquake Studies, NCP, Islamabad"),
    (38.76, 9.03, "Addis Ababa University"),
    (27.13, -22.55, "BIUST, Palapye"),
    (-1.57, 6.67, "KNUST, Kumasi"),
    (-0.19, 5.65, "University of Ghana, Accra"),
    (32.57, 0.33, "Makerere University, Kampala"),
    (35.74, -6.17, "University of Dodoma"),
]

AFRICA = [p for p in PARTNERS if p[2] in {
    "IRD, Nairobi", "Addis Ababa University", "BIUST, Palapye", "KNUST, Kumasi",
    "University of Ghana, Accra", "Makerere University, Kampala", "University of Dodoma",
}]

# ICTP partner institutes as listed on ictp.it/home/partner-institutes.
ICTP_INSTITUTES = [
    (-46.66, -23.53, "ICTP-SAIFR, Sao Paulo"),
    (116.68, 40.41, "ICTP-AP, Beijing"),
    (-93.12, 16.75, "Meso-American Institute for Sciences, Tuxtla Gutierrez"),
]

# Home institutions of the visiting lecturers in seed-eaifr.php.
LECTURERS = [
    (13.72, 45.70, "ICTP, Trieste"),
    (13.79, 45.66, "University of Trieste"),
    (2.15, 48.71, "CEA List and Universite Paris-Saclay"),
    (6.05, 46.23, "CERN, Geneva"),
    (-0.59, 44.81, "CNRS, University of Bordeaux"),
    (12.63, 42.10, "ISM-CNR, Rome"),
    (54.43, 24.52, "New York University Abu Dhabi"),
    (-117.25, 32.87, "Scripps Institution of Oceanography, San Diego"),
    (2.36, 48.85, "Sorbonne University, Paris"),
    (-5.67, 40.96, "Universidad de Salamanca"),
    (11.35, 44.50, "University of Bologna"),
    (-3.53, 50.74, "University of Exeter"),
    (-1.55, 53.81, "University of Leeds"),
    (10.93, 44.63, "Universita di Modena e Reggio Emilia"),
    (11.88, 45.41, "Universita di Padova"),
    (6.57, 46.52, "EPFL, Lausanne"),
]

# Catherine's Rwanda list (28 Nov 2026). Everything not listed here is in Kigali.
RWANDA_OUTSIDE_KIGALI = [
    (29.63, -1.50, "INES Ruhengeri, Musanze"),
    (29.35, -2.06, "KivuWatt, Karongi"),
    (29.27, -1.72, "Shema Power Lake Kivu, Rubavu"),
]


def xy(lon, lat):
    """Mercator fitted to the land dots against Natural Earth coastlines."""
    merc = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return 2292 + 13.1 * lon, 1879 - 770 * merc


def pts(rows):
    return [xy(lon, lat) for lon, lat, _ in rows]


src = SRC.read_text(encoding="utf-8")
land_d = re.search(r'<path fill="#0d8080" d="([^"]+)"', src).group(1)

# Land bounds: every dot is "m dx dy" followed by two arcs that return to the start point.
x = y = 0.0
xs, ys = [], []
for cmd, a, b in re.findall(r"([Mm])\s*(-?\d*\.?\d+)[ ,]?(-?\d*\.?\d+)", land_d):
    a, b = float(a), float(b)
    x, y = (a, b) if cmd == "M" else (x + a, y + b)
    xs.append(x - 15.2)
    ys.append(y)
pad = 60
vx, vy = min(xs) - 15.2 - pad, min(ys) - 15.2 - pad
WORLD = (vx, vy, max(xs) + 15.2 + pad - vx, max(ys) + 15.2 + pad - vy)
W, H = WORLD[2], WORLD[3]
LAND_MARKUP = f'<path fill="{LAND}" opacity="{LAND_OPACITY}" d="{land_d}"/>'


def render(name, title, desc, view, land, green, gold, marker=1.0):
    """green: [(x, y)]; gold: [(x, y, label, anchor)], all in SVG units."""
    x0, y0, w, h = view
    k = marker * w / W
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}" '
        f'width="{W:.0f}" height="{H:.0f}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title>',
        f'<desc id="desc">{desc}</desc>',
        land,
        f'<g fill="{PARTNER}" stroke="#fff" stroke-width="{7 * k:.1f}">',
        *[f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{26 * k:.1f}"/>' for px, py in green],
        "</g>",
    ]
    for gx, gy, label, anchor in gold:
        dx = (62 if anchor == "start" else -62) * k
        out.append(
            f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{36 * k:.1f}" fill="{GOLD}" stroke="#fff" stroke-width="{8 * k:.1f}"/>'
        )
        out.append(
            f'<text x="{gx + dx:.1f}" y="{gy + 36 * k:.1f}" text-anchor="{anchor}" font-family="Arial,sans-serif" '
            f'font-size="{104 * k:.1f}" font-weight="700" fill="{INK}" stroke="{HALO}" stroke-width="{18 * k:.1f}" '
            f'paint-order="stroke fill" stroke-linejoin="round">{label}</text>'
        )
    out.append("</svg>")
    (SVG_DIR / name).write_text("\n".join(out), encoding="utf-8")
    print(f"{name}: {len(green)} dots")


kigali = (*xy(*KIGALI), "Kigali", "end")

render("world-network.svg", "EAIFR research collaborations worldwide",
       "Dotted world map. Dark green dots mark research collaborations; a gold dot marks EAIFR in Kigali.",
       WORLD, LAND_MARKUP, pts(PARTNERS), [kigali])

render("network-ictp.svg", "ICTP partnership of institutes",
       "Dotted world map. Gold dots mark ICTP in Trieste and EAIFR in Kigali; dark green dots mark the other ICTP partner institutes.",
       WORLD, LAND_MARKUP, pts(ICTP_INSTITUTES), [(*xy(*TRIESTE), "Trieste", "start"), kigali])

render("network-lecturers.svg", "Visiting lecturers at EAIFR",
       "Dotted world map. Dark green dots mark the home institutions of visiting lecturers; a gold dot marks EAIFR in Kigali.",
       WORLD, LAND_MARKUP, pts(LECTURERS), [kigali])

# Africa: crop of the world map with the same aspect ratio as the full view.
a_mid, _ = xy(17, 0)
_, a_top = xy(0, 40)
_, a_bot = xy(0, -38)
a_h = a_bot - a_top
a_w = a_h * W / H
render("network-africa.svg", "EAIFR collaborations in Africa",
       "Dotted map of Africa. Dark green dots mark collaborating institutions; a gold dot marks EAIFR in Kigali.",
       (a_mid - a_w / 2, a_top, a_w, a_h), LAND_MARKUP, pts(AFRICA), [kigali], marker=1.5)

# Rwanda: its own dotted map from Natural Earth polygons (plain lon/lat at this scale).
from shapely.geometry import Point, shape  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

features = json.loads((ROOT / "assets-source/network-world.geojson").read_text(encoding="utf-8"))["features"]
rwanda = next(shape(f["geometry"]) for f in features if f["properties"]["ADMIN"] == "Rwanda")
all_land = unary_union([shape(f["geometry"]).buffer(0) for f in features if f["properties"]["ADMIN"] != "Antarctica"])
LAT_TOP, LAT_BOT, LON_MID = -0.85, -3.20, 29.92
DEG = H / (LAT_TOP - LAT_BOT)  # SVG units per degree


def rw(lon, lat):
    return W / 2 + (lon - LON_MID) * DEG, (LAT_TOP - lat) * DEG


inside, outside = [], []
STEP, R = 84.0, 34.0
gy = STEP / 2
while gy < H:
    gx = STEP / 2
    while gx < W:
        p = Point(LON_MID + (gx - W / 2) / DEG, LAT_TOP - gy / DEG)
        if rwanda.contains(p):
            inside.append((gx, gy))
        elif all_land.contains(p):
            outside.append((gx, gy))
        gx += STEP
    gy += STEP


def dots(points, opacity):
    return f'<g fill="{LAND}" opacity="{opacity}">' + "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{R}"/>' for px, py in points) + "</g>"


render("network-rwanda.svg", "EAIFR collaborations within Rwanda",
       "Dotted map of Rwanda. A gold dot marks EAIFR in Kigali, where most partner institutions are based; dark green dots mark partners elsewhere in the country.",
       (0, 0, W, H), dots(outside, "0.10") + dots(inside, "0.34"),
       [rw(lon, lat) for lon, lat, _ in RWANDA_OUTSIDE_KIGALI], [(*rw(*KIGALI), "Kigali", "start")], marker=1.5)
