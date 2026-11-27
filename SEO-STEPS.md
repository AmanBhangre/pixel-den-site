# Pixel Den SEO: your steps, by hand (about 30 minutes)

## Context
The owner asked for the steps to do the remaining SEO work themselves, because Claude in Chrome can't reach their browser from this cloud session. The site side is already live: business details for Google, the share card, `sitemap.xml`, `robots.txt` and the icons. These steps cover the parts only the owner can do. Do them in this order.

---

## 1. Cloudflare: make www.pixeldenplay.in work (5 min)
1. Log in at https://dash.cloudflare.com, then go to **Workers & Pages** and open **flat-dust-a5cd**.
2. Go to **Settings**, then **Domains & Routes**, and click **+ Add**, then **Custom domain**.
3. Type `www.pixeldenplay.in` and click **Add domain**. Wait until it says **Active**, usually 1–5 minutes.
4. Go back to the **pixeldenplay.in** site (the domain, not the Worker). Open **Rules**, then **Redirect Rules**, and click **Create rule**.
   - Name: `www to main`
   - When incoming requests match: **Custom filter expression**, Field **Hostname**, **equals**, `www.pixeldenplay.in`
   - Then: **Dynamic**, expression `concat("https://pixeldenplay.in", http.request.uri.path)`, status **301**, and tick **Preserve query string**.
   - Click **Deploy**.
5. Test: open `www.pixeldenplay.in` on your phone. It should land on `pixeldenplay.in`.

## 2. Google Search Console: tell Google the site exists (10 min)
1. Go to https://search.google.com/search-console and sign in with the Google account that owns the Business Profile.
2. Click **Add property**, choose **Domain** (the left box), type `pixeldenplay.in`, and click **Continue**.
3. Google shows a **TXT record** like `google-site-verification=abc123…`. Click **Copy**. Don't close this tab.
4. In a new tab, open Cloudflare, then **pixeldenplay.in**, then **DNS**, then **Records**, and click **Add record**.
   - Type **TXT**, Name `@`, Content: paste the copied value, TTL Auto. Click **Save**.
5. Back in Search Console, click **Verify**. If it fails, wait 10 minutes and click Verify again.
6. In the left menu, open **Sitemaps**, type `sitemap.xml` (the box already shows `https://pixeldenplay.in/`), and click **Submit**. The status should become **Success**.
7. In the top search bar (**URL Inspection**), paste `https://pixeldenplay.in/`, press Enter, then click **Request indexing**.
8. Optional: at https://www.bing.com/webmasters, choose **Import from Google Search Console**. That covers Bing in one click.

Google takes a few days to a couple of weeks to show the site. That's normal.

## 3. Google Business Profile: the most important step (15 min)
Search **"Pixel Den Mandla"** on Google while signed in, or open https://business.google.com. Your profile's edit panel appears at the top. Click **Edit profile** and set the following:

| Field | Set to |
|---|---|
| Business name | `Pixel Den` (no extra words; Google penalises keyword stuffing) |
| Primary category | **Video game café**. If you can't find it, use **Gaming center**. |
| Additional category | **Gaming center** or **Video arcade**, whichever exists |
| Description | `Air-conditioned PS5 and PC gaming zone in Mandla. Three PS5 stations and an RTX gaming PC at Bineka Tiraha, Dindori Road. Hourly slots from ₹50, GTA 6 at ₹80 an hour. Book on WhatsApp.` |
| Phone | `083053 65470`, the same number as the website |
| Website | `https://pixeldenplay.in` |
| Hours | Every day **12:00 PM – 9:00 PM** |
| Address / map pin | Bineka Tiraha, Dindori Road, Mandla. Drag the pin exactly onto the shop. |

Then:
1. **Products/Services:** add each with its price:
   - PS5, 1 player, ₹50/hr
   - PS5, 2 players, ₹80/hr
   - PS5, 3 players, ₹100/hr
   - GTA 6 on PS5 (1 player), ₹80/hr
   - RTX gaming PC, ₹50/hr
2. **Photos:** add 10 or more real ones: the front of the shop with the signboard, the inside, each PS5 station, the PC, people playing (with their permission), and the logo. Real photos help ranking a lot.
3. **Booking link** (under **Bookings** or **Contact**), if offered: `https://pixeldenplay.in/#book`.
4. **Reviews**, the biggest ranking factor for local search:
   - On the profile, tap **Ask for reviews** and copy the link.
   - Send it on WhatsApp to regular customers. You could also put it on a small QR card at the counter.
   - Reply to every review, good or bad, within a day or two.
5. **Posts:** every week or two, add a short post (a new game, an offer, a tournament). It keeps the profile active.
6. **Send me the Maps link:** on the profile, tap **Share**, then **Copy link**, and paste it in this chat. I'll point the site's "Get directions" button and its Google details at it.

## 4. Check it worked
- **Rich Results Test:** https://search.google.com/test/rich-results, paste `https://pixeldenplay.in`. It should find a **Local business** item with no errors.
- **WhatsApp:** send `https://pixeldenplay.in` to yourself. A preview card should appear with the photo and "PS5 & PC gaming in Mandla".
- **After 1–2 weeks:** search "gaming zone Mandla" and "Pixel Den Mandla" on Google and Maps.

## What I do after you send the Maps link
- Update the "Get directions" button and add the link to the site's business details (`sameAs`).
- Push to `main` (it auto-deploys), then re-run the Rich Results check.
