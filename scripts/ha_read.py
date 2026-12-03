#!/usr/bin/env python3
"""Bounded read-only helper for the Home Assistant REST API.

Stdlib only. Credentials are read from HA_URL / HA_TOKEN and never printed.
Only a small GET allowlist is supported; no retries, no redirects, no writes.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request

MAX_BYTES = 2_000_000
ENTITY_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
ALLOW_EXACT = {"/api/", "/api/config", "/api/services", "/api/states"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RuntimeError(f"redirect refused ({code})")


def allowed(path: str) -> bool:
    if path in ALLOW_EXACT:
        return True
    if path.startswith("/api/states/"):
        return bool(ENTITY_RE.match(path[len("/api/states/"):]))
    return False


def fetch(base: str, token: str, path: str) -> dict:
    if not allowed(path):
        raise ValueError(f"endpoint not in read allowlist: {path}")
    req = urllib.request.Request(base + path, headers={"Authorization": f"Bearer {token}"})
    opener = urllib.request.build_opener(NoRedirect)
    with opener.open(req, timeout=10) as resp:
        payload = resp.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise RuntimeError("response exceeds 2 MB bound")
    return json.loads(payload.decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Read-only Home Assistant REST queries with a strict GET allowlist."
    )
    ap.add_argument("command", choices=["get", "profile", "action-schema"])
    ap.add_argument("argument", nargs="?", help="GET path, or domain.service for action-schema")
    ap.add_argument("--compact", action="store_true", help="compact JSON output")
    args = ap.parse_args()

    if args.command == "get" and not args.argument:
        ap.error("get requires a path such as /api/config")
    if args.command == "action-schema" and not args.argument:
        ap.error("action-schema requires domain.service, e.g. light.turn_on")

    base = os.environ.get("HA_URL", "").rstrip("/")
    token = os.environ.get("HA_TOKEN", "")
    if not base or not token:
        print("ha_read: HA_URL and HA_TOKEN must be set in the environment (values are never echoed)",
              file=sys.stderr)
        return 2

    try:
        if args.command == "get":
            data = fetch(base, token, args.argument)
        elif args.command == "profile":
            data = {
                "config": fetch(base, token, "/api/config"),
                "services": fetch(base, token, "/api/services"),
            }
        else:
            services = fetch(base, token, "/api/services")
            parts = args.argument.split(".", 1)
            if len(parts) != 2 or not all(parts):
                raise ValueError("action-schema expects domain.service")
            domain, service = parts
            hit = None
            for entry in services:
                if entry.get("domain") == domain and service in (entry.get("services") or {}):
                    hit = entry["services"][service]
                    break
            if hit is None:
                raise ValueError(f"service not exposed by this instance: {args.argument}")
            data = {"domain": domain, "service": service, "schema": hit}
    except Exception as exc:
        print(f"ha_read: {exc}", file=sys.stderr)
        return 2

    opts = {"ensure_ascii": False}
    if not args.compact:
        opts["indent"] = 2
    print(json.dumps(data, **opts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
