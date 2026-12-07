"""Placeholder bot for examples/python-bot-postgres.toml.

Reads DB/Redis settings from the environment (see the stack file) and prints a
heartbeat, so the container stays up and the wiring is visible in `cardinal logs`.
Replace the loop with your aiogram / discord.py client.
"""
import os
import time

DB_HOST = os.getenv("DB_HOST", "db")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
TOKEN = os.getenv("BOT_TOKEN", "")

if not TOKEN:
    print("BOT_TOKEN is not set — running in demonstration mode", flush=True)

print(f"bot -> postgres {DB_HOST}:5432, redis {REDIS_HOST}:6379", flush=True)
while True:
    print(f"bot heartbeat {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    time.sleep(30)
