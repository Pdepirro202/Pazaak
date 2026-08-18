#!/usr/bin/env python3
"""
Register the /pazaak slash command with Discord.

Run once (or again whenever you change the command definition).
Uses only the Python standard library — no pip install needed.

USAGE:
    1. Fill in APPLICATION_ID and BOT_TOKEN below (or set them as environment
       variables DISCORD_APPLICATION_ID and DISCORD_BOT_TOKEN).
    2. For instant testing in one server, also set GUILD_ID (right-click the
       server in Discord with Developer Mode on -> Copy Server ID).
       Leave GUILD_ID empty ("") to register GLOBALLY (all servers, but it can
       take up to ~1 hour to appear).
    3. python3 register_pazaak_command.py

Keep BOT_TOKEN secret. Prefer environment variables over hardcoding it.
"""

import json
import os
import sys
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# CONFIG — fill these in (or use the matching environment variables)
# ---------------------------------------------------------------------------
APPLICATION_ID = os.environ.get("DISCORD_APPLICATION_ID", "YOUR_APPLICATION_ID")
BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "YOUR_BOT_TOKEN")
# Set a server ID for instant, guild-scoped registration; "" = global.
GUILD_ID = os.environ.get("DISCORD_GUILD_ID", "YOUR_SERVER_ID")

API_BASE = "https://discord.com/api/v10"

# ---------------------------------------------------------------------------
# Command definition — must match what the n8n workflow reads:
#   option "opponent" -> "computer" (vs CPU) or "user" (vs another player)
# ---------------------------------------------------------------------------
COMMAND = {
    "name": "pazaak",
    "description": "Play a game of Pazaak",
    "type": 1,  # CHAT_INPUT (slash command)
    "options": [
        {
            "type": 3,  # STRING
            "name": "opponent",
            "description": "Who do you want to play against?",
            "required": True,
            "choices": [
                {"name": "Computer", "value": "computer"},
                {"name": "Another user", "value": "user"},
            ],
        }
    ],
}


def build_url() -> str:
    if GUILD_ID and GUILD_ID != "YOUR_SERVER_ID":
        return f"{API_BASE}/applications/{APPLICATION_ID}/guilds/{GUILD_ID}/commands"
    return f"{API_BASE}/applications/{APPLICATION_ID}/commands"


def main() -> int:
    if APPLICATION_ID in ("", "YOUR_APPLICATION_ID"):
        print("ERROR: Set APPLICATION_ID (or DISCORD_APPLICATION_ID env var).")
        return 1
    if BOT_TOKEN in ("", "YOUR_BOT_TOKEN"):
        print("ERROR: Set BOT_TOKEN (or DISCORD_BOT_TOKEN env var).")
        return 1

    url = build_url()
    scope = "GUILD (instant)" if "/guilds/" in url else "GLOBAL (up to ~1h to appear)"
    print(f"Registering /pazaak as {scope} ...")
    print(f"POST {url}")

    data = json.dumps(COMMAND).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bot {BOT_TOKEN}")
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "PazaakRegistrar/1.0")

    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            print(f"SUCCESS (HTTP {resp.status})")
            try:
                parsed = json.loads(body)
                print(f"Command ID: {parsed.get('id')}  name: /{parsed.get('name')}")
            except json.JSONDecodeError:
                print(body)
            return 0
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"FAILED (HTTP {e.code})")
        print(err_body)
        if e.code == 401:
            print("Hint: 401 = bad/expired bot token.")
        elif e.code == 403:
            print("Hint: 403 = the bot lacks access. Make sure it was invited "
                  "with the 'applications.commands' scope.")
        elif e.code == 404:
            print("Hint: 404 = wrong APPLICATION_ID or GUILD_ID.")
        return 1
    except urllib.error.URLError as e:
        print(f"NETWORK ERROR: {e.reason}")
        return 1


if __name__ == "__main__":
    sys.exit(main())