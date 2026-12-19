# Sai Venkatesh Pichuka: author website

Static site for saivenkateshtalks.com (GitHub Pages friendly, no build step needed to host).

## Update the site
- Contact email and social links: edit `SITE` at the top of `tools/build.py`, then run `python3 tools/build.py`.
- Add or update chapters: `python3 tools/import_manuscript.py manuscript.txt && python3 tools/build.py`
  (chapter headings must look like `అధ్యాయం 12 — Title`; chapters already in `content/chapters.json` are replaced by number).
- Author photo: save it as `assets/img/author.jpg` and rebuild; it replaces the monogram seal on the About page.
- Book blurb and title: edit `BOOK` in `tools/build.py`.

## Structure
`index.html`, `books.html`, `about.html`, `books/*.html`, `read/N.html` are generated. Source content is in `content/chapters.json`.
