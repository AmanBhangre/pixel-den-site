# Pixel Den: running the site

## What's online
- **Public site:** https://pixeldenplay.in. Customers see prices (including GTA 6) and the live slot board, and book on WhatsApp.
- **Owner admin:** https://pixeldenplay.in/admin. Den Control, opened with an owner email and password.
- **Hosting:** Cloudflare Worker **flat-dust-a5cd** (static files) with the domain pixeldenplay.in attached.
- **Data:** Supabase project **pixel-den** (Mumbai). Customers can only see which hours are taken, never names or phone numbers.

## Updating the site
1. Unzip `pixel-den-site.zip`. You get a folder named `pixel-den-site`.
2. In Cloudflare, go to **Workers & Pages**, open **flat-dust-a5cd**, and upload the contents of the `pixel-den-site` folder as a new version. Then deploy it.
3. Open https://pixeldenplay.in in a private window to check it.

## Owner logins (developers only)
The admin page has **login only**. There's no sign-up and no "forgot password", and Supabase never sends emails. Only these emails can ever have an account:
- omhunka@gmail.com
- amanbhangre511@gmail.com

### Give an owner access, or a new password
1. Open the Supabase dashboard, go to project **pixel-den**, then **SQL Editor**.
2. Run the following, with the owner's email:
   ```sql
   select public.dev_password_link('omhunka@gmail.com');
   ```
3. It returns a link like `https://pixeldenplay.in/admin#setpw-…`. Send it privately to that owner, for example on WhatsApp.
4. The owner opens the link, chooses a password, and logs in. The developers never see the password.

How the link behaves:
- It works **once** and expires after **24 hours**.
- Making a new link cancels any older unused one.
- Setting a password logs that account out on every device.

If the account doesn't exist yet, the same command creates it.

### Remove an owner
Run this in the SQL Editor:
```sql
select public.dev_remove_owner('email@example.com');
```
It deletes the account and takes the email off the allowed list. To add a brand-new owner email later, ask for the allowed list to be changed.

## Everyday notes
- **Logged out after 12 hours:** the admin logs out automatically 12 hours after login. **Log out** at the top does it straight away.
- **Free plan sleeps if unused:** Supabase's free plan pauses a project after about a week with no activity. Normal daily use keeps it awake. If it ever pauses, open the Supabase dashboard and click **Restore**.
- **www:** `www.pixeldenplay.in` isn't set up yet. Customers should use `pixeldenplay.in`.
- **UPI:** bills use the UPI ID **8305365470@ibl** and show the owner's PhonePe QR.
- **Prices** are built into the pages:

  | Players | Normal games, per hour | GTA 6, per hour |
  |---|---|---|
  | 1 | ₹50 | ₹80 |
  | 2 | ₹80 | ₹130 |
  | 3 | ₹100 | ₹160 |

  PC: ₹50 per hour. To change any price, ask for a rebuild and upload the new folder.
