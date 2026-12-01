# Nicholas Abram

Personal academic site for Nicholas Abram. GitHub Pages serves the static files in `docs/` from the `main` branch.

## Edit and preview

Edit the five page fragments or shared layout in `src/`. The homepage and the dedicated News and Publications pages share the lists in `src/entries/`. The stylesheet, images, fonts, and downloadable CV are in `docs/assets/`. Run the following from the repository root.

```sh
python3 build.py
python3 tests/test_site.py
python3 -m http.server 8000 --directory docs
```

Open [the local site](http://localhost:8000). Use the local server to preview the integrated PDF.js viewer, including its text selection, zoom, and page navigation. The viewer uses self-hosted Mozilla PDF.js 5.6.205 (Apache License 2.0).

## Publish

Push this repository to `NickHibram/NickHibram.github.io`. In **Settings → Pages**, choose **Deploy from a branch**, then **main** and **/docs**. Save the settings. Future pushes to `main` publish the contents of `docs/`.
