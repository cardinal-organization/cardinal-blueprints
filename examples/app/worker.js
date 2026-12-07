// Queue worker for examples/redis-queue-worker.toml.
// Deliberately dependency-free: it demonstrates the layout, not a real queue.
const REDIS_HOST = process.env.REDIS_HOST || "redis";
const REDIS_PORT = process.env.REDIS_PORT || "6379";

console.log(`worker connected to redis at ${REDIS_HOST}:${REDIS_PORT} (example only)`);
setInterval(() => console.log(`worker heartbeat ${new Date().toISOString()}`), 30000);
