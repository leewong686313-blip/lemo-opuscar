#!/usr/bin/env python3
"""SocialAI : centre de pilotage multi-comptes (Python standard, aucune dépendance).

Commandes (voir README.md) :
  audit | production | rapport | calendrier | monetisation | nouveau_compte |
  controle_qualite | synchronisation | valider | publie | sauvegarde | dashboard | quotidien
Aucune commande n'appelle d'API payante, ni Claude, ni ne publie quoi que ce soit.
"""
import argparse, unicodedata, csv, datetime as dt, difflib, glob, html, json, os, re, shutil, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)
TODAY = dt.date.today()
POST_FIELDS = ["account", "platform", "post_date", "label", "format", "duration_s", "views", "likes", "comments",
               "shares", "saves", "avg_watch_s", "completion", "new_followers", "source"]
CAL_FIELDS = ["date", "handle", "platform", "slot_id", "statut", "package"]
PUB_FIELDS = ["date_publication", "handle", "platform", "package", "titre", "url", "note"]
SECTIONS = ["Recherche du sujet", "Idée originale", "Hook (0-3 s)", "Script complet", "Storyboard",
            "Découpage en scènes", "Instructions de montage", "Prompts de génération visuelle",
            "Musique (droits vérifiables)", "Texte à l'écran", "Sous-titres", "Titre", "Description",
            "Hashtags", "Appel à l'action", "Miniature"]
TODO = "À COMPLÉTER"


# ---------- utilitaires ----------
def jload(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default

def jsave(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)

def cread(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def cwrite(path, rows, fields):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

def num(x):
    try:
        return float(str(x).replace(",", ".").replace("%", "").replace(" ", "") or 0)
    except ValueError:
        return 0.0

def slug(s, n=40):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return s[:n] or "sans-titre"

def safe(h):  # nom de dossier sûr (gère les caractères non latins)
    return re.sub(r"[^\w.\-]", "_", h)

def db():
    return jload(P("data", "accounts.json"))

def settings():
    return jload(P("config", "settings.json"), {})

def account(h):
    for a in db()["comptes"]:
        if a["handle"] == h:
            return a
    sys.exit(f"Compte inconnu : {h} (voir data/accounts.json)")

def say(msg):
    print(msg)


# ---------- statistiques ----------
def stats_for(h, days=None):
    rows = [r for r in cread(P("data", "stats", "posts.csv")) if r["account"] == h]
    if days:
        lim = (TODAY - dt.timedelta(days=days)).isoformat()
        rows = [r for r in rows if r["post_date"] >= lim]
    return rows

def summarize(rows):
    if not rows:
        return None
    v = [num(r["views"]) for r in rows]
    eng = sum(num(r["likes"]) + num(r["comments"]) + num(r["shares"]) + num(r["saves"]) for r in rows)
    vids = [r for r in rows if num(r["duration_s"]) > 0]
    ret = [num(r["avg_watch_s"]) / num(r["duration_s"]) for r in vids if num(r["duration_s"])]
    dates = sorted(r["post_date"] for r in rows)
    return {
        "posts": len(rows), "vues": int(sum(v)), "vues_moy": round(sum(v) / len(v)),
        "vues_med": int(sorted(v)[len(v) // 2]), "engagement_pct": round(100 * eng / max(sum(v), 1), 2),
        "visionnage_moy_s": round(sum(num(r["avg_watch_s"]) for r in rows) / len(rows), 1),
        "part_regardee_pct": round(100 * sum(ret) / len(ret), 1) if ret else None,
        "completion_moy_pct": round(100 * sum(num(r["completion"]) for r in rows) / len(rows), 2),
        "nouveaux_abonnes": int(sum(num(r["new_followers"]) for r in rows)),
        "premier": dates[0], "dernier": dates[-1],
        "jours_sans_post": (TODAY - dt.date.fromisoformat(dates[-1])).days,
    }

def buckets(rows):
    out = {}
    for r in rows:
        d = num(r["duration_s"])
        k = "photo/carrousel" if r["format"] == "photo" else ("<20 s" if d < 20 else "20-45 s" if d < 45 else "45-75 s" if d < 75 else ">75 s")
        out.setdefault(k, []).append(r)
    return {k: summarize(v) for k, v in out.items()}


# ---------- AUDIT ----------
def cmd_audit(a):
    targets = [a.account] if a.account else [c["handle"] for c in db()["comptes"]]
    for h in targets:
        rows = stats_for(h)
        d = P("accounts", safe(h)); os.makedirs(d, exist_ok=True)
        out = [f"# Statistiques calculées — {h}", f"_Généré par `socialai.py audit` le {TODAY}. Ne pas éditer : relancer la commande._", ""]
        s = summarize(rows)
        if not s:
            out += ["**Aucune donnée importée.** Voir `import/LISEZMOI.md` pour importer un export TikTok Studio / YouTube Studio / Meta."]
        else:
            out += ["| Indicateur | Valeur |", "|---|---|"] + [f"| {k} | {v} |" for k, v in s.items()]
            out += ["", "## Par format / durée", "| Format | Posts | Vues moy. | Part regardée % | Engagement % |", "|---|---|---|---|---|"]
            for k, b in sorted(buckets(rows).items()):
                out.append(f"| {k} | {b['posts']} | {b['vues_moy']} | {b['part_regardee_pct']} | {b['engagement_pct']} |")
            srt = sorted(rows, key=lambda r: num(r["views"]), reverse=True)
            fmt = lambda r: f"| {r['post_date']} | {r['label']} | {int(num(r['views']))} | {r['avg_watch_s']} s / {r['duration_s']} s | {int(num(r['likes']))} |"
            out += ["", "## Top 5 (vues)", "| Date | Sujet | Vues | Visionnage moy. / durée | Likes |", "|---|---|---|---|---|"] + [fmt(r) for r in srt[:5]]
            out += ["", "## Flop 5 (vues)", "| Date | Sujet | Vues | Visionnage moy. / durée | Likes |", "|---|---|---|---|---|"] + [fmt(r) for r in srt[-5:]]
            labels = [r["label"].lower() for r in rows]
            dup = sum(1 for i, x in enumerate(labels) for y in labels[i + 1:] if difflib.SequenceMatcher(None, x, y).ratio() > 0.85)
            out += ["", f"Paires de posts quasi identiques détectées : **{dup}**"]
        with open(os.path.join(d, "STATS_AUTO.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")
        say(f"audit {h}: {s['posts'] if s else 0} posts -> accounts/{safe(h)}/STATS_AUTO.md")


# ---------- CALENDRIER ----------
def cmd_calendrier(a):
    cfg = settings(); horizon = TODAY + dt.timedelta(days=cfg.get("horizon_calendrier_jours", 30))
    path = P("data", "calendar.csv"); cal = cread(path); ids = {r["slot_id"] for r in cal}; added = 0
    for c in db()["comptes"]:
        if c["status"] != "actif":
            continue
        start = dt.date.fromisoformat(c.get("prochaine_publication") or TODAY.isoformat())
        n = int(c.get("cadence_jours", 2))
        for pf in c["platforms"]:
            d = start
            while d <= horizon:
                sid = f"{d}_{safe(c['handle'])}_{pf}"
                if sid not in ids and d >= TODAY:
                    cal.append({"date": d.isoformat(), "handle": c["handle"], "platform": pf, "slot_id": sid, "statut": "prevu", "package": ""})
                    ids.add(sid); added += 1
                d += dt.timedelta(days=n)
    cal.sort(key=lambda r: (r["date"], r["handle"]))
    cwrite(path, cal, CAL_FIELDS)
    lines = ["# Calendrier éditorial", f"_Généré le {TODAY} — source : data/calendar.csv_", "", "| Date | Compte | Plateforme | Statut | Dossier |", "|---|---|---|---|---|"]
    lines += [f"| {r['date']} | {r['handle']} | {r['platform']} | {r['statut']} | {r['package']} |" for r in cal if r["date"] >= TODAY.isoformat()]
    blocked = [c["handle"] for c in db()["comptes"] if c["status"] != "actif"]
    lines += ["", f"Comptes sans créneau (thème/connexion à vérifier) : {', '.join(blocked)}"]
    with open(P("reports", "CALENDRIER.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    say(f"calendrier: +{added} créneaux, {len(cal)} au total -> reports/CALENDRIER.md")


# ---------- PRODUCTION ----------
def next_idea(h):
    path = P("data", "backlog", safe(h) + ".json"); bl = jload(path)
    if not bl:
        return None, None, None
    for i in bl["idees"]:
        if i.get("statut", "libre") == "libre":
            return i, bl, path
    return None, bl, path

def package_md(h, idea, serie, slot):
    head = [f"# {idea['titre']}", "", f"- Compte : **{h}** · Plateforme : {slot['platform']} · Créneau : {slot['date']}",
            f"- Série : {serie.get('nom', '-') if serie else '-'} · Épisode : {idea.get('episode', '-')}",
            f"- Durée cible : {idea.get('duree_cible_s', '?')} s · Format : {idea.get('format', 'vidéo 9:16')}", ""]
    pre = {"Idée originale": idea.get("concept", TODO), "Hook (0-3 s)": idea.get("hook", TODO), "Titre": idea["titre"]}
    body = []
    for i, s in enumerate(SECTIONS, 1):
        body += [f"## {i}. {s}", pre.get(s, TODO), ""]
    return "\n".join(head + body)

def cmd_production(a):
    cal = cread(P("data", "calendar.csv")); lim = (TODAY + dt.timedelta(days=a.jours)).isoformat(); made = []
    for slot in cal:
        if slot["statut"] != "prevu" or slot["date"] > lim or (a.account and slot["handle"] != a.account):
            continue
        idea, bl, path = next_idea(slot["handle"])
        if not idea:
            say(f"! {slot['handle']}: backlog vide -> ajouter des idées dans data/backlog/{safe(slot['handle'])}.json"); continue
        serie = next((s for s in bl.get("series", []) if s["id"] == idea.get("serie")), None)
        folder = P("production", safe(slot["handle"]), f"{slot['date']}_{slug(idea['titre'])}")
        os.makedirs(folder, exist_ok=True)
        if not os.path.exists(os.path.join(folder, "package.md")):  # jamais d'écrasement
            with open(os.path.join(folder, "package.md"), "w", encoding="utf-8") as f:
                f.write(package_md(slot["handle"], idea, serie, slot))
        jsave(os.path.join(folder, "brief.json"), {"handle": slot["handle"], "slot_id": slot["slot_id"], "platform": slot["platform"],
              "date": slot["date"], "idee_id": idea["id"], "titre": idea["titre"], "hook": idea.get("hook", ""), "statut": "a_ecrire"})
        idea["statut"] = "utilise"; idea["slot"] = slot["slot_id"]; jsave(path, bl)
        slot["statut"] = "en_production"; slot["package"] = os.path.relpath(folder, ROOT).replace("\\", "/")
        made.append(slot["package"])
    cwrite(P("data", "calendar.csv"), cal, CAL_FIELDS)
    todo = ["# Paquets à écrire par Claude", "", "Dire à Claude : « PRODUCTION : écris les paquets listés dans production/A_ECRIRE.md ».",
            "Claude lit UNIQUEMENT : le package.md, la STRATEGIE.md du compte et library/REGLES_PRODUCTION.md.", ""]
    for b in sorted(glob.glob(P("production", "*", "*", "brief.json"))):
        j = jload(b)
        if j["statut"] == "a_ecrire":
            todo.append(f"- [ ] `{os.path.relpath(os.path.dirname(b), ROOT)}` — {j['handle']} — {j['titre']}")
    with open(P("production", "A_ECRIRE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(todo) + "\n")
    say(f"production: {len(made)} paquet(s) créé(s) -> production/A_ECRIRE.md")


# ---------- CONTROLE QUALITE ----------
def section(text, name):
    m = re.search(r"## \d+\. " + re.escape(name) + r"\n(.*?)(?=\n## \d+\. |\Z)", text, re.S)
    return m.group(1).strip() if m else ""

def ffprobe(path):
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                              "-of", "json", path], capture_output=True, text=True, timeout=60).stdout
        j = json.loads(out); s = j["streams"][0]
        return int(s["width"]), int(s["height"]), float(j["format"]["duration"])
    except Exception:
        return None

def cmd_controle_qualite(a):
    cfg = settings(); lim = cfg.get("limites", {}); thr = cfg.get("seuil_doublon", 0.82)
    briefs = sorted(glob.glob(P("production", "*", "*", "brief.json")))
    corpus = [(jload(b)["handle"], jload(b)["titre"] + " " + jload(b).get("hook", ""), b) for b in briefs]
    corpus += [(r["account"], r["label"], "historique") for r in cread(P("data", "stats", "posts.csv"))]
    rep = ["# Contrôle qualité", f"_Généré le {TODAY}_", ""]; ok_n = 0
    for b in briefs:
        j = jload(b); folder = os.path.dirname(b); issues = []
        text = open(os.path.join(folder, "package.md"), encoding="utf-8").read()
        missing = [s for s in SECTIONS if not section(text, s) or TODO in section(text, s)]
        if missing:
            issues.append("sections incomplètes : " + ", ".join(missing))
        L = lim.get(j["platform"], {})
        tags = re.findall(r"#\w+", section(text, "Hashtags"))
        if tags and L.get("hashtags") and not (L["hashtags"][0] <= len(tags) <= L["hashtags"][1]):
            issues.append(f"{len(tags)} hashtags (attendu {L['hashtags'][0]}-{L['hashtags'][1]})")
        desc = section(text, "Description")
        if L.get("legende_max") and len(desc) > L["legende_max"]:
            issues.append(f"description trop longue ({len(desc)} > {L['legende_max']})")
        me = j["titre"] + " " + j.get("hook", "")
        for h, other, src in corpus:
            if src == b:
                continue
            r = difflib.SequenceMatcher(None, me.lower(), other.lower()).ratio()
            if r >= thr:
                issues.append(f"doublon possible ({r:.0%}) avec {h} : « {other[:60]} »"); break
        if "______" in text or "[Prénom]" in text:
            issues.append("avertissement : champ à remplir au tournage ou au montage (______ / [Prénom])")
        if not glob.glob(os.path.join(folder, "*.srt")):
            issues.append("pas de fichier .srt")
        vids = [v for v in glob.glob(os.path.join(folder, "*")) if v.lower().endswith((".mp4", ".mov", ".webm"))]
        for v in vids:
            info = ffprobe(v)
            if info:
                w, hh, du = info
                if abs(w / hh - 9 / 16) > 0.02: issues.append(f"{os.path.basename(v)} : ratio {w}x{hh} ≠ 9:16")
                if w < 1080: issues.append(f"{os.path.basename(v)} : résolution {w}x{hh} < 1080x1920")
                if L.get("duree_max_s") and du > L["duree_max_s"]: issues.append(f"{os.path.basename(v)} : {du:.0f} s > {L['duree_max_s']} s")
        if not vids:
            issues.append("vidéo non encore déposée (normal avant montage)")
        blocking = [i for i in issues if not i.startswith(("vidéo non encore", "avertissement"))]
        if not blocking and j["statut"] in ("a_ecrire", "ecrit"):
            j["statut"] = "qc_ok" if vids else "ecrit"; jsave(b, j)
        ok_n += not blocking
        rep += [f"## {'✅' if not blocking else '❌'} {os.path.relpath(folder, ROOT)} — statut {j['statut']}"] + [f"- {i}" for i in issues] + [""]
    with open(P("reports", "CONTROLE_QUALITE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")
    say(f"controle_qualite: {ok_n}/{len(briefs)} sans défaut bloquant -> reports/CONTROLE_QUALITE.md")


# ---------- VALIDER / PUBLIE ----------
def cmd_valider(a):
    folder = P(a.dossier) if not os.path.isabs(a.dossier) else a.dossier
    j = jload(os.path.join(folder, "brief.json")) or sys.exit("brief.json introuvable")
    text = open(os.path.join(folder, "package.md"), encoding="utf-8").read()
    dest = P("publication", "a_publier", f"{j['date']}_{safe(j['handle'])}_{j['platform']}")
    if os.path.exists(dest):
        sys.exit(f"Existe déjà : {dest} (rien n'est écrasé)")
    shutil.copytree(folder, dest)  # copie : l'original reste intact
    sheet = [f"# À publier — {j['handle']} ({j['platform']}) — {j['date']}", "",
             "## Titre", section(text, "Titre"), "", "## Légende / description (copier-coller)", section(text, "Description"), "",
             section(text, "Hashtags"), "", "## Procédure", f"Voir library/PUBLICATION.md, section {j['platform']}.",
             "", f"Après publication : `python socialai.py publie {os.path.relpath(dest, ROOT)} --url <lien>`"]
    with open(os.path.join(dest, "A_PUBLIER.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(sheet) + "\n")
    j["statut"] = "valide"; jsave(os.path.join(folder, "brief.json"), j); jsave(os.path.join(dest, "brief.json"), j)
    say(f"validé -> {os.path.relpath(dest, ROOT)}/A_PUBLIER.md")

def cmd_publie(a):
    folder = P(a.dossier) if not os.path.isabs(a.dossier) else a.dossier
    j = jload(os.path.join(folder, "brief.json")) or sys.exit("brief.json introuvable")
    dest = P("publication", "publie", os.path.basename(folder))
    pubs = cread(P("data", "publications.csv"))
    pubs.append({"date_publication": a.date or TODAY.isoformat(), "handle": j["handle"], "platform": j["platform"],
                 "package": os.path.relpath(dest, ROOT).replace("\\", "/"), "titre": j["titre"], "url": a.url or "", "note": ""})
    cwrite(P("data", "publications.csv"), pubs, PUB_FIELDS)
    cal = cread(P("data", "calendar.csv"))
    for r in cal:
        if r["slot_id"] == j["slot_id"]:
            r["statut"] = "publie"
    cwrite(P("data", "calendar.csv"), cal, CAL_FIELDS)
    j["statut"] = "publie"; jsave(os.path.join(folder, "brief.json"), j)
    if not os.path.exists(dest):
        shutil.move(folder, dest)
    say(f"publication enregistrée : {j['handle']} {j['platform']} -> data/publications.csv")


# ---------- MONETISATION ----------
def latest_snapshot(h):
    rows = [r for r in cread(P("data", "stats", "accounts_snapshot.csv")) if r["account"] == h]
    return max(rows, key=lambda r: r["date"]) if rows else None

def cmd_monetisation(a):
    prog = jload(P("data", "monetisation.json"), {"programmes": []})["programmes"]
    out = ["# Monétisation — écarts aux seuils", f"_Généré le {TODAY}. Seuils à revérifier sur les pages officielles (liens dans data/monetisation.json). Aucun revenu n'est garanti._", ""]
    for c in db()["comptes"]:
        h = c["handle"]; snap = latest_snapshot(h); s30 = summarize(stats_for(h, 30))
        fol = int(num(snap["followers"])) if snap else None; v30 = s30["vues"] if s30 else None
        out += [f"## {h}", f"Abonnés : {fol if fol is not None else 'inconnu'} · Vues 30 j : {v30 if v30 is not None else 'inconnu'}", ""]
        for p in prog:
            if p["plateforme"] not in c["platforms"]:
                continue
            parts = []
            if "abonnes_min" in p:
                parts.append(f"abonnés {fol}/{p['abonnes_min']}" if fol is not None else f"abonnés ?/{p['abonnes_min']}")
            if "vues_30j_min" in p:
                parts.append(f"vues 30 j {v30}/{p['vues_30j_min']}" if v30 is not None else f"vues 30 j ?/{p['vues_30j_min']}")
            ok = fol is not None and fol >= p.get("abonnes_min", 0) and (v30 or 0) >= p.get("vues_30j_min", 0)
            out.append(f"- **{p['nom']}** : {'seuils chiffrés atteints (vérifier les autres conditions)' if ok else 'non atteint'} — {', '.join(parts) or 'pas de seuil chiffré'} — {p.get('autres_conditions', '')}")
        out.append("")
    with open(P("reports", "MONETISATION.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    say("monetisation -> reports/MONETISATION.md")


# ---------- NOUVEAU COMPTE ----------
def cmd_nouveau_compte(a):
    d = db()
    if any(c["handle"] == a.handle for c in d["comptes"]):
        sys.exit("Ce compte existe déjà.")
    d["comptes"].append({"handle": a.handle, "platforms": a.plateformes.split(","), "status": "a_verifier", "theme_verifie": False,
                         "niche": a.niche, "langue": a.langue, "pays": None, "connexion": {p: "non_connecte" for p in a.plateformes.split(",")},
                         "source_stats": None, "cadence_jours": a.cadence, "prochaine_publication": (TODAY + dt.timedelta(days=2)).isoformat(),
                         "audit": "en_attente_donnees", "email_ref": a.email_ref, "notes": ""})
    for p in a.plateformes.split(","):
        if p not in d["plateformes_supportees"]:
            d["plateformes_supportees"].append(p)
    d["maj"] = TODAY.isoformat(); jsave(P("data", "accounts.json"), d)
    folder = P("accounts", safe(a.handle)); os.makedirs(folder, exist_ok=True)
    for name in ("PROFIL.md", "AUDIT.md", "STRATEGIE.md"):
        dst = os.path.join(folder, name)
        if not os.path.exists(dst):
            src = open(P("templates", name), encoding="utf-8").read()
            open(dst, "w", encoding="utf-8").write(src.replace("{{HANDLE}}", a.handle))
    jsave(P("data", "backlog", safe(a.handle) + ".json"), {"series": [], "idees": []})
    say(f"compte {a.handle} créé (statut a_verifier) -> accounts/{safe(a.handle)}/")


# ---------- SYNCHRONISATION ----------
ALIASES = {"post_date": ["post_date", "date", "post time", "posted", "date de publication", "publish time", "video publish time"],
           "label": ["label", "title", "video title", "titre", "caption", "description", "légende"],
           "views": ["views", "video views", "total views", "vues", "plays"],
           "likes": ["likes", "j'aime", "mentions j'aime"], "comments": ["comments", "commentaires"],
           "shares": ["shares", "partages"], "saves": ["saves", "favorites", "enregistrements", "add to favorites"],
           "duration_s": ["duration_s", "duration", "durée", "video duration"],
           "avg_watch_s": ["avg_watch_s", "average watch time", "durée moyenne de visionnage", "average time watched"],
           "completion": ["completion", "watched full video", "full video watched rate", "taux de visionnage complet"],
           "new_followers": ["new_followers", "new followers", "nouveaux abonnés", "subscribers"]}

def cmd_synchronisation(a):
    path = P("data", "stats", "posts.csv"); posts = cread(path)
    keys = {(r["account"], r["platform"], r["post_date"], r["label"]) for r in posts}; added = 0
    for f in sorted(glob.glob(P("import", "*.csv"))):
        base = os.path.basename(f); m = re.match(r"(.+?)__([a-z]+)", base)
        if not m:
            say(f"! {base} ignoré : nommer le fichier <compte>__<plateforme>__<libre>.csv"); continue
        h, pf = m.group(1), m.group(2)
        for r in cread(f):
            low = {k.strip().lower(): v for k, v in r.items() if k}
            row = {"account": h, "platform": pf, "format": low.get("format", "video"), "source": "import"}
            for fld, al in ALIASES.items():
                row[fld] = next((low[x] for x in al if x in low), "")
            row["post_date"] = row["post_date"][:10]
            if row["completion"] and num(row["completion"]) > 1:
                row["completion"] = num(row["completion"]) / 100
            k = (h, pf, row["post_date"], row["label"])
            if k in keys or not row["post_date"]:
                continue
            posts.append(row); keys.add(k); added += 1
        shutil.move(f, P("import", "done", f"{TODAY}_{base}"))
    cwrite(path, posts, POST_FIELDS)
    say(f"synchronisation: +{added} lignes importées (doublons ignorés)")
    cmd_sauvegarde(a)


# ---------- SAUVEGARDE ----------
def cmd_sauvegarde(a):
    os.makedirs(P("backups"), exist_ok=True)
    z = P("backups", f"socialai_{dt.datetime.now():%Y%m%d_%H%M%S}.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for top in ("data", "accounts", "config", "library", "production", "publication"):
            for dirpath, _, files in os.walk(P(top)):
                for fn in files:
                    if fn.lower().endswith((".mp4", ".mov", ".webm", ".wav", ".mp3")):
                        continue  # les médias lourds sont à sauvegarder à part (voir README)
                    fp = os.path.join(dirpath, fn); zf.write(fp, os.path.relpath(fp, ROOT))
    n = len(glob.glob(P("backups", "*.zip")))
    say(f"sauvegarde -> backups/{os.path.basename(z)} ({n} sauvegardes ; aucune suppression automatique)")


# ---------- RAPPORT + DASHBOARD ----------
def cmd_rapport(a):
    out = ["# Rapport comparatif (chaque compte est calculé séparément)", f"_Généré le {TODAY}_", "",
           "| Compte | Posts (30 j) | Vues (30 j) | Vues moy. | Part regardée % | Engagement % | Nouveaux abonnés | Jours sans post |", "|---|---|---|---|---|---|---|---|"]
    for c in db()["comptes"]:
        s = summarize(stats_for(c["handle"], 30))
        out.append(f"| {c['handle']} | " + (" | ".join(str(s[k]) for k in ("posts", "vues", "vues_moy", "part_regardee_pct", "engagement_pct", "nouveaux_abonnes", "jours_sans_post")) if s else "pas de données | | | | | | ") + " |")
    out += ["", "Règle : on ne change pas une stratégie sur une seule vidéo. Décision après au moins 5 posts comparables."]
    with open(P("reports", f"RAPPORT_{TODAY}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    say(f"rapport -> reports/RAPPORT_{TODAY}.md")
    cmd_dashboard(a)

def cmd_dashboard(a):
    d = db(); cal = [r for r in cread(P("data", "calendar.csv")) if r["date"] >= TODAY.isoformat()][:60]
    briefs = [jload(b) | {"dossier": os.path.relpath(os.path.dirname(b), ROOT)} for b in sorted(glob.glob(P("production", "*", "*", "brief.json")))]
    accs = []
    for c in d["comptes"]:
        s = summarize(stats_for(c["handle"], 30)); snap = latest_snapshot(c["handle"])
        accs.append({"handle": c["handle"], "status": c["status"], "niche": c.get("niche") or "à vérifier", "langue": c.get("langue") or "?",
                     "connexion": ", ".join(f"{k}: {v}" for k, v in c["connexion"].items()), "abonnes": snap["followers"] if snap else None,
                     "stats": s, "notes": c.get("notes", "")})
    payload = json.dumps({"date": TODAY.isoformat(), "comptes": accs, "calendrier": cal, "paquets": briefs,
                          "hors_liste": d.get("comptes_detectes_hors_liste", [])}, ensure_ascii=False)
    tpl = open(P("templates", "dashboard.html"), encoding="utf-8").read()
    with open(P("dashboard", "index.html"), "w", encoding="utf-8") as f:
        f.write(tpl.replace("/*DATA*/null", payload.replace("</", "<\\/")))
    say("dashboard -> dashboard/index.html")


def cmd_quotidien(a):
    a.account = None; a.jours = 2
    cmd_calendrier(a); cmd_audit(a); cmd_controle_qualite(a); cmd_monetisation(a); cmd_rapport(a); cmd_sauvegarde(a)


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser(description="SocialAI")
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("audit", "production"):
        x = sp.add_parser(name); x.add_argument("--account")
        if name == "production": x.add_argument("--jours", type=int, default=2, help="créneaux à préparer dans les N prochains jours")
    for name in ("rapport", "calendrier", "monetisation", "controle_qualite", "synchronisation", "sauvegarde", "dashboard", "quotidien"):
        sp.add_parser(name)
    x = sp.add_parser("nouveau_compte"); x.add_argument("handle"); x.add_argument("--plateformes", default="tiktok")
    x.add_argument("--langue"); x.add_argument("--niche"); x.add_argument("--cadence", type=int, default=2)
    x.add_argument("--email-ref", help="libellé de la boîte mail (jamais de mot de passe)")
    x = sp.add_parser("valider"); x.add_argument("dossier")
    x = sp.add_parser("publie"); x.add_argument("dossier"); x.add_argument("--url"); x.add_argument("--date")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)

if __name__ == "__main__":
    main()
