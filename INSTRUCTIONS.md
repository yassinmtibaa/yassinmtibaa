# Maintaining this profile

- **Text:** edit `README.md`.
- **Graphics:** edit `assets/src/build.py` (tools: `LEFT` and `RIGHT`; project cards: `cards()`; timeline: `route()`), then rebuild:

  ```bash
  pip install fonttools brotli
  npm pack @fontsource/overpass && tar xzf fontsource-overpass-*.tgz
  python3 assets/src/build.py package/files
  ```

- **Contribution city:** `.github/workflows/main.yml` redraws `assets/activity.svg` every Monday. Run it any time from the Actions tab.

Lettering: [Overpass](https://github.com/RedHatOfficial/Overpass), SIL Open Font License.
