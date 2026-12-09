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
for slug, school in cfg.items():
    if not re.fullmatch(r"[a-z0-9-]{2,60}", slug):
        sys.exit("bad slug: %s" % slug)
    v = {**defaults, **school, "SLUG": slug}
    # optional per-entry keys: _template (draft layouts), _form_school (a preview that saves under the real school)
    tpl = (root / v.pop("_template", "template.html")).read_text(encoding="utf-8")
    v["FORM_SCHOOL"] = v.pop("_form_school", slug)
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
