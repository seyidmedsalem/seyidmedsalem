"""Génère les images animées du profil (aucune dépendance externe).

Usage : GITHUB_TOKEN=... python3 scripts/generate.py
"""
import json, math, os, random, urllib.request
from html import escape
from pathlib import Path

LOGIN = "seyidmedsalem"
# Le portfolio et ce dépôt de profil ne sont pas comptés comme des projets.
IGNORED_REPOS = {"seyidmedsalem.github.io", LOGIN}
OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
CYAN, CORAL, GREEN, VIOLET, TEXT, MUTED = "#67E8F9", "#FF6F61", "#8FE3B0", "#A5B4FC", "#FFFFFF", "#B9C0E0"


def text(x, y, s, size, fill=TEXT, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def stars(w, h, n, seed):
    r = random.Random(seed)
    out = []
    for i in range(n):
        twinkle = f' class="tw" style="animation-delay:-{r.uniform(0, 5):.1f}s"' if i % 4 == 0 else ""
        out.append(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.choice([.6, .8, 1, 1.5])}" '
                   f'fill="#fff" opacity="{r.uniform(.25, .8):.2f}"{twinkle}/>')
    return "".join(out)


def svg(name, w, h, title, body, css="", defs="", seed=1, n=90):
    (OUT / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" font-family="{FONT}">
<title>{escape(title)}</title>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#080B12"/><stop offset=".6" stop-color="#0E1430"/><stop offset="1" stop-color="#1B2458"/></linearGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="16"/></clipPath>
{defs}</defs>
<style>
@keyframes tw{{50%{{opacity:.1}}}} .tw{{animation:tw 5s ease-in-out infinite}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#sky)"/>
{stars(w, h, n, seed)}
{body}</g>
</svg>
''', encoding="utf-8")


def header():
    roles = ["Développeur Full-Stack", "Architectures microservices", "Objets connectés & iOS"]
    css = ('@keyframes role{0%{opacity:0}4%,30%{opacity:1}34%,100%{opacity:0}} .role{opacity:0;animation:role 12s infinite}'
           '@keyframes shoot{0%{transform:translate(0,0);opacity:0}2%{opacity:1}9%,100%{transform:translate(-420px,190px);opacity:0}}'
           '.shoot{opacity:0;animation:shoot 9s linear infinite}'
           '@keyframes float{50%{transform:translateY(-8px)}} .float{animation:float 8s ease-in-out infinite}'
           '@keyframes pulse{50%{opacity:.25}} .pulse{animation:pulse 2s ease-in-out infinite}'
           '@media (prefers-reduced-motion:reduce){.r0{opacity:1}}')
    defs = ('<radialGradient id="planet" cx=".32" cy=".28" r=".85"><stop offset="0" stop-color="#C7F6FF"/><stop offset=".35" stop-color="#4F8FE8"/><stop offset="1" stop-color="#141B4A"/></radialGradient>'
            '<radialGradient id="halo"><stop offset=".55" stop-color="#67E8F9" stop-opacity=".28"/><stop offset="1" stop-color="#67E8F9" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="tail"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<clipPath id="front"><rect x="-150" y="0" width="300" height="90"/></clipPath>'
            '<clipPath id="disc"><circle r="70"/></clipPath>')
    ring = '<ellipse rx="122" ry="27" fill="none" stroke="#FF6F61" stroke-width="7" opacity=".9"/><ellipse rx="106" ry="21" fill="none" stroke="#FFD0CA" stroke-width="2" opacity=".6"/>'
    planet = ('<g transform="translate(668 140)"><g class="float"><circle r="125" fill="url(#halo)"/><g transform="rotate(-18)">'
              f'{ring}<circle r="70" fill="url(#planet)"/>'
              '<g clip-path="url(#disc)" fill="none" stroke="#fff" opacity=".16"><path d="M-80-26Q0-8 80-26" stroke-width="9"/><path d="M-80 8Q0 28 80 8" stroke-width="5"/><path d="M-80 36Q0 54 80 36" stroke-width="11"/></g>'
              f'<g clip-path="url(#front)">{ring}</g></g></g></g>')
    body = ('<g class="shoot"><rect x="620" y="20" width="90" height="2" rx="1" fill="url(#tail)" transform="rotate(-24 620 20)"/></g>' + planet
            + text(44, 82, "Bienvenue dans ma galaxie", 18, CYAN, 500)
            + text(42, 138, "Seyid Cheikh", 54, TEXT, 800)
            + "".join(text(44, 180, r, 25, MUTED, 500, extra=f'class="role r{i}" style="animation-delay:{i * 4 - .5}s"') for i, r in enumerate(roles))
            + f'<rect x="44" y="212" width="326" height="38" rx="19" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".6"/>'
            + f'<circle cx="65" cy="231" r="5" fill="{GREEN}" class="pulse"/>'
            + text(80, 237, "Disponible pour un stage PFE en 2027", 14.5, GREEN, 600))
    svg("header.svg", 840, 290, "Seyid Cheikh, développeur Full-Stack, disponible pour un stage PFE en 2027", body, css, defs, 7, 130)


def stack():
    orbits = [("Back-end", CORAL, 165, 58, 48, ["Java", "Spring Boot", "Python", "Node.js", "Laravel"]),
              ("Web & mobile", CYAN, 275, 112, 70, ["React", "JavaScript", "HTML / CSS", "Swift · iOS"]),
              ("IoT, données & DevOps", GREEN, 368, 164, 95, ["ESP32", "MQTT", "Docker", "SQL", "Git"])]
    cx, cy = 420, 218
    body = ""
    for _, color, rx, ry, _, _ in orbits:
        body += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{color}" stroke-opacity=".28" stroke-width="1.2" stroke-dasharray="3 6"/>'
    body += (f'<circle cx="{cx}" cy="{cy}" r="78" fill="url(#glow)" class="sun"/><circle cx="{cx}" cy="{cy}" r="32" fill="url(#sun)"/>'
             + text(cx, cy + 7, "</>", 20, "#5A1D00", 800, "middle"))
    for _, color, rx, ry, period, items in orbits:
        path = f"M{cx + rx} {cy}A{rx} {ry} 0 1 1 {cx - rx} {cy}A{rx} {ry} 0 1 1 {cx + rx} {cy}Z"
        for i, item in enumerate(items):
            w = len(item) * 8.4 + 36
            body += (f'<g><rect x="{-w / 2:.0f}" y="-15" width="{w:.0f}" height="30" rx="15" fill="#0B1024" stroke="{color}" stroke-width="1.4"/>'
                     f'<circle cx="{-w / 2 + 14:.0f}" r="4" fill="{color}"/>' + text(7, 5, item, 14.5, TEXT, 600, "middle")
                     + f'<animateMotion dur="{period}s" begin="-{period * (i + .4) / len(items):.1f}s" repeatCount="indefinite" path="{path}"/></g>')
    x = 150
    for name, color, *_ in orbits:
        body += f'<circle cx="{x}" cy="428" r="5" fill="{color}"/>' + text(x + 14, 433, name, 15, MUTED, 500)
        x += len(name) * 8.5 + 62
    defs = ('<radialGradient id="sun"><stop offset="0" stop-color="#FFF4C2"/><stop offset=".6" stop-color="#FFC15E"/><stop offset="1" stop-color="#FF8A4C"/></radialGradient>'
            '<radialGradient id="glow"><stop offset=".3" stop-color="#FFB25E" stop-opacity=".5"/><stop offset="1" stop-color="#FFB25E" stop-opacity="0"/></radialGradient>')
    svg("stack.svg", 840, 456, "Ma stack en système solaire", body,
        f'@keyframes sun{{50%{{opacity:.55}}}} .sun{{animation:sun 6s ease-in-out infinite}}', defs, 21, 120)


def projects():
    cards = [("odeurs", "Bibliothèque des odeurs", ["Un nez électronique qui reconnaît,", "date et cartographie les odeurs."], "ESP32 · MQTT · Python · Swift", CORAL),
             ("irrigation", "Arrosage intelligent", ["Surveille l'humidité du sol et", "automatise l'arrosage en direct."], "ESP32 · Node.js · React", GREEN),
             ("tournois", "Tournois sportifs", ["Calendrier, scores et classement", "en microservices."], "Spring Boot · Eureka · Docker", CYAN),
             ("ecommerce", "Boutique e-commerce", ["Stock sans survente, commandes", "et suivi, en microservices."], "Spring Boot · OpenFeign · Docker", VIOLET),
             ("ascenseur", "Ascenseur intelligent", ["Un algorithme prédictif choisit la", "cabine et réduit l'attente."], "Java · Threads · Swing", "#FFC15E")]
    for i, (key, title, desc, tech, color) in enumerate(cards):
        defs = f'<radialGradient id="p" cx=".3" cy=".28" r=".9"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="{color}"/><stop offset="1" stop-color="#10163A"/></radialGradient>'
        ring = f'<ellipse rx="58" ry="12" fill="none" stroke="{color}" stroke-width="3" opacity=".7" transform="rotate(-20)"/>' if i % 2 == 0 else '<circle r="4" fill="#fff"><animateMotion dur="14s" repeatCount="indefinite" path="M50 0A50 20 0 1 1 -50 0A50 20 0 1 1 50 0Z"/></circle>'
        body = (f'<g transform="translate(338 50)"><circle r="32" fill="url(#p)"/>{ring}</g>'
                + text(24, 46, title, 21, TEXT, 700)
                + "".join(text(24, 84 + 23 * j, d, 16, MUTED) for j, d in enumerate(desc))
                + text(24, 146, tech, 14.5, color, 600)
                + f'<rect x=".75" y=".75" width="408.5" height="168.5" rx="15.5" fill="none" stroke="{color}" stroke-opacity=".4" stroke-width="1.5"/>')
        svg(f"projet-{key}.svg", 410, 170, title, body, "", defs, 40 + i, 35)


def fetch():
    query = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name primaryLanguage{name color} languages(first:10){edges{size node{name color}}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def galaxy(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    counts = [c for _, c in days]
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    peak = max(counts) or 1

    # Une étoile par jour, du centre (il y a un an) vers le bord (aujourd'hui), sur trois bras
    dots = ""
    rnd = random.Random(5)
    for i, (day, c) in enumerate(days):
        t = i / max(1, len(days) - 1)
        angle = (i % 3) * 2 * math.pi / 3 + t * 2.3 * math.pi + rnd.gauss(0, .13)
        radius = 24 + 172 * t + rnd.gauss(0, 5)
        x, y = radius * math.cos(angle), radius * math.sin(angle)
        if c:
            level = math.sqrt(c / peak)
            color = CYAN if level < .4 else "#FFFFFF" if level < .7 else "#FFC15E"
            r = 2.6 + 5 * level
            dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 2.3:.1f}" fill="{color}" opacity=".16"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}"/>'
        else:
            dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="#8C94BD" opacity=".6"/>'
    body = f'<g transform="translate(222 178) rotate(-14) scale(1 .66)"><circle r="75" fill="url(#core)"/><g class="spin">{dots}</g></g>'

    x0 = 474
    body += text(x0, 52, "Mon année sur GitHub", 21, TEXT, 700)
    for i, (value, label) in enumerate([(cal["totalContributions"], "contributions"), (sum(1 for c in counts if c), "jours actifs"), (best, "jours d'affilée")]):
        body += text(x0 + i * 118, 108, value, 34, [CYAN, GREEN, "#FFC15E"][i], 800) + text(x0 + i * 118, 131, label, 14, MUTED)

    # Langage principal de chaque projet, puis les autres langages de code par volume
    projects_by_lang, colors, sizes = {}, {}, {}
    for repo in user["repositories"]["nodes"]:
        main = repo["primaryLanguage"]
        if repo["name"] in IGNORED_REPOS or not main:
            continue
        projects_by_lang[main["name"]] = projects_by_lang.get(main["name"], 0) + 1
        colors[main["name"]] = main["color"] or MUTED
        for e in repo["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(projects_by_lang.values()) or 1
    top = sorted(projects_by_lang.items(), key=lambda kv: (-kv[1], kv[0]))[:4]
    not_code = {"HTML", "CSS", "Dockerfile", "Shell", "Makefile"}
    others = [n for n in sorted(sizes, key=lambda n: -sizes[n]) if n not in projects_by_lang and n not in not_code][:3]
    body += text(x0, 184, "Langage principal de mes projets publics", 15, TEXT, 600)
    bar, x = "", 0.0
    for n, c in top:
        w = 330 * c / total
        bar += f'<rect x="{x0 + x:.1f}" y="198" width="{w:.1f}" height="11" fill="{colors[n]}"/>'
        x += w
    body += f'<clipPath id="bar"><rect x="{x0}" y="198" width="330" height="11" rx="5.5"/></clipPath><g clip-path="url(#bar)"><rect x="{x0}" y="198" width="330" height="11" fill="#2B3A8A"/>{bar}</g>'
    for i, (n, c) in enumerate(top):
        lx, ly = x0 + (i % 2) * 175, 240 + (i // 2) * 27
        body += f'<circle cx="{lx + 5}" cy="{ly - 5}" r="5" fill="{colors[n]}"/>' + text(lx + 18, ly, f"{n} · {c} projet{'s' if c > 1 else ''}", 14.5, MUTED)
    if others:
        body += text(x0, 298, "Aussi utilisés : " + ", ".join(others), 14.5, MUTED)
    body += text(x0, 334, "Une étoile par jour : plus elle brille, plus j'ai codé.", 13, "#8C94BD")
    svg("galaxie.svg", 840, 360, f"{cal['totalContributions']} contributions sur un an, représentées en galaxie", body,
        "@keyframes spin{to{transform:rotate(360deg)}} .spin{animation:spin 240s linear infinite}",
        '<radialGradient id="core"><stop offset="0" stop-color="#FFF4C2" stop-opacity=".95"/><stop offset=".3" stop-color="#FFB25E" stop-opacity=".45"/><stop offset="1" stop-color="#FF6F61" stop-opacity="0"/></radialGradient>', 60, 70)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    stack()
    projects()
    galaxy(fetch())
