// Placeholder API for examples/redis-queue-worker.toml.
const http = require("http");

const PORT = Number(process.env.PORT || 3000);
const REDIS = `${process.env.REDIS_HOST || "redis"}:${process.env.REDIS_PORT || 6379}`;

http
  .createServer((req, res) => {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ service: "example-api", redis: REDIS, path: req.url }, null, 2));
  })
  .listen(PORT, "0.0.0.0", () => console.log(`api listening on :${PORT}, queue at ${REDIS}`));
