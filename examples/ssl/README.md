# TLS material

`examples/nginx-node-reverse-proxy.toml` mounts this directory read-only into
`/etc/nginx/ssl`. Put your certificate and key here:

```bash
cp /etc/letsencrypt/live/example.com/fullchain.pem cert.pem
cp /etc/letsencrypt/live/example.com/privkey.pem   key.pem
chmod 600 key.pem
```

Keys are intentionally **not** committed to this repository — the stack file
only references the path. For a quick local test:

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
  -subj "/CN=localhost" -keyout key.pem -out cert.pem
```
