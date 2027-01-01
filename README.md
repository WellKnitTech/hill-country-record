# Hill Country Record

Eleventy 3.2 + Pagefind, Node 22, GitHub Pages. Multi-county Texas public-meeting record.

Build: `npm ci && npm run build` (validates `data/**/meetings/*.json` against `data-model.json`, then Eleventy, then Pagefind).

Data: only the piloted Kerr sample (t_5e721bbf sample + mytexasrecord-kerr t_00f47e4a pilot files under `data/kerr-county/pilot/`). No other real meeting data until the QA gate passes.

Scope: HCA 17 counties (t_fefe0169). Legal gates: t_9b890b49. Automation: t_5f99e36c.
