# Site notes (hq-fang.github.io)

How this site differs from the stock template, and how to maintain it:

- **Publication videos** are lazy-loaded behind a poster image: a video is fetched and played once
  at least half of it is on screen, and paused when less than half is left. After adding or replacing an
  MP4 in `images/publications/`, generate its poster (macOS): `swift scripts/make_video_posters.swift`.
- **Icons** are still Font Awesome and Academicons font glyphs, but the fonts the site serves hold only
  the icons it uses (about 13 KB instead of 334 KB), and only those icons get a CSS rule. The list is
  `_sass/_site-icons.scss`; the complete fonts are kept, unserved, in `_icon-fonts/`. To use another
  icon, add its name to the list and run `python3 scripts/subset_icon_fonts.py` (needs
  `pip install fonttools brotli`), which also reports icons used in a built `_site/` but missing from
  the list (`--check-site _site`). An icon missing from the list shows as an empty box.
- **News**: the list has `class="home-news__list is-collapsed"`, so only the first 5 items show (from the
  first paint) until the chevron is clicked.
- **JavaScript** is a single dependency-free file, `assets/js/site.js` (no jQuery, no npm build step).
  MathJax, Mermaid and Plotly are loaded by it only on pages that contain maths / mermaid / plotly blocks.
- **Theme**: a visitor's saved light/dark choice is applied before first paint by the inline script in
  `_includes/head.html` (no flash of the wrong theme on slow connections).

---

# Academic Pages
**Academic Pages is a GitHub Pages template for personal and professional portfolio-oriented websites.**

![Academic Pages template example](images/homepage.png "Academic Pages template example")

# Getting Started

1. Register a GitHub account if you don't have one and confirm your e-mail (required!)
1. Click the "Use this template" button in the top right.
1. On the "New repository" page, enter your public repository name as "[your GitHub username].github.io", which will also be your website's URL.
1. Set site-wide configuration and add your content.
1. Upload any files (like PDFs, .zip files, etc.) to the `files/` directory. They will appear at https://[your GitHub username].github.io/files/example.pdf.
1. Check status by going to the repository settings, in the "GitHub pages" section
1. (Optional) Use the Jupyter notebooks or python scripts in the `markdown_generator` folder to generate markdown files for publications and talks from a TSV file.

See more info at https://academicpages.github.io/

## Running locally

When you are initially working on your website, it is very useful to be able to preview the changes locally before pushing them to GitHub. To work locally you will need to:

1. Clone the repository and made updates as detailed above.

### Using a different IDE
1. Install Node.js and a Ruby 3.2.x toolchain. This repository currently expects Bundler `2.6.8` and does not run correctly with macOS's system Ruby (`/usr/bin/ruby`, 2.6). Ruby 4.0 can also trigger dependency resolution issues with the `github-pages` gem.

    On macOS (Apple Silicon), install Homebrew Ruby 3.2 and put it first on your `PATH`:
    ```bash
    /opt/homebrew/bin/brew install ruby@3.2 node
    echo 'export PATH="/opt/homebrew/opt/ruby@3.2/bin:$PATH"' >> ~/.zshrc
    ```

    On macOS (Intel), use:
    ```bash
    /usr/local/bin/brew install ruby@3.2 node
    echo 'export PATH="/usr/local/opt/ruby@3.2/bin:$PATH"' >> ~/.zshrc
    ```

    On Linux distributions and [Windows Subsystem for Linux](https://learn.microsoft.com/en-us/windows/wsl/about), install Ruby 3.2.x plus `nodejs` using your preferred package manager or a version manager such as `rbenv`, `asdf`, or `mise`.

    After restarting your shell, confirm that the correct toolchain is active:
    ```bash
    ruby -v
    bundle -v
    ```
    `ruby -v` should report Ruby 3.2.x and `bundle -v` should report Bundler 2.6.8.

1. Run `bundle install` to install Ruby dependencies:
    ```bash
    bundle config set --local path 'vendor/bundle'
    bundle install
    ```

    If you see file permission error like `Fetching bundler-2.6.3.gem ERROR:  While executing gem (Gem::FilePermissionError) You don't have write permissions for the /var/lib/gems/3.2.0 directory.` or `Bundler::PermissionError: There was an error while trying to write to /usr/local/bin.`
    Install Gems Locally (Recommended):
    ```bash
    bundle config set --local path 'vendor/bundle'
    ```
    then try run `bundle install` again. If succeeded, you should see a folder called `vendor` and `.bundle`.

1. Run `bundle exec jekyll serve -l -H localhost` to generate the HTML and serve it from `localhost:4000`. The local server will automatically rebuild and refresh the pages on change.

    If `bundle exec jekyll serve -l -H localhost` reports missing gems, the dependencies have not been installed in the active Ruby environment yet. Re-check `ruby -v`, `bundle -v`, and then run `bundle install` again.

If you are running on Linux it may be necessary to install some additional dependencies prior to being able to run locally: `sudo apt install build-essential gcc make`

## Using Docker

Working from a different OS, or just want to avoid installing dependencies? You can use the provided `Dockerfile` to build a container that will run the site for you if you have [Docker](https://www.docker.com/) installed.

You can build and execute the container by running the following command in the repository:

```bash
chmod -R 777 .
docker compose up
```

You should now be able to access the website from `localhost:4000`.

### Using the DevContainer in VS Code

If you are using [Visual Studio Code](https://code.visualstudio.com/) you can use the [Dev Container](https://code.visualstudio.com/docs/devcontainers/containers) that comes with this Repository. Normally VS Code detects that a development coontainer configuration is available and asks you if you want to use the container. If this doesn't happen you can manually start the container by **F1->DevContainer: Reopen in Container**. This restarts your VS Code in the container and automatically hosts your academic page locally on http://localhost:4000. All changes will be updated live to that page after a few seconds.

# Maintenance

Bug reports and feature requests to the template should be [submitted via GitHub](https://github.com/academicpages/academicpages.github.io/issues/new/choose). For questions concerning how to style the template, please feel free to start a [new discussion on GitHub](https://github.com/academicpages/academicpages.github.io/discussions).

This repository was forked (then detached) by [Stuart Geiger](https://github.com/staeiou) from the [Minimal Mistakes Jekyll Theme](https://mmistakes.github.io/minimal-mistakes/), which is © 2016 Michael Rose and released under the MIT License (see LICENSE.md). It is currently being maintained by [Robert Zupko](https://github.com/rjzupkoii) and additional maintainers would be welcomed.

## Bugfixes and enhancements

If you have bugfixes and enhancements that you would like to submit as a pull request, you will need to [fork](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo) this repository as opposed to using it as a template. This will also allow you to [synchronize your copy](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/syncing-a-fork) of template to your fork as well.

Unfortunately, one logistical issue with a template theme like Academic Pages that makes it a little tricky to get bug fixes and updates to the core theme. If you use this template and customize it, you will probably get merge conflicts if you attempt to synchronize. If you want to save your various .yml configuration files and markdown files, you can delete the repository and fork it again. Or you can manually patch.

---
<div align="center">
    
![pages-build-deployment](https://github.com/academicpages/academicpages.github.io/actions/workflows/pages/pages-build-deployment/badge.svg)
[![GitHub contributors](https://img.shields.io/github/contributors/academicpages/academicpages.github.io.svg)](https://github.com/academicpages/academicpages.github.io/graphs/contributors)
[![GitHub release](https://img.shields.io/github/v/release/academicpages/academicpages.github.io)](https://github.com/academicpages/academicpages.github.io/releases/latest)
[![GitHub license](https://img.shields.io/github/license/academicpages/academicpages.github.io?color=blue)](https://github.com/academicpages/academicpages.github.io/blob/master/LICENSE)

[![GitHub stars](https://img.shields.io/github/stars/academicpages/academicpages.github.io)](https://github.com/academicpages/academicpages.github.io)
[![GitHub forks](https://img.shields.io/github/forks/academicpages/academicpages.github.io)](https://github.com/academicpages/academicpages.github.io/fork)
</div>
