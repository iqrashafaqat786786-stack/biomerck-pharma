# Biomerck Pharma website: start here

*Last updated: 29 November 2026*

## Where everything is

| What | Where |
|---|---|
| **Website project folder** (everything) | `C:\Users\Iqra\Desktop\Biomerck-Pharma` |
| **This handover folder** | `C:\Users\Iqra\Desktop\Biomerck-Pharma\Handover` |
| **Live website (main)** | **https://biomerkpharma.com** (domain spelled without the "c"), hosted on the client's Hostinger |
| **Preview copy** | https://biomerck-pharma-site.vercel.app (updates automatically from GitHub) |
| **Updating Hostinger** | Claude makes a fresh `biomerck-site-upload.zip` on the Desktop → hPanel → File Manager → `public_html` → Upload → Extract (overwrite) → delete the ZIP |
| **GitHub repository** (online copy of the code) | https://github.com/iqrashafaqat786786-stack/biomerck-pharma |
| **Vercel** (the host that puts it online) | vercel.com → sign in with GitHub → project **biomerck-pharma-site** |
| **Reference site we redesigned** | https://biocare.com.pk (only its page structure was used) |
| **General hosting guide** (any website) | `C:\Users\Iqra\Desktop\Website-Hosting-Domain-Guide` |

## What's in this folder

| File | What it's for |
|---|---|
| `00-START-HERE.md` | This page |
| `01-What-We-Built-and-How-Its-Live.md` | What the site contains, how it was built and how it's deployed |
| `02-Hosting-and-Domain-Guide.md` | Buying a domain; hosting on Vercel, Hostinger or GoDaddy; connecting a domain |
| `03-Updating-the-Site-and-Client-Changes.md` | The client-change workflow, an email to send the client, and the important notes Claude needs for updates |
| **`Biomerck-Website-Content-Review.docx`** | **The document for the client.** All website text, page by page and section by section, with every button and where it leads, plus a yellow "Your change" column |
| **Google Doc version** of the client document | https://docs.google.com/document/d/1hIjRftAm8P0giKWXnHWQSHQiycvMv1bamtrI8rnaQ2w/edit (in Iqra's Google Drive; share it with the client as **Editor** or **Commenter**) |
| `biomerck-site-upload.zip` | The finished website as one ZIP, for uploading to Hostinger or GoDaddy |

## The short version

1. Send the client the **live link** and the **Word document** (email template in file 03).
2. The client writes changes in the yellow column and sends the document back.
3. Save it in this folder, then tell Claude:
   *"Open the Biomerck-Pharma project, read Handover\03, and apply the client's changes from Handover\<file name>.docx."*
4. Claude updates the site, checks it, and pushes it live (Vercel updates in about a minute).
5. When the client is ready for their own domain or host, follow file 02.
