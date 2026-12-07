# Contributing to cardinal blueprints

This repository is the official `blueprint` registry that `cardinal blueprint
list / info / install` downloads. Everything here is data: one JSON file per
blueprint, an index, and example stacks. Two rules matter more than style:

1. **It must install.** A template that only looks right wastes everybody's time.
2. **It must not ship credentials.** The installer skips prompts with `-y`.

Run `python3 scripts/validate.py` before opening a pull request — CI runs the
same script and rejects anything it flags as an error.

---

## Quick start

```bash
git clone https://github.com/cardinal-organization/cardinal-blueprints
cd cardinal-blueprints
python3 scripts/validate.py        # should print "OK: ..."
```

Requirements: Python 3.11+ (for `tomllib`). `pyyaml` is optional and only used
to validate the compose-style examples (`pip install pyyaml`).

---

## Adding a blueprint

1. Create `<name>.template.json` in the repository root. `name` must match the
   filename and be lowercase with dashes (`my-service`).
2. Regenerate the index and the README tables:

   ```bash
   python3 scripts/build_registry.py     # rewrites registry.json + README.md blocks
   python3 scripts/validate.py           # must exit 0
   ```

3. Confirm the template against the schema below, then open a PR.

`registry.json` is **generated**. Do not edit it by hand: CI fails when it is out
of sync with the templates (`build_registry.py --check`).

### Template schema — `cmd/blueprint.go` (`type templateJSON`)

| Field | Type | Notes |
|-------|------|-------|
| `name` | string (required) | Must equal the filename prefix |
| `category` | string (required) | `databases`, `web`, `storage`, `media`, `monitoring`, `messaging`, `network`, `voice`, `games` |
| `description` | string (required) | One line, sentence case, no trailing period |
| `image` | string (required) | Repository without tag (`postgres`, `ghcr.io/org/app`) |
| `tag` | string (required) | Explicit version — `latest` is reported as a warning |
| `command` | string | Optional. See "command is not a shell" below |
| `env` | string | **JSON-encoded string**: `"[{\"key\":\"K\",\"value\":\"V\"}]"` |
| `ports` | string | `host:container[/proto]`, comma separated |
| `volumes` | string | `name:/path` or `./host:/path[:ro]`, comma separated |
| `memory` | string | `128m`, `512m`, `1g` |
| `cpus` | string | `0.5`, `1.0`, `2.0` |
| `restart` | string | `no`, `always`, `unless-stopped`, `on-failure` |
| `cap_add` | string | Comma separated capabilities, e.g. `NET_ADMIN` |
| `network` | string | `bridge`, `host`, `none` — `host` and `ports` are mutually exclusive |

Unknown fields are **silently ignored** by cardinal (Go's `encoding/json`), so
`validate.py` rejects them instead: a typo like `workdir` or `port` would
otherwise produce a container that looks configured but is not.

### `command` is not a shell

`cmd/blueprint.go` does `strings.Fields(tpl.Command)` — no shell, no quoting, no
variable expansion, and it applies to `blueprint install` only (stack files use
their own word splitter).

* `sh -c "…"` cannot work: the quoted payload is torn into separate arguments.
* `$VAR` is not expanded. Put configuration in `env` and let the process read it.
* Quotes are passed to the process verbatim; keep them balanced.

If a service genuinely needs a shell, ship it as a stack example
(`examples/*.toml`) instead of a template, or use an image whose entrypoint does
the wiring (for example `redis-server --requirepass …`).

### No credentials in templates

`cardinal blueprint install <name> -y` skips every prompt. A password baked into
a template is therefore installed on every machine that runs that one-liner.

* Leave password/token values **empty** (`""`) — the installer then offers them
  for interactive typing, and operators can pass them with `-e KEY=value`.
* Or generate them at runtime and document that in the description.
* Never add a value from `scripts/validate.py`'s weak-password list.

### Volumes

* Prefer named volumes (`app_data:/var/lib/app`) — cardinal creates them.
* Bind mounts (`./dir:/path`) are resolved against the **caller's working
  directory**, not the template. Only use them when the README tells the user
  what to create, and never point at a path that does not exist in this repo.

### Ports

Pick a host port that is not already used by another blueprint
(`README.md` → *Port map* has the current list). The installer bumps a taken port
automatically, but a stable default keeps documentation and firewall rules
predictable.

### Images

* Stick to registries cardinal allows by default: Docker Hub, `ghcr.io`,
  `quay.io`, `gcr.io` (`internal/image/allowlist.go`). Anything else makes
  `install` fail on a default installation.
* Use the official upstream image. No personal forks, no `:latest` unless the
  upstream publishes nothing else (game servers usually).
* Check the container's documented `env` names in its README — guessing produces
  a container that runs but ignores its configuration.

---

## Adding an example stack

* Put it in `examples/<name>.toml` (cardinal) or `examples/<name>.yml`
  (compose-compatible).
* No secrets: use `${VAR}` and document every variable in
  `examples/.env.example` (the validator checks this). `cardinal` resolves
  `${VAR}` from `./examples/.env` or the environment for both TOML and YAML
  stacks; `${VAR:?message}` gives a helpful error when a value is missing.
* Every `volumes` entry that starts with `./` must exist in the repository, or
  the example must create it (see `examples/backups/.gitkeep`).
* Run from the repository root — paths are resolved against the working
  directory:

  ```bash
  cardinal up -f examples/wordpress-mysql.toml
  ```

* Validate that the file parses:

  ```bash
  python3 scripts/validate.py
  ```

---

## Removing or renaming a blueprint

Renaming is a breaking change: `cardinal blueprint install <old-name>` is in
people's scripts. Keep the old name working for one release (alias template) or
mention the rename in `CHANGELOG.md`. Deleting a blueprint is fine when the
upstream project is gone — remove the template, then regenerate the registry.

---

## Pull request checklist

- [ ] `python3 scripts/build_registry.py --check` passes (registry + README in sync)
- [ ] `python3 scripts/validate.py` exits 0 (warnings are reviewed, not ignored)
- [ ] No credentials, tokens or personal hostnames
- [ ] Image pinned to a real, existing tag
- [ ] `description` explains what the user gets, not what the image is called
- [ ] New ports added to the port map (automatic — `build_registry.py` renders it)

Write commit messages in the imperative mood (`add gitea blueprint`,
`fix redis password handling`). One logical change per PR.
