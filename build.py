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
SIB_SVG = '<svg class="sib-ico" viewBox="0 0 140 96" aria-hidden="true"><path d="M72 26C63 19 62 10 67.5 9c2.5-.4 4 1.5 4.5 3 .5-1.5 2-3.4 4.5-3C82 10 81 19 72 26z" fill="#FF4F9A"/><path d="M16 96c0-26 12-34 28-34s28 8 28 34z" fill="#3D5BD9"/><circle cx="44" cy="80" r="5" fill="#FFC93C"/><rect x="39" y="52" width="10" height="12" rx="3" fill="#E8A877"/><circle cx="23" cy="38" r="5" fill="#E8A877"/><circle cx="65" cy="38" r="5" fill="#E8A877"/><circle cx="44" cy="36" r="21" fill="#F2B98B"/><path d="M23 33c-1-15 9-21 21-21 13 0 22 7 21 21-5-6-11-9-19-8-8-3-16 0-23 8z" fill="#4A2C1A"/><path d="M42 13c2-7 8-8 11-5-4 1-6 3-7 6z" fill="#4A2C1A"/><circle cx="37" cy="39" r="2.6" fill="#14203A"/><circle cx="51" cy="39" r="2.6" fill="#14203A"/><path d="M37 46q7 6 14 0" fill="none" stroke="#14203A" stroke-width="2.6" stroke-linecap="round"/><circle cx="31" cy="45" r="3.2" fill="#FF8A7A" opacity=".55"/><circle cx="57" cy="45" r="3.2" fill="#FF8A7A" opacity=".55"/><circle cx="80" cy="42" r="8" fill="#6B3A1F"/><circle cx="120" cy="42" r="8" fill="#6B3A1F"/><path d="M76 96c0-22 10-30 24-30s24 8 24 30z" fill="#FF6B5B"/><circle cx="100" cy="84" r="4" fill="#FFE08A"/><rect x="95" y="58" width="10" height="10" rx="3" fill="#E8A877"/><circle cx="100" cy="44" r="18" fill="#F2B98B"/><path d="M82 43c-1-13 7-19 18-19s19 6 18 19c-4-7-10-10-18-9-7-1-14 2-18 9z" fill="#6B3A1F"/><circle cx="85" cy="37" r="3" fill="#FFC93C"/><circle cx="115" cy="37" r="3" fill="#FFC93C"/><circle cx="94" cy="46" r="2.4" fill="#14203A"/><circle cx="106" cy="46" r="2.4" fill="#14203A"/><path d="M94 52q6 5 12 0" fill="none" stroke="#14203A" stroke-width="2.4" stroke-linecap="round"/><circle cx="89" cy="51" r="3" fill="#FF8A7A" opacity=".55"/><circle cx="111" cy="51" r="3" fill="#FF8A7A" opacity=".55"/></svg>'
def sibling_card(cls, code, pct):
    """Sibling discount card (Povilas, 2026-12-14): brother + sister icons, siblings10 copy button with a heart burst.
    cls: sc-inline (in the hero text). CSS + JS come once per page from SIBLING_KIT (template placeholder {{SIBLING_KIT}} before </body>)."""
    heart = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21C4 15 2 10.5 4.2 7.2 6 4.6 9.8 4.8 12 7.6c2.2-2.8 6-3 7.8-.4C22 10.5 20 15 12 21z" fill="#fff"/></svg>'
    return ('<div class="sib-card %s">%s<div class="sib-txt"><span class="sib-lab">Sibling discount</span><b>Brothers and sisters save %s%%</b>'
            '<p>The second and third child get %s%% off, in any of our clubs. Use code <span class="sib-pill">%s</span> at checkout.</p>'
            '<button type="button" class="sib-btn" data-code="%s" data-cta="sib-%s">%s<span class="sib-btn-t">Copy code <code>%s</code></span></button></div></div>'
            ) % (cls, SIB_SVG, pct, pct, code, code, cls[3:], heart, code)
SIBLING_KIT = r"""<style>/* sibling discount card (shared, build.py) */
.sib-card{position:relative;display:flex;align-items:center;gap:16px;width:100%%;max-width:580px;margin:18px 0 0;background:linear-gradient(135deg,#FFF6DC,#FFE4EF);color:#14203A;border-radius:20px;padding:16px 18px;box-shadow:0 14px 30px rgba(10,20,70,.3);text-align:left}
.sib-ico{flex:none;width:112px;height:auto}
.sib-txt{min-width:0}
.sib-lab{display:block;font-size:13px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:#D6336C}
.sib-txt b{display:block;font:700 20px/1.2 'Poppins',sans-serif;margin-top:2px;color:#14203A}
.sib-txt p{margin:6px 0 0;font-size:15px;line-height:1.45;color:#4B5672;max-width:none}
.sib-pill{font:700 .95em ui-monospace,Menlo,Consolas,monospace;background:#FFC93C;color:#14203A;padding:1px 8px;border-radius:6px}
.sib-btn{position:relative;overflow:hidden;margin-top:12px;display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:10px 20px;border:0;border-radius:999px;background:linear-gradient(100deg,#FF6B5B 0%%,#FF4F9A 50%%,#7B35B8 100%%);background-size:200%% 100%%;color:#fff;font:700 16px/1.1 'Poppins',sans-serif;cursor:pointer;box-shadow:0 5px 0 #A3236A,0 12px 24px rgba(255,79,154,.38);transition:transform .15s,box-shadow .15s,background-position .5s}
.sib-btn:hover{transform:translateY(-2px);background-position:100%% 0}
.sib-btn:active{transform:translateY(3px);box-shadow:0 2px 0 #A3236A,0 6px 14px rgba(255,79,154,.3)}
.sib-btn svg{flex:none;width:19px;height:19px;animation:sibbeat 1.6s ease-in-out infinite}
.sib-btn code{font:700 15.5px ui-monospace,Menlo,Consolas,monospace;background:rgba(255,255,255,.24);color:#fff;padding:3px 8px;border-radius:7px;margin-left:2px}
.sib-btn::after{content:"";position:absolute;top:0;left:-60%%;width:40%%;height:100%%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.55),transparent);transform:skewX(-20deg);animation:sibshine 3.4s ease-in-out infinite}
@keyframes sibshine{0%%,62%%{left:-60%%}100%%{left:130%%}}
@keyframes sibbeat{0%%,100%%{transform:scale(1)}15%%{transform:scale(1.22)}30%%{transform:scale(1)}45%%{transform:scale(1.14)}}
.sib-heart{position:absolute;pointer-events:none;z-index:5;color:#FF4F9A;font-size:20px;line-height:1;animation:sibpop .95s ease-out forwards}
@keyframes sibpop{from{opacity:1;transform:translate(0,0) scale(.5)}to{opacity:0;transform:translate(var(--x),var(--y)) scale(1.25)}}
.sib-kids{margin:8px 0 0;font-size:14.5px;line-height:1.4;color:#B4235F;font-weight:600}
@media (prefers-reduced-motion:reduce){.sib-btn::after,.sib-btn svg{animation:none}}
@media (max-width:420px){.sib-card{flex-direction:column;align-items:flex-start;gap:10px}.sib-ico{width:96px}}
</style>
<script>(function(){var RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
function tr(id){try{if(window.bt)window.bt('cta',{id:id})}catch(e){}}
document.querySelectorAll('.sib-btn').forEach(function(b){var t=b.querySelector('.sib-btn-t'),orig=t.innerHTML,code=b.getAttribute('data-code');
 b.addEventListener('click',function(){function done(){t.textContent='Copied ✓ Paste it at checkout';setTimeout(function(){t.innerHTML=orig},2200)}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(code).then(done,done)}else{done()}
  if(RM)return;var host=b.offsetParent||b.parentNode,x=b.offsetLeft+b.offsetWidth/2,y=b.offsetTop+b.offsetHeight/2;
  for(var i=0;i<8;i++){var h=document.createElement('span');h.className='sib-heart';h.textContent='\u2665';var a=Math.PI*2*i/8+Math.random()*.5,d=46+Math.random()*30;
   h.style.left=(x-8)+'px';h.style.top=(y-10)+'px';h.style.setProperty('--x',Math.round(Math.cos(a)*d)+'px');h.style.setProperty('--y',Math.round(Math.sin(a)*d-18)+'px');if(i%%3===1)h.style.color='#FFC93C';
   host.appendChild(h);setTimeout(function(n){return function(){n.remove()}}(h),1000)}})});
var k=document.getElementById('f-kids');if(k){var n=document.createElement('p');n.className='sib-kids';n.hidden=true;
 n.textContent='Second or third child? Use code %(code)s at checkout: %(pct)s%% off for each of them.';k.parentNode.appendChild(n);
 k.addEventListener('change',function(){var m=parseInt(k.value,10)||1;n.hidden=m<2;if(m>=2)tr('sib-kids')})}})();</script>"""
def loc_media(v, sv):
    """"Where we meet" picture. With "_street_view" in schools.json: the school's picture plus a button that loads Google Street View in place (nothing from Google loads before the tap)."""
    if not sv:
        return '<figure><img src="../assets/%s" alt="%s" width="1200" height="801" loading="lazy"></figure>' % (v["LOC_PHOTO"], v["LOC_PHOTO_ALT"])
    src = "https://www.google.com/maps?layer=c&amp;cbll=%s&amp;cbp=12,%s,0,0,0&amp;output=svembed" % (sv["ll"], sv["heading"])
    return ('<figure class="sv"><div class="sv-frame"><img src="../assets/%s" alt="%s" width="890" height="1088" loading="lazy">'
            '<button type="button" class="sv-btn" data-cta="street-view" data-src="%s" data-title="Google Street View of %s"><span aria-hidden="true">▶</span> See the real building</button></div>'
            '<figcaption>%sThe button opens Google Street View here: drag to look around.</figcaption></figure>'
            ) % (v["LOC_PHOTO"], v["LOC_PHOTO_ALT"], src, v["SCHOOL"], sv.get("note", "Drawing published by the school. "))
NO_CLASS_ICO = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="3" y="6" width="26" height="23" rx="5" fill="#fff"/><path d="M3 11a5 5 0 0 1 5-5h16a5 5 0 0 1 5 5v3H3z" fill="#FF6B5B"/><path d="M10 3v6M22 3v6" stroke="#FFC93C" stroke-width="3" stroke-linecap="round"/><path d="M12 18l8 8M20 18l-8 8" stroke="#14203A" stroke-width="2.6" stroke-linecap="round"/></svg>'
def no_class(days, span, weeks):
    """Holidays inside the term (Povilas, 2026-12-16): "_no_class" + "_term_span" in schools.json. Hero strip, "Where we meet" line, registration card line. Empty for a page without them."""
    if not days:
        return "", "", ""
    txt = days.replace(" and ", " or ")
    return ('\n        <p class="no-class">%s<span><b>%s classes, %s.</b> No class on %s (holidays).</span></p>' % (NO_CLASS_ICO, weeks, span, txt),
            ', %s. <b>No class</b> on %s (holidays)' % (span, txt),
            '<span class="dl soft-l">%s classes, %s. No class on %s (holidays).</span>' % (weeks, span, txt))
def eb_timer(end, deadline):
    """Early-bird countdown inside the price card (same look as the LWC one). After EB_END the page switches to the regular price by itself."""
    u = lambda k, l: '<span class="ebt-u%s"><b data-u="%s">0</b><small>%s</small></span>' % (" ebt-s" if k == "s" else "", k, l)
    return ('<div class="eb-timer" data-end="%s"><p class="ebt-lab"><span class="ebt-dot" aria-hidden="true"></span>Early-bird price ends in</p><div class="ebt-row" aria-hidden="true">%s</div>'
            '<p class="ebt-when">%s, 11:59 PM Central Time</p></div>') % (end, u("d", "days") + u("h", "hours") + u("m", "min") + u("s", "sec"), deadline)
def club_finder(v, opts):
    """Grade picker: tap a grade, see which club fits, register from there.
    "_finder": true = both clubs share DAY + TIME · "_finder": {"robotics", "craft", "both"} = own day and time per club + the line for a grade that fits both (Laidlaw)."""
    opts = opts if isinstance(opts, dict) else {}
    top, low = int(v["ROBOTICS_MAX_GRADE"]), int(v["CRAFT_MIN_GRADE"])
    grades = [int(g) for g in re.findall(r"<option>Grade (\d)</option>", v["GRADE_OPTIONS"])]
    chips = "".join('<button type="button" class="cf-g" aria-pressed="false" data-g="%d" data-cta="finder-grade-%d">%d</button>' % (g, g, g) for g in grades)
    card = lambda club, img, name, lo, hi, href, when: (
        '<div class="cf-card" data-lo="%d" data-hi="%d" data-name="%s"><img src="../assets/%s" alt="" width="48" height="48"><div><b>%s</b><small>Grades %d to %d · %s</small><span class="cf-fit" aria-hidden="true"></span></div>'
        '<a class="btn" href="%s?src=page-finder" data-club="%s" data-cta="finder-%s">Register<span class="ph-sr"> for %s</span></a></div>') % (lo, hi, name, img, name, lo, hi, when, href, club, club, name)
    return ('\n  <div class="cf" id="finder"%s><h3>Which club fits your child?</h3><p class="cf-q" id="cf-q">Tap your child\'s grade this school year.</p>'
            '<div class="cf-gs" role="group" aria-labelledby="cf-q"><span class="cf-l" aria-hidden="true">Grade</span>%s</div><p class="cf-msg" aria-live="polite"></p><div class="cf-cards">%s%s</div></div>') % (
            ' data-both="%s"' % _h.escape(opts["both"]) if opts.get("both") else "", chips, card("robotics", "fl-robot_14.png", "Robotics", grades[0], top, v["ROBOTICS_HREF"], opts.get("robotics", v["_short_when"])),
            card("craft", "fl-craft1.png", "World Crafters", low, grades[-1], v["CRAFT_HREF"], opts.get("craft", v["_short_when"])))
EXTRA_KIT = (pathlib.Path(__file__).parent / "kit-interactive.html")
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
    sv, finder = v.pop("_street_view", None), v.pop("_finder", False)
    off, span = v.pop("_no_class", ""), v.pop("_term_span", "")
    if "{{NO_CLASS_HERO}}" in tpl:
        v["NO_CLASS_HERO"], v["NO_CLASS_WHERE"], v["NO_CLASS_REG"] = no_class(off, span, v["WEEKS"])
    if "{{LOC_MEDIA}}" in tpl:  # interactive blocks of template-daystar.html; empty for a page that does not ask for them
        v["LOC_MEDIA"] = loc_media(v, sv)
        v["EB_TIMER"] = eb_timer(v["EB_END"], v["DEADLINE"]) if v.get("EB_END") else ""
        v["CLUB_FINDER"] = club_finder({**v, "_short_when": v["DAY"] + "s, " + v["TIME"]}, finder) if finder else ""
        v["EXTRA_KIT"] = "\n" + EXTRA_KIT.read_text(encoding="utf-8").replace("{{FULL}}", v["PRICE_FULL"]).replace("{{CLASS}}", v["PRICE_CLASS"]).replace("{{WEEKS}}", v["WEEKS"]).replace("{{DEADLINE}}", v["DEADLINE"]).rstrip("\n") if (sv or finder or v.get("EB_END")) else ""
        v["FORM_FINE"] = v["FORM_FINE"].replace("{{WEEKS}}", v["WEEKS"])
    if "{{SIBLING_CARD_INLINE}}" in tpl:  # sibling discount (shared card + kit)
        v["SIBLING_CARD_INLINE"] = sibling_card("sc-inline", v["SIB_CODE"], v["SIB_PCT"])
        v["SIBLING_KIT"] = SIBLING_KIT % {"code": v["SIB_CODE"], "pct": v["SIB_PCT"]}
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
