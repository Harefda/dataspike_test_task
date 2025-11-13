"""Web content fetcher for retrieving company data from FSC website."""

import logging
import aiohttp
from bs4 import BeautifulSoup

from ..config import Settings

logger = logging.getLogger(__name__)


class WebFetcher:
    """Fetches web content asynchronously and parses company records."""

    def __init__(self, config: Settings):
        """
        Initialize web fetcher.

        Args:
            config: Application configuration
        """
        self.config = config
        self._http_client: aiohttp.ClientSession | None = None

    async def __aenter__(self):
        """Async context manager entry."""
        self._http_client = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self._http_client:
            await self._http_client.close()

    async def download_page(self) -> str:
        """
        Download HTML content from target URL.

        Returns:
            HTML content as string

        Raises:
            aiohttp.ClientError: If request fails
        """
        if not self._http_client:
            self._http_client = aiohttp.ClientSession()

        logger.info('Downloading page content')
        try:
            async with self._http_client.get(
                self.config.target_url,
                headers=self.config.http_headers
            ) as response:
                response.raise_for_status()
                return await response.text()
        except aiohttp.ClientError as e:
            logger.error(f"Page download failed: {e}")
            raise

    async def get_raw_records(self) -> list[str]:
        """
        Retrieve raw company records from HTML page.

        Returns:
            List of strings, where each string contains raw data about one company
        """
        html_content = await self.download_page()
        parser = BeautifulSoup(html_content, "lxml")
        rows = parser.find_all("tr")[1:]  # Skip header row

        records = []
        for row in rows:
            cells = [cell.text for cell in row.find_all('td')]
            record_text = ", ".join(cells)
            if record_text.strip():
                records.append(record_text)

        logger.info(f"Retrieved {len(records)} raw company records")
        return records

