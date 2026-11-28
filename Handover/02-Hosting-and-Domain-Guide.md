# Hosting & domain guide for Biomerck Pharma

The website is a **static site**: plain files (HTML, CSS, JS, images) in the `site` folder.
No database and no WordPress. So it can be hosted **almost anywhere**, cheaply and securely.

> **One rule for every host:** the site must sit at the **root of the domain**
> (e.g. `biomerckpharma.com/`, not `example.com/biomerck/`), because the 404 page uses root links.

---

## Part A: Buying a domain

### Where to buy
| Registrar | Good for | Notes |
|---|---|---|
| **Namecheap** (namecheap.com) | Best all-rounder | Cheap, free WHOIS privacy, simple DNS screen |
| **Cloudflare Registrar** (cloudflare.com) | Lowest renewal prices | Sells at cost; needs a free Cloudflare account |
| **Porkbun** (porkbun.com) | Cheap and simple | Free privacy and SSL |
| **GoDaddy** (godaddy.com) | If the client already uses GoDaddy | Cheap first year, **higher renewal**; it pushes add-ons, so skip them |
| **Hostinger** (hostinger.com) | If hosting on Hostinger | Many hosting plans include a **free domain for the first year** |
| **Vercel** (Settings → Domains → Buy) | Staying on Vercel | Connects automatically, no DNS work |
| **PKNIC** (pknic.net.pk) or a Pakistani reseller | **.pk / .com.pk** domains | A local address can build trust in Pakistan |

### Tips
- `.com` usually costs about **$10–15 a year**. Always check the **renewal** price, not only the first-year price.
- Turn on **auto-renew** and keep the login safe. If a domain expires, the website and email stop working.
- Don't buy extras (website builder, "SEO", "SSL" packs). Hosting includes free SSL.
- Register it in the **client's name or company account** if it's their business.
- ⚠️ **Name check:** "Merck" is a famous pharma trademark. Before a real company uses
  "Biomerck", they should have a trademark lawyer confirm the name is safe to use.

---

## Part B: Choosing where to host

| Option | Cost | Updates | Best when |
|---|---|---|---|
| **1. Vercel** (current) | Free (Hobby) for demos; **Pro about $20/month** for business use | **Automatic** on every push | You want me to keep updating it fast |
| **2. Hostinger** | About $3–10/month (often includes domain + email) | Upload a ZIP for each update | The client wants everything (domain, hosting, email) in one cheap place |
| **3. GoDaddy** (cPanel Web Hosting) | About $6–12/month | Upload a ZIP for each update | The client already has GoDaddy |
| **4. Netlify or Cloudflare Pages** | Free plans allow business use | Automatic from GitHub | A free host for a real business site |

**My recommendation:**
- **While it's a demo:** stay on Vercel (free).
- **For the real client:** either **Vercel Pro** (easiest updates), or **Hostinger** if they want hosting, domain and **business email** together.
- ⚠️ Vercel's free Hobby plan is for **personal, non-commercial** use only. A real pharma company site needs Pro, or another host.

---

## Part C: Connecting a domain to Vercel (keeps automatic updates)
1. vercel.com → project **biomerck-pharma-site** → **Settings → Domains**.
2. **Add** `biomerckpharma.com` (example). Choose the option to add `www` and redirect it to the main domain.
3. Vercel shows the DNS records to add. Usually:

   | Type | Name/Host | Value |
   |---|---|---|
   | A | `@` | the IP Vercel shows (e.g. `76.76.21.21`) |
   | CNAME | `www` | the value Vercel shows (e.g. `cname.vercel-dns.com`) |

   **Always copy the exact values from the Vercel screen.**
4. Add those records at the registrar's **DNS** screen:
   - **GoDaddy:** My Products → Domain → **DNS** → edit the `@` A record and the `www` CNAME
   - **Namecheap:** Domain List → Manage → **Advanced DNS**. Delete the parking records first.
   - **Hostinger:** hPanel → Domains → **DNS / Nameservers**
   - **Cloudflare:** DNS → Records. Set the cloud to **grey (DNS only)**.
5. Wait 5–60 minutes, until Vercel shows **Valid Configuration**. SSL (https) is added automatically.
6. Tell Claude the new domain. I'll update `SITE_URL` in `build.py` (Google and share links) and push.

⚠️ Don't touch existing **MX/TXT** records. Those run the domain's email.

## Part D: GitHub Pages (possible, not recommended here)
GitHub Pages is free, but:
- on a free account the repository must be **public**
- GitHub's terms don't allow using Pages to run an online business
- our site is in a `site` subfolder, so it needs a small automation (GitHub Action)

If you still want it, ask Claude to set it up. To connect a domain there: repository **Settings → Pages →
Custom domain**, then add A records (GitHub's four IPs) and a `www` CNAME to `<username>.github.io`,
exactly as the GitHub screen shows.

---

## Part E: Hosting on Hostinger
1. Buy a **Web Hosting** plan (Premium or Business), not "Website Builder". Claim the free domain if offered.
2. hPanel → **Websites → Add website → Empty PHP/HTML website** (or "Custom"), for your domain.
3. On your computer, ask Claude: *"Make a fresh upload ZIP of Biomerck"*.
   That runs `python build.py` then `python tools/make_upload_zip.py` and creates
   `Handover\biomerck-site-upload.zip`.
4. hPanel → **Files → File Manager** → open `public_html` → delete the default `index.php`/`default.php`
   → **Upload** the ZIP → right-click it → **Extract** (into `public_html` itself) → delete the ZIP.
   - `index.html`, `404.html`, `.htaccess` and the `assets` and `products` folders must be directly inside `public_html`.
5. hPanel → **Security → SSL** → make sure SSL is **active**. The `.htaccess` file then forces https.
6. **Domain bought elsewhere?** Either point its **nameservers** to the ones hPanel shows, or add the
   **A record** hPanel gives you.
7. Open the site, test a few pages and a wrong address (you should see the Biomerck 404 page).

**Updating later on Hostinger:** make a fresh ZIP → upload → Extract → choose **overwrite**.

## Part F: Hosting on GoDaddy
1. Buy **Web Hosting (cPanel)**. Don't buy "Websites + Marketing", the site builder: it can't host our files.
2. GoDaddy → My Products → Web Hosting → **Manage** → **cPanel Admin** → **File Manager** → `public_html`.
3. Upload `biomerck-site-upload.zip` → **Extract** → delete the ZIP. Same file layout as Hostinger step 4.
   - Turn on **Settings → Show hidden files** in File Manager to see `.htaccess`.
4. **SSL:** cPanel → **SSL/TLS Status** → run AutoSSL. Free SSL may depend on the plan; check what's included.
5. A domain bought at GoDaddy usually connects to GoDaddy hosting automatically. If not: DNS → set the
   `@` **A record** to the hosting IP shown in cPanel (right-hand panel, "Shared IP Address").

**Updating later on GoDaddy:** same as Hostinger. Upload a fresh ZIP and extract with overwrite.

---

## Part G: Business email (optional)
- **Hostinger** plans often include email (e.g. `info@biomerckpharma.com`).
- **GoDaddy** sells Microsoft 365 email separately. **Google Workspace** works with any domain.
- Email is set up with **MX** records. Those don't affect the website records above.

## Part H: After switching to a custom domain, tell Claude to:
- update `SITE_URL` in `build.py` and rebuild
- replace the sample emails (`@biomerck.example`) with the real ones
- remove the "sample website" notes
- connect the contact form, so messages go to the client's email or GHL
