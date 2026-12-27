# Maintaining this profile

- **Text:** edit `README.md`.
- **Graphics:** edit `assets/src/build.py` (tools: `LEFT` and `RIGHT`; project cards: `cards()`; timeline: `route()`), then rebuild:

  ```bash
  pip install fonttools brotli
  npm pack @fontsource/overpass && tar xzf fontsource-overpass-*.tgz
  python3 assets/src/build.py package/files
  ```

- **Contribution snake:** `.github/workflows/main.yml` redraws it every 12 hours with [Platane/snk](https://github.com/Platane/snk) and saves it to the `output` branch.

Lettering: [Overpass](https://github.com/RedHatOfficial/Overpass), SIL Open Font License.
