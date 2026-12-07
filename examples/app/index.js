// Minimal HTTP server used by examples/node-postgres-app.toml and full-reference.toml.
// Reads its database settings from the environment and exposes /health for the
// cardinal healthcheck defined in the stack file.
const http = require("http");

const PORT = Number(process.env.PORT || 3000);
const started = new Date().toISOString();

const routes = {
  "/": () => ({
    service: "cardinal-example-app",
    message: "Hello from cardinal",
    db: process.env.DB_HOST ? `${process.env.DB_HOST}:${process.env.DB_PORT || 5432}` : "not configured",
    started,
  }),
  "/health": () => ({ status: "ok", uptime: process.uptime() }),
};

const server = http.createServer((req, res) => {
  const path = (req.url || "/").split("?")[0];
  const handler = routes[path];
  if (!handler) {
    res.writeHead(404, { "content-type": "application/json" });
    res.end(JSON.stringify({ error: "not found" }));
    return;
  }
  res.writeHead(200, { "content-type": "application/json" });
  res.end(JSON.stringify(handler(), null, 2));
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(`example app listening on :${PORT}`);
});
