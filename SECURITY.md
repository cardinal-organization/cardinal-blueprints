# Security policy

## Reporting a vulnerability

Blueprints are container definitions, but they decide what runs on someone's
server. If you find a template, example or script in this repository that

* ships a credential that works out of the box,
* grants more privileges than the service needs (`SYS_MODULE`, `privileged`,
  `network: host` without a reason, writable host bind mounts),
* points at an image or registry that is not the official upstream,
* or would let a remote attacker reach the host,

please report it **privately**:

* GitHub → *Security* → *Report a vulnerability* (Security advisories), or
* open a minimal issue that says "security report, details on request" if
  advisories are unavailable.

Please do not publish a working exploit or a pull request that demonstrates the
issue before it is fixed. We aim to acknowledge reports within a few days and to
ship a fix or a documented workaround in the next release.

For vulnerabilities in the **cardinal runtime** itself, report them to
[animesao/cardinal](https://github.com/animesao/cardinal/security) instead.

## What this repository does *not* do

* It does not distribute images. Every blueprint pulls an upstream image from
  Docker Hub, `ghcr.io`, `quay.io` or `gcr.io`; the security of that image is
  the upstream project's responsibility. Pinning a tag keeps you on a known
  version but is not a signature check.
* It does not configure your firewall, TLS or authentication. Exposed ports
  (`README.md` → *Port map*) are reachable as soon as `cardinal blueprint
  install` finishes — put them behind a reverse proxy or a VPN if they are not
  meant to be public.

## Hardening defaults used here

* Passwords and tokens are **empty** in templates on purpose, so the installer
  prompts for them. Nothing in this repository is a working credential.
* Examples read secrets from `examples/.env` (`${VAR}`), which is git-ignored.
* Capabilities are only requested where the service cannot work without them
  (`NET_ADMIN` for WireGuard, `NET_RAW` for the ICMP-based monitoring tools).
* `network: host` is used only for WireGuard, and the template does not publish
  ports (they would be ignored).
* Images are pinned to a version tag wherever upstream publishes one.

## Before you expose a service

1. Set every password via `-e` or `examples/.env` — never leave a prompt default.
2. Change the service's own default admin account on first login (FileBrowser,
   Grafana, Nextcloud, …).
3. Keep database ports (`3306`, `5432`, `6379`, `27017`, `9000`) on the private
   bridge network and do not publish them unless you need remote access.
4. Run `cardinal ps` to see which host ports are actually published, and close
   the rest in your firewall.
