# District Helper

The scripts of [District](https://github.com/CE-Repo/skin.district), a skin for Kodi 22 "Piers" and later: film colours, ratings, search, next episode, menu bar, widgets and the lists and questions of the skin settings. The skin itself holds no Python.

## Requirements

[script.module.pil](https://github.com/xbmc/repo-scripts) ≥ 1.1.7. The skin requires this add-on, so Kodi installs it with the skin when a repository has both; from zip files, install this one first.

## How the skin uses it

`RunScript(script.district.helper,<script>[,<argument>...])` runs `main()` of `resources/lib/district_<script>.py`; `default.py` lists the scripts, the head of each file its arguments.

`service` is the one instance that stays: it runs all loops (`district_host.py` and the tasks in `district_service.py`). The windows start it and ask it for tasks with the include `DS_PyRun` of the skin.

Settings are skin settings, and the caches stay in `addon_data/skin.district`. Windows, pictures and texts are in the skin; XML files named in the code are the skin's.

## Development

- After every change to the code, raise the version in `addon.xml`: only then does the skin replace the running instance (`DS_PyHostDown` in `1080i/Includes_District.xml` of the skin).
- When the skin needs the change, raise the version it asks for in its `addon.xml` too, and publish this add-on first. It can also reach an older skin: keep the calls that one uses working.
- Two files of the skin are generated here. With both repositories side by side:
  - after changing the script `tools/district_rowsgen.py`:
    `python3 tools/district_rowsgen.py ../skin.district/1080i/Includes_CustomRowsGenerated.xml`
  - after changing the labels of a `Labels(...)`:
    `python3 tools/district_labelsgen.py ../skin.district/1080i/Includes_PythonLabels.xml`

## License

[MIT](LICENSE). Based on work Copyright (C) 2026 Omar Kamel.
