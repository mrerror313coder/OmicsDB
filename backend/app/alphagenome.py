import os
import httpx
from typing import Optional

from . import db

API_BASE = os.getenv("ALPHAGENOME_API_URL", "https://api.alphagenome.example/v1")
API_KEY = os.getenv("ALPHAGENOME_API_KEY")


class AlphaGenomeClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or API_KEY
        self.client = httpx.Client(timeout=10)

    def fetch_gene(self, query: str) -> dict:
        """Fetch gene data from AlphaGenome and store raw JSON in MongoDB.
        Returns the raw JSON response.
        """
        params = {"q": query}
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        url = f"{API_BASE}/genes"
        resp = self.client.get(url, params=params, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        # store raw log in MongoDB (async helper call scheduled)
        try:
            # insert_raw_log is async; schedule it on loop if present
            import asyncio

            loop = asyncio.get_event_loop()
            coro = db.insert_raw_log("alphagenome", query, data)
            if loop.is_running():
                asyncio.create_task(coro)
            else:
                loop.run_until_complete(coro)
        except Exception:
            # swallow DB logging errors; service should still return data
            pass
        return data


# Convenience instance
client = AlphaGenomeClient()