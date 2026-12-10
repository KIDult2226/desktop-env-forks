# DRAFT: dux-plugin-virtualkeyboard

Status: **local only; not in `stacks/desktop.json` yet**.

- Local source: `/home/kidult226/projects/dux-virtualkeyboard`
- Source baseline: `sitolam/dux-plugins` `plugins/virtualkeyboard` @ `605dbd5f4fad8dc3a8becb19e219ec32000ce4b9`
- Extracted commit history: `5672a14c41ac0b96a0385ec6100075e082d1a6a2` (17 path commits)
- Local `main` / `integration/desktop`: `5fc38da` (`docs: add standalone GPL license`; extracted baseline `5672a14` + `UPSTREAM.md` + license)
- Planned remote: `KIDult2226/dux-virtualkeyboard` (not created)

Package recipe:

- Package: `dux-plugin-virtualkeyboard`
- Install path: `/etc/xdg/quickshell/dms-plugins/virtualKeyboard/`
- Runtime deps: `quickshell`, `ydotool`
- `plugin.json` id: `virtualKeyboard`

Do **not** add a stack entry until the independent repo is pushed and its SHA
is real. Then add:

```json
"dux-plugin-virtualkeyboard": {
  "repo": "KIDult2226/dux-virtualkeyboard",
  "ref": "integration/desktop",
  "commit": "<pushed-commit>",
  "package": "dux-plugin-virtualkeyboard"
}
```

The local package test used the local repository as `git+file://` source; the
committed recipe remains parameterized with `@SRC_URL@`/`@SRC_REF@`/`@SRC_KIND@`.
