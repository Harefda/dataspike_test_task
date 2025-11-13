"""Data processing service for cleaning and validating extracted data."""

import asyncio
import logging

from ..models import Company
from .data_cleaners import DataCleaningEngine

logger = logging.getLogger(__name__)


class DataProcessor:
    """Processes and validates extracted company data."""

    def __init__(self):
        """Initialize data processor with cleaning engine."""
        self.cleaning_engine: DataCleaningEngine = DataCleaningEngine()

    async def process_single_record(
        self,
        raw_text: str,
        entities: dict[str, list[str]]
    ) -> Company:
        """
        Process a single company record with validated data.

        Args:
            raw_text: Original company text
            entities: Dictionary of extracted entities by type

        Returns:
            Company model with processed and validated data
        """
        # Clean all entities using specialized validators
        processed = self.cleaning_engine.clean_entities(entities, raw_text)

        # Get company name (first part before comma)
        name = raw_text.split(',')[0].strip()

        # Extract fields from processed data
        normalized_phones = processed['phone']
        sanitized_emails = processed['emails']
        valid_addresses = processed['street_address']
        street = valid_addresses[0] if valid_addresses else None
        
        postcodes = processed['postal_code']
        postcode = postcodes[0] if postcodes else None

        city_value = processed['city'][0] if processed['city'] else None
        country_value = processed['country'][0] if processed['country'] else None
        website_list = processed['site']

        return Company(
            company_name=name,
            telephone_numbers=normalized_phones,
            emails=sanitized_emails,
            websites=website_list,
            street_address=street,
            city=city_value,
            country=country_value,
            postal_code=postcode,
        )

    async def process_all_records(
        self,
        raw_records: list[str],
        entities_list: list[dict[str, list[str]]]
    ) -> list[Company]:
        """
        Process multiple company records concurrently.

        Args:
            raw_records: List of raw company texts
            entities_list: List of extracted entities dictionaries

        Returns:
            List of Company models
        """
        tasks = [
            self.process_single_record(record, entities)
            for record, entities in zip(raw_records, entities_list)
        ]

        processed = await asyncio.gather(*tasks)
        logger.info(f"Processed {len(processed)} company records")
        return processed

