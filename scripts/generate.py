"""Génère les images animées du profil, dans le style du portfolio (aucune dépendance externe).

Usage : GITHUB_TOKEN=... python3 scripts/generate.py
"""
import base64, json, math, os, random, urllib.request
from html import escape
from pathlib import Path

LOGIN = "seyidmedsalem"
# Le portfolio et ce dépôt de profil ne sont pas comptés comme des projets.
IGNORED_REPOS = {"seyidmedsalem.github.io", LOGIN}
OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
BLEU, CIEL, PALE, BLANC, GRIS = "#2563EB", "#60A5FA", "#BFDBFE", "#F5F5F7", "#A9B4CF"


def text(x, y, s, size, fill=BLANC, weight=400, anchor="start", mono=False, extra=""):
    police = f' font-family="{MONO}"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{police} {extra}>{escape(str(s))}</text>')


def svg(name, w, h, title, body, css="", defs="", lune=(.12, .1)):
    (OUT / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" font-family="{SANS}">
<title>{escape(title)}</title>
<defs>
<linearGradient id="nuit" x2="0" y2="1"><stop stop-color="#03050F"/><stop offset=".6" stop-color="#0A1430"/><stop offset="1" stop-color="#14224F"/></linearGradient>
<radialGradient id="lueur" cx="{lune[0]}" cy="{lune[1]}" r=".7"><stop stop-color="#2F5BD8" stop-opacity=".55"/><stop offset="1" stop-color="#2F5BD8" stop-opacity="0"/></radialGradient>
<clipPath id="carte"><rect width="{w}" height="{h}" rx="16"/></clipPath>
{defs}</defs>
<style>
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#carte)"><rect width="{w}" height="{h}" fill="url(#nuit)"/><rect width="{w}" height="{h}" fill="url(#lueur)"/>
{body}</g>
</svg>
''', encoding="utf-8")


def etoiles(w, h, n, seed):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.choice([.6, .8, 1.1])}" fill="#fff" opacity="{r.uniform(.2, .7):.2f}"/>' for _ in range(n))


def fil(d, largeur=3):
    """Le fil bleu du portfolio, avec une lumière qui le parcourt (classe .lum)."""
    return (f'<g fill="none" stroke-linecap="round"><path d="{d}" stroke="{BLEU}" stroke-opacity=".25" stroke-width="{largeur * 4}"/>'
            f'<path d="{d}" stroke="#3B82F6" stroke-width="{largeur}"/>'
            f'<path d="{d}" stroke="#DBEAFE" stroke-width="{largeur}" pathLength="100" stroke-dasharray="7 93" class="lum"/></g>')


LUM = "@keyframes lum{from{stroke-dashoffset:7}to{stroke-dashoffset:-93}} .lum{animation:lum 6s linear infinite}"

LETTRES = {"S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
           "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
           "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
           "I": ["111", "010", "010", "010", "010", "010", "111"],
           "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"]}
LOGO = ('<g fill="none" stroke="#FAFAFA" stroke-linecap="round" stroke-linejoin="round"><path d="M58.8 19.7A29 10.5 -22 1 1 51.5 16.1" stroke-width="1.9" opacity=".5"/><g stroke-width="4.6">'
        '<path d="M21.5 23.6c-1.6-2.2-4.2-3-6.7-2.5-3 .6-4.8 3.4-3.5 5.9 1 1.9 3.6 2.7 5.8 3.4 2.6.9 4.7 2.9 3.9 5.8-.8 2.8-3.9 4.1-6.9 3.5-2.1-.4-3.8-1.5-5-3.1"/><path d="M25.4 43.6 32 20.4l6.6 23.2M28 35.6h8"/>'
        '<path d="M55.6 25c-1.7-2.8-4.4-4.4-7.4-4.2-4.8.4-7.6 5-7.6 11.2s2.8 10.8 7.6 11.2c3 .2 5.7-1.4 7.4-4.2"/></g></g><circle cx="57.2" cy="16.2" r="4.2" fill="#60A5FA"/>')


def header():
    """Des pixels sortent du sable et écrivent SEYID, comme à l'ouverture du site."""
    r, pas = random.Random(4), 18
    largeur = sum(len(LETTRES[c][0]) + 1 for c in "SEYID") - 1
    x0, y0, pixels = (840 - largeur * pas) / 2, 66, ""
    for c in "SEYID":
        for j, ligne in enumerate(LETTRES[c]):
            for i, plein in enumerate(ligne):
                if plein == "1":
                    x, y = x0 + i * pas, y0 + j * pas
                    couleur = r.choice(["#2563EB", "#1D4ED8", "#2B5FE8", "#3B82F6", "#3B82F6", "#8CC4FF"])
                    pixels += (f'<rect x="{x:.0f}" y="{y}" width="15" height="15" rx="2" fill="{couleur}" stroke="#93C5FD" stroke-opacity=".55" class="px" '
                               f'style="--x:{r.uniform(-190, 190):.0f}px;--y:{r.uniform(60, 250):.0f}px;--r:{r.uniform(-260, 260):.0f}deg;animation-delay:{r.uniform(0, 1.1):.2f}s"/>')
        x0 += (len(LETTRES[c][0]) + 1) * pas
    grains = "".join(f'<rect x="{r.gauss(420, 170):.0f}" y="{r.uniform(212, 262):.0f}" width="{t}" height="{t}" rx="1" fill="{r.choice(["#2563EB", "#1D4ED8", "#60A5FA"])}" opacity="{r.uniform(.35, .9):.2f}"/>'
                     for t in [r.randint(3, 7) for _ in range(46)])
    rides = "".join(f'<path d="M-10 {y}Q210 {y - 16} 420 {y}T850 {y - 6}"/>' for y in range(296, 420, 11))
    chemin = "M398 262C452 286 372 300 430 320S640 330 704 356S820 384 850 388"
    pas_sable = "".join(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="2.6" transform="rotate(16 {x} {y})"/>' for x, y in
                        [(462, 290), (490, 303), (522, 300), (556, 313), (592, 309), (630, 322), (668, 321), (706, 336), (746, 337), (786, 354)])
    corps = (etoiles(840, 230, 60, 7)
             + '<path d="M0 250Q120 214 236 242T470 236Q640 204 840 238V420H0Z" fill="#0B1533"/>'
             + '<path d="M0 270Q210 240 420 262T840 250V420H0Z" fill="url(#sable)"/>'
             + f'<g fill="none" stroke="#7C9BE8" stroke-opacity=".13">{rides}</g><g fill="#050A1C" opacity=".75">{pas_sable}</g>'
             + fil(chemin) + grains + pixels
             + f'<g transform="translate(30 20) scale(.84)">{LOGO}</g>'
             + text(40, 326, "Seyid Ahmedsalem Cheikh", 25, BLANC, 600)
             + f'<text x="40" y="357" font-size="20" fill="#D4D9E8">Développeur <tspan fill="{CIEL}" font-weight="700">Full-Stack</tspan></text>'
             + text(40, 387, "Master 2 à Rabat. Stage PFE en 2027.", 17, "#D4D9E8")
             + text(800, 306, "Nouakchott → Rabat", 17, BLANC, 500, "end"))
    svg("traversee.svg", 840, 420, "Seyid Ahmedsalem Cheikh, développeur Full-Stack. Master 2 à Rabat, stage PFE en 2027.", corps,
        "@keyframes px{from{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}} .px{transform-box:fill-box;transform-origin:center;animation:px 1.9s cubic-bezier(.2,.8,.2,1) both}" + LUM,
        '<linearGradient id="sable" x2="0" y2="1"><stop stop-color="#1B2A5C"/><stop offset="1" stop-color="#25356F"/></linearGradient>')


# Les phrases et les icônes sont celles du portfolio. « Démo » : le code de l'application reste privé.
PROJETS = [("exam-ai", "Exam AI", ["Un cours devient un résumé,", "un QCM et des flashcards."], "SwiftUI · Kotlin", "Démo"),
           ("mes-depenses", "Mes Dépenses", ["Le mois en clair : budgets,", "factures, et ce qu'il en reste."], "SwiftUI", "Démo"),
           ("entretien", "Entretien", ["Un recruteur pose ses questions.", "On répond à la voix ou au clavier."], "SwiftUI · IA locale", "Démo"),
           ("nez", "Bibliothèque des odeurs", ["Un nez électronique qui reconnaît", "les odeurs."], "Python · React · SwiftUI", "Code"),
           ("boutique", "Boutique", ["Stock réservé, commandes suivies", "jusqu'à la livraison."], "Spring Boot · OpenFeign", "Code"),
           ("tournois", "Tournois", ["Calendrier automatique, scores", "et classement."], "Spring Cloud · Docker", "Code"),
           ("arrosage", "Arrosage", ["Surveille l'humidité du sol", "et automatise l'arrosage."], "ESP32 · Node.js · React", "Code"),
           ("ascenseur", "Ascenseur", ["Un thread par cabine, et un", "algorithme qui réduit l'attente."], "Java · threads", "Code")]
TRAITS = {"boutique": '<path d="M5 8h14l-1 11.5H6L5 8Z"/><path d="M9 8V7a3 3 0 0 1 6 0v1"/>',
          "tournois": '<path d="M8 4h8v5a4 4 0 0 1-8 0V4Z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8.5 20h7M9.5 17h5v3h-5z"/>',
          "arrosage": '<path d="M12 3.5c3.5 4.3 5.5 7.3 5.5 10a5.5 5.5 0 0 1-11 0c0-2.7 2-5.700 5.5-10Z"/><path d="M12 16.5a3 3 0 0 0 3-3"/>',
          "ascenseur": '<rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M12 3.5v17M8.5 10.5v3M15.5 10.5v3"/>'}


def projets():
    for i, (cle, titre, phrase, tech, lien) in enumerate(PROJETS):
        if cle in TRAITS:
            clair = i % 2 == 1
            icone = (f'<rect width="64" height="64" rx="15" fill="url(#{"clair" if clair else "bleu"})"/><g transform="translate(14 14) scale(1.5)" fill="none" '
                     f'stroke="{"#1D4ED8" if clair else "#fff"}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{TRAITS[cle]}</g>')
        else:
            image = base64.b64encode((OUT / "icones" / f"{cle}.webp").read_bytes()).decode()
            icone = f'<image width="64" height="64" clip-path="url(#ic)" href="data:image/webp;base64,{image}"/>'
        corps = (f'<g transform="translate(24 24)">{icone}</g>' + text(106, 47, titre, 21, BLANC, 700)
                 + "".join(text(106, 76 + 23 * j, p, 16.5, "#C9D2EA") for j, p in enumerate(phrase))
                 + text(106, 131, tech, 14, "#93C5FD", mono=True)
                 + text(386, 131, lien + " ↗", 14, BLANC, 600, "end")
                 + '<rect x=".75" y=".75" width="408.5" height="150.5" rx="15.500" fill="none" stroke="#60A5FA" stroke-opacity=".35" stroke-width="1.5"/>')
        svg(f"projet-{cle}.svg", 410, 152, titre, corps, defs='<linearGradient id="bleu" x2="0" y2="1"><stop stop-color="#5B9BFF"/><stop offset="1" stop-color="#1D4ED8"/></linearGradient>'
            '<linearGradient id="clair" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#BFD7FF"/></linearGradient><clipPath id="ic"><rect width="64" height="64" rx="15"/></clipPath>')


def competences():
    etages = [("Ce que vous voyez", "React · TypeScript · SwiftUI · Kotlin"), ("Ce qui réfléchit", "Java · Spring Boot · Node.js · Python"),
              ("Ce qui se souvient", "PostgreSQL · MySQL"), ("Ce qui relie le tout", "Docker · MQTT · ESP32")]
    corps, cx = text(40, 56, "De l'interface à l'infrastructure.", 27, BLANC, 700), 190
    dalles = ""
    for i in reversed(range(4)):
        y = 122 + i * 66
        haut, cote = ["#3B82F6", "#2563EB", "#1D4ED8", "#1A3FA8"][i], ["#1D4ED8", "#1A3FA8", "#16338A", "#122A70"][i]
        dalles += (f'<g class="et" style="animation-delay:-{i * .7:.1f}s"><path d="M{cx - 128} {y}v14L{cx} {y + 60}L{cx + 128} {y + 14}V{y}L{cx} {y + 46}Z" fill="{cote}"/>'
                   f'<path d="M{cx} {y - 46}L{cx + 128} {y}L{cx} {y + 46}L{cx - 128} {y}Z" fill="{haut}" fill-opacity=".93" stroke="#93C5FD" stroke-opacity=".7"/>'
                   + "".join(f'<circle cx="{cx - 92 + k * 13}" cy="{y + 20 + k * 4.7:.1f}" r="2" fill="#DBEAFE" opacity="{.9 if (k + i) % 3 else .35}"/>' for k in range(7)) + '</g>')
    corps += dalles
    for i, (nom, techs) in enumerate(etages):
        y = 122 + i * 66
        corps += (f'<path d="M326 {y}H372" stroke="#60A5FA" stroke-opacity=".6"/><circle cx="372" cy="{y}" r="3" fill="#60A5FA"/>'
                  + text(390, y - 5, nom, 19, BLANC, 600) + text(390, y + 20, techs, 16.5, "#93C5FD", mono=True))
    svg("competences.svg", 840, 402, "Mes compétences, de l'interface à l'infrastructure", corps,
        "@keyframes et{50%{transform:translateY(-5px)}} .et{animation:et 5s ease-in-out infinite}")


def parcours():
    """Deux branches, Nouakchott et Rabat, comme dans git."""
    haut, bas = 128, 196
    points = [(70, haut, "2022", "Licence", "ISCAE"), (210, haut, "2023", "Stage", "NIC.mr"), (350, haut, "2024", "Stage", "Syskat"),
              (490, bas, "2025", "Master", "Rabat"), (630, haut, "2026", "Stage", "NIC.mr"), (770, bas, "2027", "Stage PFE", "Votre entreprise")]
    corps = text(40, 52, "De Nouakchott à Rabat.", 27, BLANC, 700)
    corps += f'<path d="M70 {haut}H630" stroke="#60A5FA" stroke-width="2.5" stroke-opacity=".75"/><path d="M630 {haut}C700 {haut} 690 {bas} 770 {bas}" fill="none" stroke="#60A5FA" stroke-width="2.5" stroke-dasharray="4 7" stroke-linecap="round"/>'
    corps += fil(f"M70 {haut}H350C430 {haut} 410 {bas} 490 {bas}H770", 2.5)
    for x, y, annee, nom, lieu in points:
        futur = annee == "2027"
        corps += (f'<circle cx="{x}" cy="{y}" r="13" fill="#60A5FA" opacity=".25" class="{"bat" if futur else ""}"/><circle cx="{x}" cy="{y}" r="6.5" fill="{"#fff" if futur else "#0A1430"}" stroke="#BFDBFE" stroke-width="2.5"/>')
        if y == haut:
            corps += text(x, y - 24, annee, 15, PALE, 600, "middle", True)
            yy = y + 34
        else:
            corps += text(x, y - 24, annee, 15, PALE, 600, "middle", True)
            yy = y + 36
        if x == 770:
            corps += text(804, yy, nom, 16, BLANC, 600, "end") + text(804, yy + 21, lieu, 14.5, GRIS, anchor="end")
        else:
            corps += text(x, yy, nom, 16, BLANC, 600, "middle") + text(x, yy + 21, lieu, 14.5, GRIS, anchor="middle")
    svg("parcours.svg", 840, 280, "Mon parcours de Nouakchott à Rabat, de 2022 à 2027", corps, "@keyframes bat{50%{opacity:.75}} .bat{animation:bat 2.4s ease-in-out infinite}" + LUM, lune=(.3, 0))


def fetch():
    query = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name primaryLanguage{name}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def contributions(user):
    """Une année en pixels : une colonne par semaine, posée sur le sable."""
    cal = user["contributionsCollection"]["contributionCalendar"]
    semaines = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    jours = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    record = suite = 0
    for c in jours:
        suite = suite + 1 if c else 0
        record = max(record, suite)
    sommet, sol, pas = max(semaines) or 1, 262, 9.2
    pixels = ""
    for i, n in enumerate(semaines):
        haut = math.ceil(17 * math.sqrt(n / sommet)) if n else 0
        x = 40 + i * pas
        if not haut:
            pixels += f'<rect x="{x:.1f}" y="{sol - 3}" width="7.4" height="2.4" rx="1" fill="#5B76BD" opacity=".7"/>'
            continue
        colonne = "".join(f'<rect x="{x:.1f}" y="{sol - (k + 1) * pas:.1f}" width="7.4" height="7.4" rx="1.2" fill="{["#1D4ED8", "#2563EB", "#3B82F6", "#60A5FA", "#BFDBFE"][min(4, k * 5 // 17)]}"/>' for k in range(haut))
        pixels += f'<g class="col" style="animation-delay:{i * .022:.2f}s">{colonne}</g>'
    corps = (text(40, 52, "Mon année en pixels.", 27, BLANC, 700)
             + f'<path d="M0 {sol}Q220 {sol - 6} 420 {sol + 2}T840 {sol - 4}V330H0Z" fill="#1B2A5C"/>' + pixels
             + text(40, 300, "Une colonne par semaine.", 16, "#C9D2EA"))
    x = 566
    for i, (valeur, nom) in enumerate([(cal["totalContributions"], "contributions"), (sum(1 for c in jours if c), "jours actifs"), (record, "jours d'affilée")]):
        corps += text(x, 98 + i * 50, valeur, 34, [BLANC, PALE, CIEL][i], 700) + text(x + 84, 96 + i * 50, nom, 17, "#C9D2EA")
    langages = {}
    for depot in user["repositories"]["nodes"]:
        if depot["name"] not in IGNORED_REPOS and depot["primaryLanguage"]:
            nom = depot["primaryLanguage"]["name"]
            langages[nom] = langages.get(nom, 0) + 1
    tete = sorted(langages.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    corps += text(x, 291, " · ".join(f"{n} {c}" for n, c in tete), 13, PALE, mono=True) + text(x, 311, "Langage principal, projets publics", 13.5, GRIS)
    svg("contributions.svg", 840, 330, f"{cal['totalContributions']} contributions sur un an, une colonne de pixels par semaine", corps,
        "@keyframes col{from{transform:translateY(190px);opacity:0}} .col{animation:col 1.1s cubic-bezier(.2,.8,.2,1) both}", lune=(.75, 0))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    projets()
    competences()
    parcours()
    contributions(fetch())
