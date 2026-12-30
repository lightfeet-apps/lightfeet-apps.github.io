# Lightfeet Apps GitHub Pages

Unified support, FAQ, marketing, and privacy policy website published at `https://lightfeetapps.com/`.

## Repository Structure

```text
/
├── index.html                      # Lightfeet Apps landing page (EN)
├── fi/, sv/, de/, es/, fr/         # Lightfeet Apps landing page translations
├── plusminus/                      # PlusMinus pages (EN + fi, sv, de, es, fr; generated)
│   ├── index.html                  # Support
│   ├── faq.html                    # Frequently Asked Questions
│   ├── marketing.html              # App overview / marketing page
│   ├── privacy.html                # Privacy Policy
│   ├── images/                     # Localized iPhone & iPad screenshots (WebP)
│   └── fi/, sv/, de/, es/, fr/     # Language translations
├── bible-quiz/                     # Bible quizzes in Finnish and English (en/)
├── wakeup/                         # WakeUp pages (EN + fi, sv, de, es, fr)
├── scripts/build_site.py           # Generates root, PlusMinus, and sitemap.xml
├── robots.txt
├── sitemap.xml
└── CNAME                           # Custom domain configuration (lightfeetapps.com)
```

## Regenerating Pages

To regenerate the 6 root landing pages (`index.html`, `fi/index.html`, `sv/index.html`, `de/index.html`, `es/index.html`, `fr/index.html`), all 24 PlusMinus pages under `plusminus/`, and `sitemap.xml`:

```bash
python3 scripts/build_site.py
```

Note that `wakeup/` pages are maintained directly in this repository and are not overwritten by `build_site.py`.

## Bible quiz pages

Run `node _joulupeli/build-pages.mjs` to rebuild the Finnish and English menus and
playable quiz pages from `bible-quiz/catalog.mjs`. This step only needs Node.js.
Run `python3 scripts/build_site.py` for the main site links and sitemap.
