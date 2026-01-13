import os
import time
import logging
import httpx
from typing import Optional, List, Dict, Any

from . import db

logger = logging.getLogger(__name__)

API_BASE = os.getenv("ALPHAGENOME_API_URL", "https://api.alphagenome.example/v1")
API_KEY = os.getenv("ALPHAGENOME_API_KEY")
AUTH_METHOD = os.getenv("ALPHAGENOME_AUTH_METHOD", "header")  # 'header' or 'query'
MAX_RETRIES = int(os.getenv("ALPHAGENOME_MAX_RETRIES", "3"))
BACKOFF_FACTOR = float(os.getenv("ALPHAGENOME_BACKOFF_FACTOR", "0.5"))
TIMEOUT = float(os.getenv("ALPHAGENOME_TIMEOUT", "10"))


class AlphaGenomeClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        auth_method: Optional[str] = None,
        max_retries: Optional[int] = None,
        backoff_factor: Optional[float] = None,
        timeout: Optional[float] = None,
    ):
        self.api_key = api_key or API_KEY
        self.api_base = api_base or API_BASE
        self.auth_method = (auth_method or AUTH_METHOD).lower()
        self.max_retries = max_retries if max_retries is not None else MAX_RETRIES
        self.backoff_factor = backoff_factor if backoff_factor is not None else BACKOFF_FACTOR
        self.timeout = timeout if timeout is not None else TIMEOUT
        self.client = httpx.Client(timeout=self.timeout)

    def _build_auth(self, params: dict, headers: dict):
        """Attach authentication to headers or query params depending on AUTH_METHOD."""
        if not self.api_key:
            return params, headers
        if self.auth_method == "query":
            params = dict(params)
            params["key"] = self.api_key
        else:
            headers = dict(headers)
            headers["Authorization"] = f"Bearer {self.api_key}"
        return params, headers

    @staticmethod
    def _parse_sequences_from_payload(payload: Any) -> List[Dict[str, Any]]:
        """Normalize various AlphaGenome payload shapes into a list of {id, sequence} dicts."""
        sequences = []

        def normalize_entry(e):
            if isinstance(e, str):
                return {"id": None, "sequence": e}
            if isinstance(e, dict):
                seq = e.get("sequence") or e.get("seq") or e.get("value") or ""
                sid = e.get("id") or e.get("name") or e.get("accession")
                return {"id": sid, "sequence": seq}
            return None

        if not payload:
            return []

        # Common top-level keys
        if isinstance(payload, dict):
            for key in ("sequences", "data", "results", "hits"):
                if key in payload and payload[key]:
                    items = payload[key]
                    if isinstance(items, dict) and "sequences" in items:
                        items = items["sequences"]
                    if isinstance(items, list):
                        for entry in items:
                            ne = normalize_entry(entry)
                            if ne and ne.get("sequence"):
                                sequences.append(ne)
                        return sequences
                    if isinstance(items, dict):
                        # maybe a single entry
                        ne = normalize_entry(items)
                        if ne and ne.get("sequence"):
                            sequences.append(ne)
                            return sequences
            # fallback: scan for any list values that look like sequences
            for k, v in payload.items():
                if isinstance(v, list) and v:
                    for entry in v:
                        ne = normalize_entry(entry)
                        if ne and ne.get("sequence"):
                            sequences.append(ne)
                    if sequences:
                        return sequences
        # If payload is a list at top-level
        if isinstance(payload, list):
            for entry in payload:
                ne = normalize_entry(entry)
                if ne and ne.get("sequence"):
                    sequences.append(ne)
            return sequences

        return sequences

    def fetch_gene(self, query: str) -> dict:
        """Fetch gene data from AlphaGenome with retries and backoff.
        Stores a raw JSON log in MongoDB and returns the parsed JSON response.
        Raises the last exception on repeated failure.
        """
        params = {"q": query}
        headers: dict = {}
        params, headers = self._build_auth(params, headers)
        url = f"{self.api_base.rstrip('/')}/genes"

        last_exc = None
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.debug("AlphaGenome request attempt %d: %s", attempt, url)
                resp = self.client.get(url, params=params, headers=headers)
                resp.raise_for_status()
                data = resp.json()

                # store raw log in MongoDB (async helper call scheduled)
                try:
                    import asyncio

                    coro = db.insert_raw_log("alphagenome", query, data)
                    try:
                        loop = asyncio.get_running_loop()
                    except RuntimeError:
                        loop = None

                    if loop and loop.is_running():
                        # schedule it on the existing loop
                        asyncio.create_task(coro)
                    else:
                        # no running loop available; run synchronously
                        asyncio.run(coro)
                except Exception as e:
                    logger.warning("Failed to insert raw log to DB: %s", e)

                # attach a normalized sequences list for convenience
                try:
                    seqs = self._parse_sequences_from_payload(data)
                    data["_normalized_sequences"] = seqs
                except Exception:
                    data["_normalized_sequences"] = []

                return data
            except (httpx.HTTPStatusError, httpx.RequestError) as exc:
                last_exc = exc
                logger.warning("AlphaGenome request failed (attempt %d/%d): %s", attempt, self.max_retries, exc)
                if attempt == self.max_retries:
                    logger.error("AlphaGenome request failed after %d attempts", self.max_retries)
                    raise
                # exponential backoff
                backoff = self.backoff_factor * (2 ** (attempt - 1))
                time.sleep(backoff)
        # if we exit loop without return, raise last exception
        if last_exc:
            raise last_exc
        raise RuntimeError("AlphaGenome fetch failed without exception")

    def test_query(self, query: str) -> dict:
        """A simple method to test connectivity and auth with a small sample query."""
        return self.fetch_gene(query)


# Convenience instance
client = AlphaGenomeClient()



