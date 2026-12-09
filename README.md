# brainclubprojects.com

One landing page per partner school, built from `template.html` + `schools.json` by `build.py`.

- Add a school: copy the `divine-providence` block in `schools.json`, add the school's white logo to `assets/`, run `python3 build.py`, commit, push. The page appears at `brainclubprojects.com/<slug>/`.
- Sign-ups go to the Supabase edge function `bc-waitlist` (table `bc_school_waitlist`) and are emailed to Kris and Paul.
- Every page carries the consent banner, Microsoft Clarity (after consent) and the `?src=` event tracker.
Editable through Slack Neuron by Povilas since 2026-12-09.
- Partner-schools map (bottom of every page): edit `partners.json` (name, area, lat/lon, logo in `assets/partners/`), run `python3 build.py`. The page's own school is starred automatically when its slug matches. Map = Leaflet (`assets/vendor/`) + OpenStreetMap tiles.
