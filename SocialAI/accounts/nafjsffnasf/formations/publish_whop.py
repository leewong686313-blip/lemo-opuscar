"""Crée le guide Logement sur Whop (produit caché -> variante -> cours -> visible). Log dans whop_ids.json."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(__file__)); import logement as G
API = "https://api.whop.com/api/v1"; BIZ = "biz_KAPPMGukejBkRH"; COURSES_APP = "app_0vPZThfBpAwLo"
LOG = os.path.join(os.path.dirname(__file__), "whop_ids.json")
ids = json.load(open(LOG)) if os.path.exists(LOG) else {}
def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer proxy-injected"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("ERR", method, path, e.code, e.read()[:500]); raise
def save(): json.dump(ids, open(LOG, "w"), indent=1, ensure_ascii=False)
if "product" not in ids:
    p = call("POST", "/products", {"account_id": BIZ, "title": G.TITLE, "headline": G.HEADLINE[:80], "description": G.DESCRIPTION,
                                    "route": G.ROUTE, "visibility": "hidden"}); ids["product"] = p["id"]; save(); print("product", p["id"])
if "variant" not in ids:
    v = call("POST", "/variants", {"product_id": ids["product"], "title": "Accès à vie", "billing_type": "one_time", "currency": "eur",
                                    "initial_price": G.PRICE, "visibility": "visible", "release_method": "buy_now", "unlimited_stock": True})
    ids["variant"] = v["id"]; save(); print("variant", v["id"], v.get("formatted_price"))
if "experience" not in ids:
    e = call("POST", "/experiences", {"account_id": BIZ, "app_id": COURSES_APP, "name": G.COURSE_TITLE}); ids["experience"] = e["id"]; save(); print("exp", e["id"])
    call("POST", f"/experiences/{ids['experience']}/attach", {"product_id": ids["product"]}); print("attached")
if "course" not in ids:
    c = call("POST", "/courses", {"experience_id": ids["experience"], "title": G.COURSE_TITLE, "tagline": G.TAGLINE})
    ids["course"] = c["id"]; save(); print("course", c["id"])
ids.setdefault("chapters", {}); ids.setdefault("lessons", {})
for ci, (ct, lessons) in enumerate(G.CHAPTERS, 1):
    if ct not in ids["chapters"]:
        ch = call("POST", "/course_chapters", {"course_id": ids["course"], "title": ct}); ids["chapters"][ct] = ch["id"]; save()
    for li, (lt, content) in enumerate(lessons, 1):
        if lt in ids["lessons"]: continue
        l = call("POST", "/course_lessons", {"chapter_id": ids["chapters"][ct], "lesson_type": "text", "title": lt, "content": content})
        ids["lessons"][lt] = l["id"]; save(); print(" lesson", lt)
print("done", len(ids["lessons"]), "lessons")
