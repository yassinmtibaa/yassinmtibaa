# Maintaining this profile

- **Text:** edit `README.md`.
- **Graphics:** edit `assets/src/build.py` (tools: `LEFT` and `RIGHT`; project cards: `cards()`; timeline: `route()`), then rebuild:

  ```bash
  pip install fonttools brotli
  npm pack @fontsource/overpass && tar xzf fontsource-overpass-*.tgz
  python3 assets/src/build.py package/files
  ```

- **Colours (Solar):** `HEAT` is the low-to-high scale for every scan, `HOT` is the accent, and `C` and `SOFT` hold the blues. All are near the top of `assets/src/build.py`.
- **Contribution city:** `.github/workflows/main.yml` redraws `assets/activity.svg` every Monday. Run it any time from the Actions tab.

Lettering: [Overpass](https://github.com/RedHatOfficial/Overpass), SIL Open Font License.
