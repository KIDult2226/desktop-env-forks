# DRAFT: dux-plugin-zones

Status: **local template only; not in `stacks/desktop.json`**.

The real `dux-zones` source repository does not exist yet locally or under
`KIDult2226`. The package recipe was validated with a synthetic fixture
(`plugin.json` id `duxZones`), not against a shipped plugin.

- Planned remote: `KIDult2226/dux-zones` (not created)
- Package: `dux-plugin-zones`
- Install path: `/etc/xdg/quickshell/dms-plugins/duxZones/`
- Runtime deps: `quickshell` (add `niri`/other deps only after checking the real plugin)
- `plugin.json` id: `duxZones`

Do **not** add a stack entry until the real repo is pushed. Then add:

```json
"dux-plugin-zones": {
  "repo": "KIDult2226/dux-zones",
  "ref": "integration/desktop",
  "commit": "<pushed-commit>",
  "package": "dux-plugin-zones"
}
```

The local package test used a fixture as `git+file://` source; the committed
recipe remains parameterized with `@SRC_URL@`/`@SRC_REF@`/`@SRC_KIND@`.
