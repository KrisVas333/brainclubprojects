# brainclubprojects.com

One landing page per partner school, built from `template.html` + `schools.json` by `build.py`.

- Add a school: copy the `divine-providence` block in `schools.json`, add the school's white logo to `assets/`, run `python3 build.py`, commit, push. The page appears at `brainclubprojects.com/<slug>/`.
- Sign-ups go to the Supabase edge function `bc-waitlist` (table `bc_school_waitlist`) and are emailed to Kris and Paul.
- Every page carries the consent banner, Microsoft Clarity (after consent) and the `?src=` event tracker.
Editable through Slack Neuron by Povilas since 2026-12-09.
- Partner-schools map (bottom of every page): edit `partners.json` (name, area, lat/lon, logo in `assets/partners/`), run `python3 build.py`. The page's own school is starred automatically when its slug matches. Map = Leaflet (`assets/vendor/`) + OpenStreetMap tiles.
- Registration version (v2, 2026-12-10, requested by Povilas): `template-register.html` = no waiting list; Register buttons, a schedule card (day and time, programs, price) and the short form that opens under it. A school uses it with `"_template": "template-register.html"` in `schools.json` (first: `laidlaw`). Fill `WHEN` (e.g. `Mondays, 3:00 to 4:00 PM`), `DEADLINE`, and `REGISTER_URL` if registration runs elsewhere (then Register links there; empty = the form, saved through `bc-waitlist`). It is a copy of `template.html`: a change to shared sections must be made in both files.

Push check from the Mac bot, 2026-12-10.
- Lithuanian World Center, Lemont (2026-12-11, requested by Povilas): `lithuanianworldcenter` uses `template-lwc.html` (a community center, not a school: 3 clubs incl. VR Explorers, 5 groups with a grade picker, early-bird code checker `PROMO_CODE`). Group days and times live in that template; price, code and deadline in `schools.json`. `partners.json` entries with `"self_only": true` show on their own page's map only.
- Tracked links (2026-12-11, Povilas): `"_go"` in a school's `schools.json` block builds `<slug>/<key>/` from `template-go.html`. The page counts the visit in Umami ("BrAIn artefaktai": page path + `?src=`, plus a `cta` event `go-<key>` with `src`) and forwards to `to` within 1.5 s. Laidlaw: `/laidlaw/robotics/` and `/laidlaw/world-crafters/` → ExoClass groups. Page buttons use `?src=page-top` / `?src=page-register`; the school email uses `?src=school-email`.
- Daystar Academy (2026-12-14, Povilas): `daystaracademy` uses `template-daystar.html` = `template-register.html` + the LWC price card and Location card in the hero + a "Where we meet" block with the school photo (`LOC_*` keys in `schools.json`). `CRAFT_MIN_GRADE` greys World Crafters out for younger grades. Register opens the on-page form (no ExoClass groups for the new term yet); each sign-up is saved via `bc-waitlist` and also sent to the FormSubmit inbox. In `partners.json`, `"page"` stars a map pin whose slug differs from the page slug (`daystar` → `daystaracademy`).
