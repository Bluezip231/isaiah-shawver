# Isaiah Shawver’s portfolio

[![Link and mobile checks](https://github.com/Bluezip231/isaiah-shawver/actions/workflows/portfolio.yml/badge.svg?branch=main)](https://github.com/Bluezip231/isaiah-shawver/actions/workflows/portfolio.yml)

[![Visit ishawver.com](media/try.svg)](https://ishawver.com/) &nbsp; [LinkedIn](https://www.linkedin.com/in/isaiah-shawver-1404873a7/)

[![Isaiah’s portfolio, illustrated with the Ohio River and Huntington skyline](media/share-index.jpg)](https://ishawver.com/)

I wanted someone looking through my work to be able to try it. Most projects have a small task you can do in your browser.

## Where to start

- [Haven](https://ishawver.com/haven) · See how a correction changes the answer about a canceled event.
- [Promptville](https://ishawver.com/promptville) · Make a birthday invitation and fix a mistake.
- [Virtual Huntington](https://ishawver.com/virtual-huntington) · Explore three stops in a screenshot tour of the 3D city.
- [Bulletin Workshop](https://ishawver.com/bulletin-workshop) · Change the filter and compare the resulting bulletin.
- [ScamKit](https://ishawver.com/scamkit) · Look for clues in a suspicious message.

## Run the site

This repository contains the static GitHub Pages version. From its root, run the following command.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Then visit [the local homepage](http://127.0.0.1:8000/). External projects still need internet access.

## How I check the portfolio

[GitHub Actions](.github/workflows/portfolio.yml) checks internal links, images, video posters, fonts and section anchors. It also opens each page in Chromium and WebKit at widths of 320, 390 and 768 pixels. Those checks exercise the menu, project views, illustration, sample buttons and Hint Harbor form.

The main branch also checks external links on updates and each Monday. Sites that block automated requests get a warning for manual review. Pull requests only run the local checks.

To repeat the checks from the repository root, use a Python 3.12 virtual environment.

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium webkit
python tests/test_links.py
python tests/links.py
python tests/mobile.py
```

Add `--external` to the links command to check public destinations. When linking to a new domain, review it and add it to `HOSTS` in [the checker](tests/links.py).

## What stays private

The city page contains approved screenshots. The interactive build and Haven’s working files stay out of this repository.
