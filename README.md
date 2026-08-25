# cardinal Blueprints

> Ready-to-deploy container templates for [cardinal](https://github.com/animesao/cardinal) — lightweight, no-daemon container runtime (~5 MB static binary).

[![Registry](https://img.shields.io/badge/registry-27%20blueprints-blue?style=flat-square)](registry.json)
[![cardinal](https://img.shields.io/badge/runtime-cardinal-00ADD8?style=flat-square&logo=go)](https://github.com/animesao/cardinal)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Org](https://img.shields.io/badge/org-cardinal--organization-black?style=flat-square&logo=github)](https://github.com/cardinal-organization)

Official registry: `https://raw.githubusercontent.com/cardinal-organization/cardinal-blueprints/main/registry.json` • branch `main`

---

## Quick Start

```bash
# List all available blueprints (fetches from all configured repos)
cardinal blueprint list
cardinal blueprint ls

# Show details + manual `cardinal run` equivalent
cardinal blueprint info nginx
cardinal blueprint info postgres-16
cardinal blueprint info valheim-server

# Install a blueprint (pulls image, resolves ports, prompts for env)
cardinal blueprint install nginx
cardinal blueprint install minecraft-server
cardinal blueprint install nextcloud --name my-cloud -y

# Override resources / env at install time
cardinal blueprint install redis-7 --memory 512m --cpus 1 -e REDIS_PASSWORD=secret -y

# Manage extra registries
cardinal blueprint repo list
cardinal blueprint repo add myuser/my-blueprints --branch main
cardinal blueprint repo remove myuser/my-blueprints
```

> **Legacy migration:** configs from `dck` / `animesao/dck-blueprints` / `animesao/cardinal-blueprints` and empty/corrupted `~/.cardinal/blueprint-repos.json` are auto-migrated to `cardinal-organization/cardinal-blueprints` (see `cmd/blueprint_repo.go:41-108`). If you still see `parse error` with HTML preview — check `cardinal blueprint repo list` and connectivity to `raw.githubusercontent.com`.
> Manual fix: `rm ~/.cardinal/blueprint-repos.json && cardinal blueprint list`.

---

## Available Blueprints (27)

### 🗄️ Databases (7)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [clickhouse](clickhouse.template.json) | `clickhouse/clickhouse-server:latest` | Column-oriented analytics database | `clickhouse.template.json` |
| [couchdb](couchdb.template.json) | `couchdb:3` | CouchDB 3 with persistent JSON document storage | `couchdb.template.json` |
| [mariadb-11](mariadb-11.template.json) | `mariadb:11` | MariaDB 11 with persistent storage | `mariadb-11.template.json` |
| [mongodb-7](mongodb-7.template.json) | `mongo:7` | MongoDB 7 with persistent storage | `mongodb-7.template.json` |
| [mysql-8](mysql-8.template.json) | `mysql:8` | MySQL 8 with persistent storage | `mysql-8.template.json` |
| [postgres-16](postgres-16.template.json) | `postgres:16` | PostgreSQL 16 with persistent storage | `postgres-16.template.json` |
| [redis-7](redis-7.template.json) | `redis:7-alpine` | Redis 7 in-memory cache with persistence | `redis-7.template.json` |

### 🎮 Games (7)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [cs2-server](cs2-server.template.json) | `cm2network/csgo:latest` | Counter-Strike 2 dedicated server via SteamCMD | `cs2-server.template.json` |
| [minecraft-server](minecraft-server.template.json) | `itzg/minecraft-server:latest` | Minecraft Java Edition with persistent world | `minecraft-server.template.json` |
| [palworld-server](palworld-server.template.json) | `thijsvanloef/palworld-server-docker:latest` | Palworld dedicated server with persistent save | `palworld-server.template.json` |
| [rust-server](rust-server.template.json) | `didstopia/rust-server:latest` | Rust dedicated server via SteamCMD | `rust-server.template.json` |
| [satisfactory-server](satisfactory-server.template.json) | `wolveix/satisfactory-server:latest` | Satisfactory dedicated server with persistent save | `satisfactory-server.template.json` |
| [terraria-server](terraria-server.template.json) | `beardedio/terraria:latest` | Terraria dedicated server with persistent world | `terraria-server.template.json` |
| [valheim-server](valheim-server.template.json) | `lloesche/valheim-server:latest` | Valheim dedicated server with persistent world | `valheim-server.template.json` |

### 🌐 Web (6)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [caddy](caddy.template.json) | `caddy:alpine` | Caddy web server with auto-HTTPS | `caddy.template.json` |
| [filebrowser](filebrowser.template.json) | `filebrowser/filebrowser:latest` | Web-based file manager with authentication | `filebrowser.template.json` |
| [ghost](ghost.template.json) | `ghost:latest` | Ghost blogging platform | `ghost.template.json` |
| [nginx](nginx.template.json) | `nginx:alpine` | Nginx web server with custom config | `nginx.template.json` |
| [node-app](node-app.template.json) | `node:22-alpine` | Node.js 22 application template | `node-app.template.json` |
| [wordpress](wordpress.template.json) | `wordpress:latest` | WordPress with persistent content | `wordpress.template.json` |

### 📊 Monitoring (2)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [grafana](grafana.template.json) | `grafana/grafana:latest` | Dashboards and observability platform | `grafana.template.json` |
| [uptime-kuma](uptime-kuma.template.json) | `louislam/uptime-kuma:latest` | Self-hosted website monitoring | `uptime-kuma.template.json` |

### 🌐 Network (2)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [adguard-home](adguard-home.template.json) | `adguard/adguardhome:latest` | Network-wide DNS filtering for ads/trackers | `adguard-home.template.json` |
| [wireguard](wireguard.template.json) | `weejewel/wg-easy:latest` | WireGuard VPN with web admin (needs `NET_ADMIN`, `host` network) | `wireguard.template.json` |

### 🎙️ Voice (1)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [teamspeak-3](teamspeak-3.template.json) | `teamspeak:latest` | TeamSpeak 3 voice server | `teamspeak-3.template.json` |

### ☁️ Storage (1)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [nextcloud](nextcloud.template.json) | `nextcloud:latest` | Self-hosted cloud storage & collaboration | `nextcloud.template.json` |

### 🎬 Media (1)
| Blueprint | Image | Description | File |
|-----------|-------|-------------|------|
| [jellyfin](jellyfin.template.json) | `jellyfin/jellyfin:latest` | Free and open-source media streaming | `jellyfin.template.json` |

---

## Examples — Multi-container stacks

> Complete stacks ready to run with `cardinal up -f examples/<name>.toml`. Shows how services connect via bridge `cardinal0` (`10.0.2.0/24`) or `depends_on` healthchecks.

| Stack | Services | Description |
|-------|----------|-------------|
| [wordpress-mysql](examples/wordpress-mysql.toml) | WordPress + MySQL 8 | Blog with persistent DB and content |
| [nextcloud-postgres](examples/nextcloud-postgres.toml) | Nextcloud + PostgreSQL 16 | Cloud storage with DB backend |
| [node-postgres-app](examples/node-postgres-app.toml) | Node.js + PostgreSQL 16 | Web app + database + healthcheck |
| [python-bot-postgres](examples/python-bot-postgres.toml) | Python bot + PostgreSQL + Redis | Telegram/Discord bot with DB and cache |
| [nginx-node-reverse-proxy](examples/nginx-node-reverse-proxy.toml) | Node.js + Nginx | App behind reverse proxy |
| [grafana-prometheus](examples/grafana-prometheus.toml) | Grafana + Prometheus | Monitoring and observability |
| [lemp-stack](examples/lemp-stack.toml) | Nginx + PHP 8.2 + MariaDB | Classic LEMP web stack |
| [redis-queue-worker](examples/redis-queue-worker.toml) | Redis + API + Worker | Queue-based async processing |
| [traefik-whoami](examples/traefik-whoami.toml) | Traefik + 2× whoami | Reverse proxy with label-based routing |
| [minecraft-backup](examples/minecraft-backup.toml) | Minecraft + Backup | Game server with periodic backups |
| [full-reference](examples/full-reference.toml) | All options | Every `cardinal.toml` field documented |
| [wordpress-mysql-compose](examples/wordpress-mysql-compose.yml) | WordPress + MySQL 8 | Compose-compatible YAML variant |
| [node-postgres-compose](examples/node-postgres-compose.yml) | Node.js + PostgreSQL | Compose-compatible YAML variant |

```bash
# Run any stack
cardinal up -f examples/wordpress-mysql.toml

# Start only one service from the stack
cardinal up -f examples/wordpress-mysql.toml db

# Stop and remove all from this file
cardinal down -f examples/wordpress-mysql.toml

# Remove ALL containers regardless of file
cardinal down -a

# Same stacks also work with cardinal.toml / compose naming conventions
```

---

## Repository Structure

```
cardinal-blueprints/
├── registry.json                 # index — name → {image, file, category, description}
├── *.template.json               # 27 single-container blueprints
│   ├── postgres-16.template.json
│   ├── redis-7.template.json
│   ├── nginx.template.json
│   ├── minecraft-server.template.json
│   ├── wireguard.template.json   # with cap_add + host network
│   └── ...
└── examples/                     # 13 multi-container stacks
    ├── wordpress-mysql.toml
    ├── nextcloud-postgres.toml
    ├── full-reference.toml       # all fields documented
    └── *.toml / *.yml
```

`registry.json` is fetched as `https://raw.githubusercontent.com/cardinal-organization/cardinal-blueprints/main/registry.json` and each `file` as `…/main/<file>`. Custom repos use the same layout.

---

## Blueprint Schema

Each `*.template.json` is a `templateJSON` (`cmd/blueprint.go:41-56`):

```json
{
  "name": "my-service",
  "category": "web",
  "description": "Short description",
  "image": "nginx",
  "tag": "alpine",
  "command": "",
  "env": "[{\"key\":\"VAR\",\"value\":\"val\"}]",
  "ports": "8080:80/tcp,443:443/tcp",
  "volumes": "myvol:/data,./host:/container:ro",
  "memory": "512m",
  "cpus": "1.0",
  "restart": "always",
  "cap_add": "NET_ADMIN,SYS_MODULE",
  "network": "bridge"
}
```

| Field | Required | Example | Notes |
|-------|----------|---------|-------|
| `name` | yes | `nginx` | Matches key in `registry.json` and filename prefix |
| `category` | yes | `web` / `databases` / `games` / `monitoring` / `network` / `voice` / `storage` / `media` | Used for `cardinal blueprint list` grouping |
| `description` | yes | `Nginx web server...` | Shown in list/info |
| `image` | yes | `nginx` | Without tag — tag is separate field; registry concatenates as `image:tag` |
| `tag` | yes | `alpine` / `16` / `latest` | |
| `command` | no | `redis-server --appendonly yes` | Overrides image CMD |
| `env` | no | JSON string array `[{"key":"K","value":"V"}]` | Parsed, promptable, overridable with `-e` |
| `ports` | no | `8080:80/tcp,3000:3000/tcp` | `host:container[/proto]` — auto-resolves conflicts |
| `volumes` | no | `pg_data:/var/lib/postgresql/data` | `name:/path` or `host:/container[:ro]` |
| `memory` | no | `512m` / `2g` | `cardinal run --memory` |
| `cpus` | no | `0.5` / `2.0` | `cardinal run --cpus` |
| `restart` | no | `always` / `unless-stopped` / `on-failure` / `no` | Default `always` for blueprints |
| `cap_add` | no | `NET_ADMIN` | Enables IP forwarding/UFW rules on install |
| `network` | no | `host` / `bridge` / `none` | `wireguard` uses `host` |

**Conventions:**
- Filenames = `<name>.template.json` (e.g. `postgres-16.template.json`, `mysql-8.template.json`).
- Port conflicts are auto-bumped at install; `cardinal port add/remove` can change them later.
- Env vars containing `HOST`/`DOMAIN`/`IP`/`URL` auto-suggest public IP.

---

## Adding a Blueprint

1. Create `<name>.template.json` following the schema above.
2. Add entry to `registry.json`:
   ```json
   "my-service": {
     "name": "my-service",
     "category": "web",
     "description": "My cool service",
     "image": "myorg/my-service:latest",
     "file": "my-service.template.json"
   }
   ```
3. Validate locally:
   ```bash
   python3 -m json.tool registry.json > /dev/null && echo "registry ok"
   for f in *.template.json; do python3 -m json.tool "$f" > /dev/null && echo "$f ok"; done
   # optional mimics cardinal fetch:
   python3 -c "import json; d=json.load(open('registry.json')); assert d['base_url'].startswith('https://raw.githubusercontent.com/cardinal-organization/')"
   ```
4. Submit PR to `cardinal-organization/cardinal-blueprints`.

> Keep `registry.json` blueprints sorted alphabetically by key for clean diffs.

---

## Validation

```bash
# JSON syntax + registry ↔ files consistency
python3 << 'PY'
import json, pathlib, sys
reg=json.load(open("registry.json"))
assert reg["version"]==1
assert reg["base_url"]=="https://raw.githubusercontent.com/cardinal-organization/cardinal-blueprints/main"
assert "dck" not in reg["description"]
for k,v in reg["blueprints"].items():
    assert v["name"]==k, k
    p=pathlib.Path(v["file"])
    assert p.exists(), f"missing {v['file']} for {k}"
    tpl=json.load(open(p))
    assert tpl["name"]==k, f"{p} name mismatch"
    assert "dck" not in json.dumps(tpl), f"dck remains in {p}"
print(f"OK: {len(reg['blueprints'])} blueprints, all files present, no dck remnants")
PY

# Full-reference stack is cardinal-branded
grep -q "cardinal Minecraft" minecraft-server.template.json && echo "branding ok"
grep -q "cardinal full reference" examples/full-reference.toml && echo "example ok"
```

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Error fetching blueprint registry: failed to fetch from all repositories: official: parse error ... preview: "<!doctype html>..."` | Legacy `~/.cardinal/blueprint-repos.json` still points to `animesao/dck-blueprints` / `dck-organization/...` (404 HTML) or GitHub rate limit / proxy | `cardinal blueprint repo list` → if legacy URL → `cardinal blueprint repo remove official && cardinal blueprint repo add cardinal-organization/cardinal-blueprints` or `rm ~/.cardinal/blueprint-repos.json && cardinal blueprint list`. Code auto-migrates on next load (fixed in `cardinal v2.0.2` — `fetchURL` now uses `curl -fsSL` with proper error, plus preview/hint). |
| `empty response` | No network / DNS | Check `curl -fsSL https://raw.githubusercontent.com/cardinal-organization/cardinal-blueprints/main/registry.json` |
| Port already in use | Host port taken | Installer auto-bumps; confirm with `cardinal ps` and adjust via `cardinal port add/remove` |

---

## Categories

| Category | Count | Examples |
|----------|-------|----------|
| Databases | 7 | postgres-16, mysql-8, redis-7, mongodb-7, mariadb-11, clickhouse, couchdb |
| Games | 7 | minecraft-server, valheim-server, palworld-server, rust-server, cs2-server, terraria-server, satisfactory-server |
| Web | 6 | nginx, caddy, ghost, wordpress, node-app, filebrowser |
| Monitoring | 2 | grafana, uptime-kuma |
| Network | 2 | adguard-home, wireguard |
| Voice | 1 | teamspeak-3 |
| Storage | 1 | nextcloud |
| Media | 1 | jellyfin |
| **Total** | **27** | |

---

## Related

- **Runtime:** [animesao/cardinal](https://github.com/animesao/cardinal) — `cardinal run`, `cardinal up/down`, `cardinal blueprint`, `cardinal system df`, etc.
- **Org:** [cardinal-organization](https://github.com/cardinal-organization) — `cardinal-blueprints` is the official `blueprint` repo for `cardinal blueprint list`.
- **Wings/Panel:** [cardinal-wings](https://github.com/animesao/cardinal-wings) — REST agent for remote management.

## Contributing

PRs welcome — keep templates minimal, use official upstream images, set sensible `memory`/`cpus`, use named volumes for persistence, prefer `always` restart. For game servers include useful `env` defaults (MOTD = `Welcome to cardinal Minecraft!`, server names = `cardinal ...`).

## License

MIT — same as [animesao/cardinal](https://github.com/animesao/cardinal/blob/main/LICENSE). Contributions are under the same license.

