# Pixel Den: do the owner's SEO steps in Chrome

## Context
The owner asked me to use Claude in Chrome to do the remaining SEO steps:
- Google Business Profile
- Google Search Console
- `www` in Cloudflare

**Blocker, checked:**
- No Claude in Chrome tools exist in this session; ToolSearch for `claude-in-chrome` finds nothing.
- No computer is attached; `list_computer_folders` returns no folders.

This cloud session can't reach the owner's Chrome. Claude in Chrome runs in **their** browser with their Google and Cloudflare sign-ins, so it needs a session on their computer:
- the **Claude Desktop app**, or
- `claude remote-control` run in a terminal on their computer, which then shows up in the Claude Code app.

The Chrome extension must be installed and connected in either case.

## Once Chrome is reachable (in a session on their computer)
1. **Tabs:** call `tabs_context_mcp`, then open a new tab for this work. I don't touch their existing tabs.
2. **Cloudflare `www`:**
   - Go to dash.cloudflare.com, **Workers & Pages**, **flat-dust-a5cd**, **Settings**, **Domains & Routes**.
   - Add the custom domain `www.pixeldenplay.in`.
   - Add a **Redirect Rule** on the zone: `www.pixeldenplay.in/*` goes to `https://pixeldenplay.in/${1}`, as a 301.
   - Check: `curl -I https://www.pixeldenplay.in` returns a 301 to the bare domain.
3. **Google Search Console:**
   - Go to search.google.com/search-console and add a **Domain** property, `pixeldenplay.in`.
   - Copy the TXT record and add it in Cloudflare DNS.
   - Click Verify.
   - Submit `https://pixeldenplay.in/sitemap.xml`.
   - URL Inspection on `https://pixeldenplay.in/`, then **Request indexing**.
4. **Google Business Profile** (business.google.com):
   - Read the current profile first and report what differs from the site.
   - Then set:
     - website to `https://pixeldenplay.in`
     - hours to 12:00–21:00 every day
     - primary category to "Video game café", with "Gaming center" as an extra category if Google offers it
     - phone to the same number as the site
     - services and prices to the PS5 1/2/3 players at ₹50/80/100 per hour, GTA 6 (1 player) at ₹80, and the PC at ₹50
   - Copy the profile's **Maps share link** back to me.
   - Photos and reviews stay with the owner. I can't take photos, and asking for reviews is their job.
5. **Site follow-up** (back in the repo): point "Get directions" and the schema `sameAs` at the Maps link, then push to `main`.
6. **Validate:**
   - Run Google's Rich Results Test on `https://pixeldenplay.in`; the business details should parse with no errors.
   - Check the share preview, for example on opengraph.xyz.
   - Close the tabs I opened.

**Stop and ask** before anything that publishes changes to the public listing for the first time. Also stop if a site asks for a sign-in, a 2-step code or a payment, or a step fails twice.

## What the owner does now
Start a session on their computer (Desktop app, or `claude remote-control`) with Claude in Chrome connected, and say "continue the Pixel Den SEO steps". This plan file carries the steps.
