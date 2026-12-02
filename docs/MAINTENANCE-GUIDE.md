# Maintenance guide

1. Refresh project claims against the [source index](CONTENT-SOURCES.md). Update the pinned Academy baseline from the source catalog and validate the README count sentence.
2. Edit the generator for visual changes, then run `python scripts/generate-assets.py`. Both themes and all motion variants regenerate together.
3. Capture product images in a signed-out public browser at 1280 × 720. Preserve provider states and visible product behavior. Export WebP using a consistent frame and update each URL, capture date, dimensions and SHA-256 in [screenshot-provenance.json](screenshot-provenance.json).
4. Run `python scripts/validate-readme.py`. Use `--external` to check public navigation or `--catalog path/to/catalog.json` to verify the pinned Academy baseline against a downloaded catalog.
5. Check the GitHub-rendered README at 320, 375, 390, 768, 1024 and 1440 px with both themes and reduced motion. Review palette, capture provenance, and any redirects before merging.
