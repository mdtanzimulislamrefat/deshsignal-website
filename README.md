# Desh Signal — deshsignal.me

Bangladesh news website (defence, politics, government projects, positive developments).
Static site hosted on GitHub Pages with custom domain **deshsignal.me** (see `CNAME`).
Facebook Page: https://www.facebook.com/DeshSignalNews

## How articles work (please keep this system)

Articles are data-driven. **Do not hand-edit `index.html`, `latest.html`, `category/*.html` or `articles/*.html`** — they are generated.

1. Add an entry to `articles.json`:
   ```json
   {
     "slug": "english-kebab-slug",
     "category": "প্রতিরক্ষা",
     "headline": "Bangla headline",
     "date": "2026-12-29",
     "date_bn": "২৯ ডিসেম্বর ২০২৬",
     "image": "assets/<slug>.jpg",
     "image_note": "প্রতীকী ছবি",
     "body": ["**Bold lede paragraph...**", "Second paragraph...", "..."],
     "source": "Source name, date"
   }
   ```
   - `body` = list of paragraph strings. Wrap the lede in `**...**` for bold.
   - Article length target: 250–400 Bangla words, 6–9 short paragraphs
     (bold lede → when/where+source → details/numbers/quotes → background → closing next step).
   - `category` must be one of the names in `CATEGORIES` in `build.py`. To add a category, add it there first
     (the build prints a warning for unknown names).
     Current names: জাতীয়, রাজনীতি, প্রতিরক্ষা, অর্থনীতি, আন্তর্জাতিক, সরকারি প্রকল্প, প্রযুক্তি, খেলা,
     ইতিবাচক বাংলাদেশ, শিক্ষা ও চাকরি, প্রবাস, সারাদেশ, ফ্যাক্ট চেক.
   - Put the card image at `assets/<slug>.jpg`. The site shows only the top 16:9 part of the image
     (1080x607 of a 1080x1350 card), so keep the photo there and any text below it.
2. Run `python3 build.py` — regenerates `index.html`, `latest.html` (all news + search),
   `category/*.html` and `articles/<slug>.html`.
3. Commit everything (articles.json, index.html, latest.html, category/, articles/, assets/) to `main`. Pages deploys automatically.

A daily automation (Muse) publishes 5 news items/day using exactly this flow, so if you
change the structure, update `build.py` accordingly and tell the owner.

## Safe to refine

- Design/CSS in `build.py` (the `CSS` block and page template), layout, typography, colors
  (brand: light background, deep green `#006a4e`, red `#c8102e`, logo `assets/logo.jpg`).
- Adding category pages, search, sitemap, OG/meta tags, analytics — welcome.
- Keep it fast, mobile-first, Bangla-friendly fonts.

## Please do not change

- `CNAME` file (must stay `deshsignal.me`) and `.nojekyll`.
- Repo name / Pages settings / custom domain.
- The owner's separate portfolio repo `mdtanzimulislamrefat.github.io`.
- Article URLs once published (`articles/<slug>.html`) — Facebook posts link to them.
