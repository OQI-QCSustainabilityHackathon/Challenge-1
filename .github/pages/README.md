# Notebook website

In Settings → Pages, choose **GitHub Actions** as the source. Push to `main`
or run **Publish notebook website** manually. No GitHub App, PAT or custom
secret is required. Organization policies and environment rules still apply.

Source: `notebooks/`. The site preserves its folder hierarchy and renders saved
outputs without executing notebook code, so run notebooks and save them before
pushing. Full builds prevent stale pages when notebooks are renamed or deleted.

Cell tags: `hide-input` hides the code and keeps the output; `remove-output`
(or `ro`) drops the output.

Edit `website.yml` for home text. Edit `template/` for layout and styles.
References come from `notebooks/references.yml` (optional). The template and
renderer were copied from the IFUSP-Heavy-Ions `3dglauber-bayes-exemple`
repository; changes there are not applied automatically.

Local build (after installing requirements.txt):

```sh
python .github/pages/build_site.py --src notebooks --out /tmp/coman-site --template .github/pages/template --cfg .github/pages/website.yml --title "COMAN — Challenge 1" --execute false
```
