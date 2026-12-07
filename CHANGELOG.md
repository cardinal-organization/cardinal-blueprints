# Changelog

All notable changes to the blueprint registry. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/): the registry itself is versioned by
date-bound releases, individual blueprints by the image tag they pin.

## [Unreleased] — 2026-12-07

The release that turns the registry from "a pile of JSON" into something that
can be trusted: nothing shipped here installs a working default password any
more, the broken templates install again, and CI keeps both properties.

### Security

- **Removed every hardcoded credential.** 17 templates and all example stacks
  shipped working passwords (`root123`, `admin123`, `pass456`, `cache123`,
  `cloud123`, `wp_pass123`, `vpn_admin123`, `rcon123`, `secret123`). Password and
  token values are now empty, so `cardinal blueprint install` prompts for them
  instead of quietly deploying a known password with `-y`.
- Example stacks read `${VAR}` from `examples/.env` (git-ignored) or the
  environment; `examples/.env.example` documents every variable.
- `wireguard` no longer uses `network: host`; it runs on the bridge network with
  only `NET_ADMIN` (no `SYS_MODULE`, no published ports that were ignored).
- `scripts/validate.py` and CI reject known default passwords, `SYS_MODULE`,
  `privileged`, `committed .env` files and unpinned registry sources.

### Fixed

- `redis-7`: `REDIS_PASSWORD` was ignored by the Redis image, so the container
  started without any password despite the advertised one. The template now runs
  `redis-server` with AOF, an LRU memory policy and protected mode, and documents
  the `--requirepass` flag.
- `wireguard`: rewritten for wg-easy **15** (`ghcr.io/wg-easy/wg-easy:15`). The
  v14 `PASSWORD` / `WG_HOST` / `WG_POST_UP` variables no longer exist and were
  silently ignored; `/lib/modules` is mounted read-only, and the admin account is
  created in the web UI on first visit.
- `cs2-server`: used the Counter-Strike: **GO** image (`cm2network/csgo`) for a
  CS2 blueprint and CS:GO-era variables. Now `joedwards32/cs2` with the
  documented `CS2_*` variables, a server token field and the CSTV port.
- `node-app`: `node /app/index.js` ran against an empty named volume, so the
  container crash-looped. It now runs a dependency-free placeholder server and
  explains how to replace it.
- `wordpress`: pointed `WORDPRESS_DB_HOST` at a `db` container that does not
  exist in a single-container install (the `WORDPRESS_CONFIG_EXTRA` workaround was
  broken too). The variables are now empty and the description points at the
  `wordpress-mysql` stack.
- `valheim-server`, `terraria-server`: broken volume paths (missing the config
  directory, `/world` instead of `/config`).
- `palworld-server`: `MAX_PLAYERS` is not the variable the image reads (`PLAYERS`).
- `adguard-home`, `filebrowser`, `grafana`, `nginx`, `nextcloud`, `prometheus`
  and the examples: host-port collisions on `8080` / `3000` / `7777` spread out
  (`8081`–`8085`, `3001`–`3004`).
- Examples referenced files that did not exist (`./app`, `./nginx.conf`,
  `./prometheus.yml`, `./site`, `./bot`, `./api`, `./worker`, `./backups`).
  Those placeholder services now ship in `examples/`.
- `traefik-whoami`: mounted `/var/run/docker.sock` and used the Docker provider,
  which cannot work without a Docker daemon. It now uses Traefik's file provider.
- `minecraft-backup`: the backup command used `$(date …)` inside a `command`
  that cardinal does not run through a shell.

### Added

- `gitea`, `vaultwarden`, `prometheus`, `ntfy` blueprints (31 total).
- `scripts/build_registry.py` — `registry.json` and the README tables are
  generated from the templates (`--check` for CI).
- `scripts/validate.py` — schema, security, port/volume, `command` and example
  validation, used by CI and `CONTRIBUTING.md`.
- GitHub Actions workflow `validate.yml` (registry sync, secrets, README links),
  PR template and issue forms.
- `LICENSE` (Apache-2.0, matching the cardinal runtime), `CONTRIBUTING.md`,
  `SECURITY.md`, `CHANGELOG.md`, `.gitignore`.
- A generated *Port map* section and a *Security first* section in the README.

### Changed

- Image tags pinned: `postgres:16-alpine`, `mysql:8.4`, `mariadb:11`,
  `mongo:7`, `redis:7.4-alpine`, `clickhouse-server:24.8`, `couchdb:3.3`,
  `grafana/grafana:11.2`, `nextcloud:30-apache`, `wordpress:6.7-apache`,
  `nginx:1.27-alpine`, `caddy:2-alpine`, `ghost:5-alpine`,
  `jellyfin/jellyfin:10.10`, `louislam/uptime-kuma:1.23`,
  `filebrowser/filebrowser:v2.31.2`, `adguard/adguardhome:v0.107.54`,
  `teamspeak:3.13.7`, `itzg/minecraft-server:java21`, `prom/prometheus:v2.54`.
  Game-server images whose upstream publishes no versions stay on `latest` and
  the validator reports them as warnings.
- `mysql-8` / `postgres-16` / `mariadb-11` / `mongodb-7` / `clickhouse` create a
  dedicated database and non-root user by default instead of `root`.
- Documentation: the README now documents what cardinal actually does
  (`command` is not a shell, `env` is a JSON string, `host` network ignores
  ports) instead of the older Docker-compose assumptions.

### Known limits

- Blueprints are fetched from `main`, so an install always takes the newest
  revision; pin a fork (`cardinal blueprint repo add`) if you need frozen
  templates.
- `wireguard`, `adguard-home` (port 53) and the game servers need host-level
  ports that may already be in use; the installer bumps them, but external
  firewall documentation may not match.
- Nothing here configures TLS or authentication. See `SECURITY.md`.

## [0.1.0] — 2026-10

- Initial registry: 27 single-container blueprints, 11 cardinal stacks and 2
  compose-style examples, README with schema and troubleshooting.
