# Lightfeet Apps

This repository publishes [lightfeetapps.com](https://lightfeetapps.com/) through GitHub Pages. Run commands from the repository root. Preview only public files locally, as the repository also contains private data.

If `AGENTS.private.md` exists at the repository root, read it before starting work. Keep its contents local and out of tracked files. The public instructions remain in Git but are excluded from GitHub Pages by [\_config.yml](_config.yml).

## Main site, PlusMinus and WakeUp

### Editing and building pages

- Edit the landing pages and PlusMinus pages in [scripts/build_site.py](scripts/build_site.py). Run `python3 scripts/build_site.py` to regenerate the six landing pages, all 24 PlusMinus pages and `sitemap.xml`. Direct edits to these generated files will be overwritten.
- Edit the HTML files under [wakeup/](wakeup/) directly. The Python generator handles WakeUp sitemap entries only.
- Review the generated diff and include the affected outputs with the source changes. Check for unrelated changes before committing.

### Languages and search visibility

- English uses the base path for each section. Finnish, Swedish, German, Spanish and French use `fi/`, `sv/`, `de/`, `es/` and `fr/` respectively. Keep shared content consistent across translations and scope language-specific fixes to the affected versions.
- Check that the language switcher and `hreflang` links lead to the equivalent page in each language. Use English for `x-default` and the page’s own public URL for its canonical link.
- Keep the HTML language, title, description and any social metadata or structured data consistent with the localized page.
- Update `build_sitemap` in the Python generator when public URLs or modification dates change. Keep PlusMinus and WakeUp privacy pages marked `noindex, follow` and out of the sitemap.

### Design and verification

- Follow the existing typography, spacing, colors and navigation of the section being edited. Reuse its CSS variables and localized assets.
- Check changed layouts on mobile and desktop in light and dark modes. Verify that long translations fit and that navigation, images and links work from nested language paths.

## Bible Quizzes

Read [the quiz instructions](bible-quiz/AGENTS.md) for changes to `bible-quiz/`, `_joulupeli/`, the legacy redirects in `joulupeli/` and `christmas-quiz/`, or quiz links and sitemap entries in `scripts/build_site.py`. Quiz instructions and tests apply only to quiz-related work.
