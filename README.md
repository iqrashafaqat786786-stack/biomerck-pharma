# Biomerck Pharma — sample website

A demo pharma website (fictional company, invented brand names). The plan and decisions
are in `SITE-PLAN.md`.

## How it's organised
| Folder / file | What it is |
|---|---|
| `src/pages/` | One file per page (the content) |
| `src/partials/` | Header and footer shared by every page |
| `src/data/products.json` | All medicines and categories. Edit here to change products. |
| `src/assets/` | Styles (`css/styles.css`: colours at the top), scripts, images |
| `build.py` | Puts it all together |
| `site/` | **The finished website.** This is the folder that gets published. |

## Making a change
1. Edit the files in `src/` (or ask Claude).
2. Run `python build.py` to regenerate `site/`.
3. Open `site/index.html` in a browser to check.

## Publishing
GitHub → Vercel. In Vercel set **Root Directory = `site`** and **Framework = Other**.
Full steps: `Desktop\Website-Hosting-Domain-Guide\Hosting-and-Domain-Guide.html`.
