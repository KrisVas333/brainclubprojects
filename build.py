#!/usr/bin/env python3
"""Builds one landing page per school: template.html + schools.json -> <slug>/index.html.

Add a school: add a block to schools.json (copy "divine-providence"), put its white logo in
assets/, add the slug to SCHOOLS in the edge function bc-waitlist (for a readable email subject),
run `python3 build.py`, commit, push. Fails loudly if a {{PLACEHOLDER}} is left unfilled.
"""
import json, pathlib, re, sys

root = pathlib.Path(__file__).parent
cfg = json.loads((root / "schools.json").read_text(encoding="utf-8"))
defaults = cfg.pop("_defaults")

import html as _h
_pf = root / "partners.json"
PARTNERS = json.loads(_pf.read_text(encoding="utf-8")) if _pf.exists() else []

def partner_blocks(slug):
    """Partner-schools map: this page's school first with a star, the others numbered."""
    rows, data, n = [], [], 0
    # "self_only": a place shown only on its own page (e.g. a community center, not a partner school)
    own = lambda p: p["slug"] == slug or p.get("page") == slug  # "page": the page slug, when it differs from the map slug
    for p in sorted([p for p in PARTNERS if not p.get("self_only") or own(p)], key=lambda p: not own(p)):
        me = own(p)
        if me:
            badge = "★"
        else:
            n += 1
            badge = str(n)
        tone = p.get("tone", "dark") + (" crest" if p.get("crest") else "")
        logo = "../assets/" + p["logo"] if p.get("logo") else ""
        sub = p["area"] + (" · " + p.get("me_label", "your school") if me else "")
        rows.append('<li%s><button type="button" aria-pressed="false" data-cta="map-%s"><span class="sm-logo %s">%s</span>'
                    '<span class="sm-txt"><b>%s</b><small>%s</small></span><span class="sm-n" aria-hidden="true">%s</span></button></li>'
                    % (' class="me"' if me else "", p["slug"], tone,
                       '<img src="%s" alt="" loading="lazy">' % logo if logo else "", _h.escape(p["name"]), _h.escape(sub), badge))
        data.append({"slug": p["slug"], "name": p["name"], "area": p["area"], "lat": p["lat"], "lon": p["lon"],
                     "logo": logo, "tone": tone, "badge": badge, "me": me})
    return "\n      ".join(rows), json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
def location_card(slug, cls, label=None):
    """Location card (Povilas, 2026-12-14): name + street address from partners.json, opens Google Maps directions.
    cls: lh-inline (in the hero text) · lh-copy / lh-side (LWC: phone / desktop copy under the price card)."""
    import urllib.parse
    p = next((p for p in PARTNERS if p["slug"] == slug), None)
    if not p or not p.get("address"):
        sys.exit("%s: partners.json needs an entry with \"address\" for the location card" % slug)
    name = label or p["name"]
    dest = urllib.parse.quote_plus(p["name"] + ", " + p["address"])
    return ('<a class="loc-hero %s" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s" target="_blank" rel="noopener" data-cta="hero-location-%s">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7z" fill="#FFC93C"/><circle cx="12" cy="9" r="2.8" fill="#3B3FC0"/></svg>'
            '<span class="lh-txt"><span class="lh-lab">Location</span><b>%s</b><small>%s</small></span>'
            '<span class="lh-go">Directions</span></a>') % (cls, dest, cls[3:], _h.escape(name), _h.escape(p["address"]))
for slug, school in cfg.items():
    if not re.fullmatch(r"[a-z0-9-]{2,60}", slug):
        sys.exit("bad slug: %s" % slug)
    go = school.pop("_go", {})  # tracked links: <slug>/<key>/ counts a click (Umami) then forwards to "to"
    gtpl = (root / "template-go.html").read_text(encoding="utf-8") if go else ""
    for key, g in go.items():
        page = gtpl.replace("{{TO}}", g["to"]).replace("{{LABEL}}", g["label"]).replace("{{ID}}", key).replace("{{SLUG}}", slug)
        (root / slug / key).mkdir(parents=True, exist_ok=True)
        (root / slug / key / "index.html").write_text(page, encoding="utf-8")
        print("built %s/%s/ -> %s" % (slug, key, g["to"][:60]))
    v = {**defaults, **school, "SLUG": slug}
    v["PARTNER_LIST"], v["PARTNER_DATA"] = partner_blocks(slug)
    # optional per-entry keys: _template (draft layouts), _form_school (a preview that saves under the real school)
    tpl = (root / v.pop("_template", "template.html")).read_text(encoding="utf-8")
    lab = v.pop("LOCATION_LABEL", None)
    for c in ("inline", "copy", "side"):  # only templates that use the shared card need an address
        if "{{LOCATION_CARD_%s}}" % c.upper() in tpl:
            v["LOCATION_CARD_" + c.upper()] = location_card(slug, "lh-" + c, lab)
    logo = v.pop("SCHOOL_LOGO_FILE", "")
    v["SCHOOL_LOGO"] = ('<span class="with" aria-hidden="true"></span><img class="sch" src="../assets/%s" alt="%s" width="%s" height="%s">'
                        % (logo, v["SCHOOL"], v.pop("SCHOOL_LOGO_W", ""), v.pop("SCHOOL_LOGO_H", ""))) if logo else ""
    html = tpl
    for k, val in v.items():
        html = html.replace("{{%s}}" % k, val)
    left = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", html)))
    if left:
        sys.exit("%s: unfilled %s" % (slug, left))
    out = root / slug
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    print("built %s/index.html" % slug)
