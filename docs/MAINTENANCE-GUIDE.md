# Maintenance guide

1. Recheck the project README, architecture, market registry and Academy catalog before updating public claims.
2. Edit the profile README and the matching SVG source. Keep each SVG's title, viewBox and text alternative accurate. Use shared colors from the design system.
3. Apply shared content changes to the animated and static hero variants. Keep the narrow layout independently readable.
4. Run `python3 scripts/validate-readme.py`. Run it with `--external` when public network access is available.
5. Open the GitHub-rendered branch README and recheck both color schemes, narrow widths, and reduced motion before merging.
