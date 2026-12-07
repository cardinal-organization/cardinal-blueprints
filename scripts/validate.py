#!/usr/bin/env python3
"""Validate the blueprint registry, the templates and the example stacks.

Checks (exit code 1 on the first failed class of errors):

* every ``*.template.json`` parses, matches cardinal's ``templateJSON`` schema
  and only uses fields cardinal understands (unknown keys are rejected);
* ``registry.json`` is in sync with the templates and sorted;
* image references are well formed, pinned (``:latest`` is reported as a
  warning) and point at a registry cardinal is allowed to pull from;
* no hardcoded credentials: the installer skips prompts with ``-y``, so a
  password baked into a template is a password shipped on the whole fleet;
* ``command`` strings are safely tokenisable — cardinal splits them with
  ``strings.Fields`` (no shell, no variable expansion), so quotes and ``$VAR``
  silently break;
* ``env`` values never contain ``$`` (no interpolation happens at install) and
  always carry a real default;
* examples parse (TOML / YAML), every service they reference exists, and every
  bind mount that points inside the repository actually exists;
* the documented registry ``base_url`` points at this repository's ``main``.

Usage:
    python3 scripts/validate.py            # human-readable report
    python3 scripts/validate.py --quiet    # only errors/warnings
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_URL = "https://raw.githubusercontent.com/cardinal-organization/cardinal-blueprints/main"

# cmd/blueprint.go: type templateJSON
SCHEMA: dict[str, type] = {
    "name": str,
    "category": str,
    "description": str,
    "image": str,
    "tag": str,
    "command": str,
    "env": str,
    "ports": str,
    "volumes": str,
    "memory": str,
    "cpus": str,
    "restart": str,
    "cap_add": str,
    "network": str,
}
REQUIRED = ("name", "category", "description", "image", "tag")
CATEGORIES = {
    "databases",
    "web",
    "storage",
    "media",
    "monitoring",
    "messaging",
    "network",
    "voice",
    "games",
}
RESTART_POLICIES = {"no", "always", "unless-stopped", "on-failure"}
# internal/image/allowlist.go — registries cardinal pulls from by default.
ALLOWED_REGISTRIES = {
    "registry-1.docker.io",
    "registry.docker.io",
    "docker.io",
    "ghcr.io",
    "quay.io",
    "gcr.io",
}
NETWORK_MODES = {"bridge", "host", "none"}

# A key that looks like a credential and a value that looks like one too.
SECRET_KEY_RE = re.compile(
    r"(PASSWORD|PASSWD|PASS$|_PASS|PASS_|SECRET|TOKEN|_KEY$|APIKEY|API_KEY|PRIVATE_KEY|RCONPW)",
    re.I,
)
PLACEHOLDER_RE = re.compile(
    r"^(|changeme|change-me|your[_-].*|.*your_(token|key)_.*|<.*>|\.\.\.|todo|xxx+)$", re.I
)
# Values that are universally known and therefore weak on any internet-facing port.
WEAK_PASSWORDS = {
    "root123",
    "admin123",
    "pass456",
    "cache123",
    "cloud123",
    "wp_pass123",
    "vpn_admin123",
    "rcon123",
    "secret123",
    "mypass",
    "rootpass",
    "sitepass",
    "ncpass",
    "apppass",
    "botpass",
    "wppass",
    "password",
    "admin",
    "secret",
}

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def canonical_registry(image: str) -> str:
    """Return the registry host cardinal will use for ``image``."""
    first = image.split("/", 1)[0]
    if "/" not in image:
        return "registry-1.docker.io"
    if "." in first or ":" in first or first == "localhost":
        if first.startswith("index.docker.io"):
            return "registry-1.docker.io"
        return first
    return "registry-1.docker.io"


def check_template(path: pathlib.Path, data: Any) -> None:
    rel = path.name
    if not isinstance(data, dict):
        err(f"{rel}: top level must be a JSON object")
        return

    for key, expected in data.items():
        if key not in SCHEMA:
            err(
                f"{rel}: unknown field {key!r} — cardinal's templateJSON ignores it "
                f"(known: {', '.join(sorted(SCHEMA))})"
            )
        elif not isinstance(expected, SCHEMA[key]):
            err(f"{rel}: field {key!r} must be a {SCHEMA[key].__name__}")

    for key in REQUIRED:
        if key not in data:
            err(f"{rel}: missing required field {key!r}")

    name = data.get("name", "")
    if name and path.name != f"{name}.template.json":
        err(f"{rel}: filename must be {name}.template.json")
    if name and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        err(f"{rel}: name must be lowercase alphanumeric with dashes")

    category = data.get("category")
    if category and category not in CATEGORIES:
        err(f"{rel}: unknown category {category!r} (known: {', '.join(sorted(CATEGORIES))})")

    description = data.get("description", "")
    if description and not description[:1].isupper():
        warn(f"{rel}: description should start with a capital letter")

    image = data.get("image", "")
    tag = data.get("tag", "")
    if image:
        if image.endswith(":latest") or "@sha256" in image:
            err(f"{rel}: put the version in 'tag', not in 'image' ({image})")
        if ":" in image.rsplit("/", 1)[-1]:
            err(f"{rel}: image {image!r} already carries a tag; use the 'tag' field")
        if image.count(":") > 0 and "/" not in image:
            err(f"{rel}: image {image!r} looks like it embeds a tag")
        host = canonical_registry(image)
        if host not in ALLOWED_REGISTRIES:
            err(
                f"{rel}: image registry {host!r} is not in cardinal's default allowlist "
                f"({', '.join(sorted(ALLOWED_REGISTRIES))}) — install would fail"
            )
        if image != image.lower():
            warn(f"{rel}: image {image!r} should be lowercase")
    if tag:
        if tag.startswith("-") or " " in tag:
            err(f"{rel}: invalid tag {tag!r}")
        if tag == "latest":
            warn(f"{rel}: tag is 'latest' — pin a version so installs are reproducible")

    command = data.get("command", "")
    if command:
        if command.count('"') % 2 or command.count("'") % 2:
            err(f"{rel}: unbalanced quotes in 'command'")
        if re.search(r"\b(sh|bash|ash)\s+-c\s+[\"']", command):
            err(
                f"{rel}: 'sh -c \"...\"' cannot work — cardinal splits 'command' with strings.Fields, "
                "so the quoted payload is torn apart. Use a dedicated image or an entrypoint"
            )
        elif '"' in command or "'" in command:
            warn(f"{rel}: 'command' contains quotes — they are passed to the process literally")
        if "$" in command:
            err(f"{rel}: 'command' does not expand $VAR — pass the value via 'env' instead")
        if "&&" in command or ";" in command or "|" in command:
            err(f"{rel}: 'command' has no shell — no &&, ; or pipes. Use a startup script image or sh -c")

    env_raw = data.get("env", "[]")
    env: list[dict[str, str]] = []
    if env_raw:
        try:
            env = json.loads(env_raw)
        except json.JSONDecodeError as exc:
            err(f"{rel}: 'env' must be a JSON-encoded string: {exc}")
            env = []
        if not isinstance(env, list):
            err(f"{rel}: 'env' must decode to a list of {key,value} objects")
            env = []
    seen_keys: set[str] = set()
    for item in env:
        if not isinstance(item, dict) or set(item) - {"key", "value"} or "key" not in item:
            err(f"{rel}: bad env entry {item!r} — expected {{\"key\": ..., \"value\": ...}}")
            continue
        key = str(item["key"])
        value = str(item.get("value", ""))
        if key in seen_keys:
            err(f"{rel}: duplicate env key {key}")
        seen_keys.add(key)
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            err(f"{rel}: env key {key!r} is not a valid shell identifier")
        if "$" in value:
            err(f"{rel}: env {key} contains '$' — cardinal does not interpolate env values")
        if "\n" in value:
            err(f"{rel}: env {key} contains a newline")
        if SECRET_KEY_RE.search(key):
            if value.lower() in WEAK_PASSWORDS:
                err(
                    f"{rel}: env {key} has the well-known default {value!r} — "
                    "leave it empty so the installer prompts, or generate it at runtime"
                )
            elif value and not PLACEHOLDER_RE.match(value):
                warn(
                    f"{rel}: env {key} ships a non-empty default; "
                    "prefer an empty value so the operator supplies it"
                )
            if value == "" and "PASSWORD" in key.upper() and name not in {
                "postgres-16",
                "mysql-8",
                "mariadb-11",
                "mongodb-7",
                "clickhouse",
                "couchdb",
                "redis-7",
                "grafana",
                "wordpress",
                "nextcloud",
                "valheim-server",
                "palworld-server",
                "rust-server",
                "cs2-server",
                "teamspeak-3",
                "jellyfin",
            }:
                warn(f"{rel}: env {key} is empty — confirm the image accepts an empty value")

    ports = data.get("ports", "")
    if ports:
        for spec in ports.split(","):
            spec = spec.strip()
            if not spec:
                err(f"{rel}: empty port mapping in 'ports'")
                continue
            if not re.fullmatch(r"\d+:(\d+)(/(tcp|udp))?", spec):
                err(f"{rel}: invalid port mapping {spec!r} — expected host:container[/proto]")
            if spec.startswith("0:"):
                err(f"{rel}: host port must be > 0 in {spec!r}")

    volumes = data.get("volumes", "")
    for spec in filter(None, (v.strip() for v in volumes.split(","))):
        parts = spec.split(":")
        if len(parts) < 2:
            err(f"{rel}: invalid volume {spec!r} — expected name:/path or ./host:/path[:ro]")
            continue
        src = parts[0]
        if src.startswith(".") and not (ROOT / src).exists():
            warn(f"{rel}: bind mount {src!r} is relative to the working directory; document it")

    memory = data.get("memory", "")
    if memory and not re.fullmatch(r"\d+[kmg]", memory):
        err(f"{rel}: memory {memory!r} must look like 128m / 1g")

    cpus = data.get("cpus", "")
    if cpus:
        try:
            if float(cpus) <= 0:
                err(f"{rel}: cpus must be > 0")
        except ValueError:
            err(f"{rel}: cpus {cpus!r} is not a number")

    restart = data.get("restart", "")
    if restart and restart not in RESTART_POLICIES:
        err(f"{rel}: restart {restart!r} is not one of {', '.join(sorted(RESTART_POLICIES))}")

    network = data.get("network", "")
    if network and network not in NETWORK_MODES:
        err(f"{rel}: network {network!r} must be one of {', '.join(sorted(NETWORK_MODES))}")
    if network == "host" and ports:
        err(f"{rel}: network = host ignores 'ports' — drop one of the two")

    cap_add = data.get("cap_add", "")
    for cap in filter(None, (c.strip() for c in cap_add.split(","))):
        if not re.fullmatch(r"[A-Z_]+", cap):
            err(f"{rel}: capability {cap!r} should be upper case, e.g. NET_ADMIN")
        if cap.upper() == "SYS_MODULE":
            err(f"{rel}: SYS_MODULE loads host kernel modules — cardinal focuses on unprivileged containers")


def check_registry(templates: dict[str, dict]) -> None:
    path = ROOT / "registry.json"
    try:
        registry = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        err(f"registry.json: {exc}")
        return

    if registry.get("version") != 1:
        err("registry.json: version must be 1")
    if registry.get("base_url") != BASE_URL:
        err(f"registry.json: base_url must be {BASE_URL}")

    entries = registry.get("blueprints")
    if not isinstance(entries, dict):
        err("registry.json: 'blueprints' must be an object")
        return

    names = list(entries)
    if names != sorted(names):
        err("registry.json: blueprints must be sorted alphabetically")
    missing = sorted(set(templates) - set(entries))
    extra = sorted(set(entries) - set(templates))
    if missing:
        err(f"registry.json: missing entries for {', '.join(missing)} (run scripts/build_registry.py)")
    if extra:
        err(f"registry.json: entries without a template: {', '.join(extra)}")

    for key, entry in entries.items():
        if entry.get("name") != key:
            err(f"registry.json: {key}: name field must match the key")
        if entry.get("file") != f"{key}.template.json":
            err(f"registry.json: {key}: file must be {key}.template.json")
        tpl = templates.get(key)
        if not tpl:
            continue
        expected_image = f"{tpl['image']}:{tpl['tag']}"
        if entry.get("image") != expected_image:
            err(f"registry.json: {key}: image {entry.get('image')!r} != template {expected_image!r}")
        for field in ("category", "description"):
            if entry.get(field) != tpl.get(field):
                err(f"registry.json: {key}: {field} differs from the template")


def check_examples() -> None:
    import os

    try:
        import tomllib
    except ModuleNotFoundError:  # pragma: no cover - python < 3.11
        err("examples: python 3.11+ is required to parse TOML")
        return

    # Placeholders in the examples are optional by design: CI validates without a
    # .env, and ``cardinal up`` reads ./examples/.env or the real environment.
    def seed_env() -> None:
        import os

        for key in (
            "POSTGRES_PASSWORD",
            "MYSQL_ROOT_PASSWORD",
            "MYSQL_PASSWORD",
            "MARIADB_ROOT_PASSWORD",
            "MARIADB_PASSWORD",
            "NEXTCLOUD_ADMIN_PASSWORD",
            "GRAFANA_ADMIN_PASSWORD",
            "BOT_TOKEN",
        ):
            os.environ.setdefault(key, "validation-placeholder")

    seed_env()

    def expand(value: str) -> str:
        return re.sub(
            r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::[-?]([^}]*))?\}",
            lambda m: os.environ.get(m.group(1)) or (m.group(2) or ""),
            value,
        )

    for path in sorted((ROOT / "examples").glob("*.toml")):
        rel = f"examples/{path.name}"
        try:
            data = tomllib.loads(expand(path.read_text(encoding="utf-8")))
        except Exception as exc:  # noqa: BLE001 - report and continue
            err(f"{rel}: invalid TOML: {exc}")
            continue
        services = data.get("container", {})
        if not services:
            err(f"{rel}: no [container.*] sections")
        for name, svc in services.items():
            for mount in svc.get("volumes", []):
                src = mount.split(":", 1)[0]
                if not src.startswith("."):
                    continue
                host_path = ROOT / src
                if not host_path.exists():
                    err(f"{rel}: {name} mounts missing path {src!r} — add the file or use a named volume")
            for dep, condition in (svc.get("depends_on") or {}).items():
                if dep not in services:
                    err(f"{rel}: {name} depends on unknown service {dep!r}")
                if condition not in {"service_started", "service_healthy"}:
                    err(f"{rel}: {name}: depends_on condition {condition!r} is not supported")
            command = svc.get("command", "")
            if isinstance(command, str) and "\n" in command:
                err(f"{rel}: {name}: multi-line command should be a single line")
            for key, value in (svc.get("env") or {}).items():
                if SECRET_KEY_RE.search(key) and str(value).lower() in WEAK_PASSWORDS:
                    warn(f"{rel}: {name}: env {key} uses the well-known default {value!r}")
                if "$" in str(value):
                    warn(
                        f"{rel}: {name}: env {key} contains '$'; only YAML (compose) files get "
                        "variable interpolation, TOML files pass it through literally"
                    )
            for port in svc.get("ports", []):
                if re.match(r"^0+:", str(port)):
                    err(f"{rel}: {name}: invalid port {port!r}")

    # Every ${VAR} used by an example must be documented in examples/.env.example.
    documented = set()
    env_example = ROOT / "examples" / ".env.example"
    if env_example.exists():
        for line in env_example.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                documented.add(line.split("=", 1)[0].strip())
    for path in sorted((ROOT / "examples").glob("*.toml")) + sorted((ROOT / "examples").glob("*.yml")):
        rel = f"examples/{path.name}"
        body = "\n".join(
            line for line in path.read_text(encoding="utf-8").splitlines() if not line.lstrip().startswith("#")
        )
        for var in set(re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)", body)):
            if var not in documented:
                err(f"{rel}: ${{{var}}} is not documented in examples/.env.example")

    for path in sorted((ROOT / "examples").glob("*.yml")):
        rel = f"examples/{path.name}"
        try:
            import yaml
        except ModuleNotFoundError:
            warn("pyyaml is not installed — skipping compose examples (pip install pyyaml)")
            return
        try:
            data = yaml.safe_load(expand(path.read_text(encoding="utf-8"))) or {}
        except Exception as exc:  # noqa: BLE001
            err(f"{rel}: invalid YAML: {exc}")
            continue
        if not isinstance(data, dict) or "services" not in data:
            # Plain YAML config (prometheus.yml, traefik/dynamic.yml, ...):
            # must parse, but it is not a stack file.
            continue
        services = data.get("services") or {}
        for name, svc in services.items():
            for mount in svc.get("volumes", []) or []:
                if isinstance(mount, str) and mount.startswith("."):
                    if not (ROOT / mount.split(":", 1)[0]).exists():
                        err(f"{rel}: {name} mounts missing path {mount.split(':', 1)[0]!r}")
            for dep in (svc.get("depends_on") or {}):
                if dep not in services:
                    err(f"{rel}: {name} depends on unknown service {dep!r}")
            if svc.get("image", "").endswith(":latest"):
                warn(f"{rel}: {name}: unpinned image {svc['image']}")


def check_files() -> None:
    for required in ("LICENSE", "README.md", "registry.json", "CONTRIBUTING.md", "SECURITY.md"):
        if not (ROOT / required).exists():
            err(f"missing {required}")
    if list(ROOT.glob("*.template.json")) == []:
        err("no templates found")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quiet", action="store_true", help="suppress the success summary")
    args = parser.parse_args()

    check_files()
    templates: dict[str, dict] = {}
    for path in sorted(ROOT.glob("*.template.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            err(f"{path.name}: invalid JSON: {exc}")
            continue
        templates[path.name.removesuffix(".template.json")] = data
        check_template(path, data)
    if templates:
        check_registry(templates)
    check_examples()

    for message in warnings:
        print(f"warning: {message}")
    for message in errors:
        print(f"error: {message}", file=sys.stderr)

    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)", file=sys.stderr)
        return 1
    if not args.quiet:
        print(f"OK: {len(templates)} templates, registry in sync, examples valid ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
