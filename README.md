# Pixel Den site

Source and built files for https://pixeldenplay.in (public site) and https://pixeldenplay.in/admin (Den Control).

- `src/pixel-den.html`: the master page.
- `build_site.py`: turns the master page into `public/index.html` and `public/admin.html`. Run it with `python3 build_site.py src/pixel-den.html public`.
- `public/`: what gets deployed. The built HTML is committed, so the deploy needs no build step.
- `wrangler.jsonc`: Cloudflare Workers Builds deploys `public/` to the Worker `flat-dust-a5cd` on every push to `main`. Check a deploy under the Worker's **Deployments** tab.
- `GUIDE.md`: running the site and managing owner logins.
