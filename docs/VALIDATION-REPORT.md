# V2 validation report

Finance Intelligence OS project claims and Academy counts were reconciled with source revision `3d21118`. Seven public product pages were captured on 2 December 2026 at 1280 × 720. The screenshots retain observed UI states, including the BLS limit on Macro and the exchange-volume status on Volume & Open Interest.

The offline validator checks Markdown and the supported HTML subset, local references and alt text, SVG structure and palette, theme and reduced-motion coverage, individual and aggregate image budgets, screenshot file signatures and provenance, and Academy counts. GitHub Actions checks generated artwork for drift before running the validator. External checks can report redirects separately from network uncertainty.

See the pull request for the final rendered GitHub viewport and link checks. This review covers the public profile and production routes. Private accounts and underlying provider entitlements are outside the profile QA.

## Rendered results

- GitHub's branch README rendered at 320, 375, 390, 768, 1024 and 1440 px in light and dark. The README had no horizontal overflow, and all 27 images loaded with expandable sections open.
- At 390 and 1024 px, light and dark reduced-motion settings each selected the correct static hero. The normal settings used the animated asset for each theme and layout.
- All 22 distinct public README destinations opened at their expected URLs in the browser.
- The local validator passed with 57 assets totaling 519,290 bytes, including seven WebP screenshots.
