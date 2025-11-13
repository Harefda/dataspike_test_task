"""Result writer service for saving company data to files."""

import csv
import logging

from ..models import Company

logger = logging.getLogger(__name__)


class ResultWriter:
    """Writes company data to various output formats."""

    def __init__(self, file_path: str = "fsc_companies_ner.csv"):
        """
        Initialize result writer.

        Args:
            file_path: Path to output CSV file
        """
        self.file_path = file_path

    async def write_results(self, companies: list[Company]) -> str:
        """
        Write companies to CSV file.

        Args:
            companies: List of Company models

        Returns:
            Path to created CSV file
        """
        if not companies:
            logger.warning("No companies to write")
            return self.file_path

        fieldnames = list(companies[0].to_dict().keys())
        
        with open(self.file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(company.to_dict() for company in companies)

        logger.info(f"Written {len(companies)} companies to {self.file_path}")
        return self.file_path
