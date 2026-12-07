"""Placeholder queue worker for examples/redis-queue-worker.toml."""
import os
import time

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")

print(f"worker -> redis {REDIS_HOST}:{REDIS_PORT}", flush=True)
while True:
    print(f"worker heartbeat {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    time.sleep(30)
