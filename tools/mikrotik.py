"""Minimal MikroTik RouterOS v7 REST API client.

RouterOS REST API maps CLI paths to URLs:
    /interface/print            -> GET    /rest/interface
    /interface/vlan/add         -> PUT    /rest/interface/vlan          (JSON body)
    /interface/set ether2 ...   -> PATCH  /rest/interface/<.id>
    /interface/vlan/remove      -> DELETE /rest/interface/vlan/<.id>
    any command (monitor etc.)  -> POST   /rest/<path>/<command>       (JSON body)

Docs: https://help.mikrotik.com/docs/display/ROS/REST+API
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import requests
import urllib3
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class MikroTikError(RuntimeError):
    pass


class MikroTik:
    def __init__(
        self,
        host: str | None = None,
        user: str | None = None,
        password: str | None = None,
        scheme: str | None = None,
        verify_tls: bool | str | None = None,
        timeout: float = 10.0,
    ) -> None:
        self.host = host or os.environ["MT_HOST"]
        self.scheme = scheme or os.getenv("MT_SCHEME", "https")
        self.base = f"{self.scheme}://{self.host}/rest"
        self.timeout = timeout
        self.session = requests.Session()
        self.session.auth = (user or os.environ["MT_USER"], password or os.environ["MT_PASS"])
        if verify_tls is None:
            v = os.getenv("MT_VERIFY_TLS", "false").strip()
            verify_tls = {"true": True, "false": False}.get(v.lower(), v)  # path to CA file also allowed
        self.session.verify = verify_tls
        if verify_tls is False:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # ---- low level -------------------------------------------------------
    def _request(self, method: str, path: str, body: dict | None = None) -> Any:
        url = f"{self.base}/{path.strip('/')}"
        try:
            r = self.session.request(method, url, json=body, timeout=self.timeout)
        except requests.RequestException as e:
            raise MikroTikError(f"{method} {path}: connection failed: {e}") from e
        if r.status_code >= 400:
            try:
                detail = r.json()
            except ValueError:
                detail = r.text
            raise MikroTikError(f"{method} {path}: HTTP {r.status_code}: {detail}")
        return r.json() if r.content else None

    def get(self, path: str, **query: str) -> Any:
        if query:
            qs = "&".join(f"{k}={v}" for k, v in query.items())
            path = f"{path}?{qs}"
        return self._request("GET", path)

    def add(self, path: str, body: dict) -> Any:
        return self._request("PUT", path, body)

    def set(self, path: str, item_id: str, body: dict) -> Any:
        return self._request("PATCH", f"{path}/{item_id}", body)

    def remove(self, path: str, item_id: str) -> Any:
        return self._request("DELETE", f"{path}/{item_id}")

    def cmd(self, path: str, body: dict | None = None) -> Any:
        return self._request("POST", path, body or {})

    # ---- helpers ---------------------------------------------------------
    def find(self, path: str, **match: str) -> list[dict]:
        """Return items in `path` whose fields equal all given values."""
        items = self.get(path)
        return [i for i in items if all(str(i.get(k)) == str(v) for k, v in match.items())]

    def find_one(self, path: str, **match: str) -> dict | None:
        found = self.find(path, **match)
        return found[0] if found else None

    def export(self) -> str:
        """Return `/export` output as text (RouterOS 7.x /execute as-string)."""
        # sensitive values (passwords, keys) are hidden unless `show-sensitive` is given
        res = self.cmd("execute", {"script": "/export terse", "as-string": ""})
        text = (res.get("ret", "") if isinstance(res, dict) else str(res)).replace("\r\n", "\n")
        if not text.startswith("#"):  # script errors come back as plain text, not HTTP errors
            raise MikroTikError(f"export failed: {text[:200]}")
        return text

    def identity(self) -> str:
        return self.get("system/identity").get("name", "?")
