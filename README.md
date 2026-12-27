[![Build Status](https://travis-ci.org/pinardemetci/pinardemetci.github.io.svg?branch=master)](https://travis-ci.org/pinardemetci/pinardemetci.github.io)

# Editing the site
- Homepage: `index.html`. Other pages: `amd.html`, `lightmatter.html`, `about.html`, `widgets.html`
- Styles: `css/site.css`. Header and footer: `_layouts/base.liquid`
- Motion: `js/motion.js` (optional extras, off for reduced motion), `js/site.js` (carousel)
- Artwork: `python3 _tools/numerals.py` redraws the numerals, `python3 _tools/diagrams.py` the Lightmatter diagrams, `python3 _tools/spectra.py` the widget thumbnails
- Circuit schematics: edit `_tools/schematics.py`, then run `python3 _tools/schematics.py` (writes `_includes/schematics/`).
- Photonflux 1.6T picture: `_tools/transmitter.py` draws it from the `pic.gds` in the Codesigned_distributed_amplifier_MZM repo.
- Art bands between homepage sections: `python3 _tools/bands.py path/to/Codesigned_distributed_amplifier_MZM`

# About
This is the source code for my personal website.
Unless stated otherwise, all content is MIT-licensed.

# w3c compliance continuous integration
Travis CI builds the static website with Jekyll and uses
[validate.rb](validate.rb) to check content for w3c compliance.
Simon Sigurdhsson wrote the
[original validate.rb script](https://github.com/urdh/blog/blob/gh-pages/validate.rb),
available in the public domain by the CC0 license,
and the modifications here are also available in the public domain
by the CC0 license.
