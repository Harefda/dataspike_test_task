"""Entity recognition service using GLiNER models."""

import logging
import re
import asyncio
from concurrent.futures import ThreadPoolExecutor

from gliner import GLiNER

from ..config import Settings

logger = logging.getLogger(__name__)


class EntityRecognizer:
    """Recognizes named entities in text using GLiNER model."""

    def __init__(self, config: Settings):
        """
        Initialize entity recognizer.

        Args:
            config: Application configuration
        """
        self.config = config
        self._ner_model: GLiNER | None = None
        self._worker_pool = ThreadPoolExecutor(max_workers=1)

    async def load_model(self):
        """Load NER model asynchronously."""
        if self._ner_model is None:
            logger.info(f"Loading GLiNER model: {self.config.ner_model_name}")
            loop = asyncio.get_event_loop()
            self._ner_model = await loop.run_in_executor(
                self._worker_pool,
                GLiNER.from_pretrained,
                self.config.ner_model_name
            )
            logger.info("GLiNER model loaded")

    def _extract_emails_regex(self, text: str) -> list[str]:
        """Extract email addresses using regex as fallback."""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(pattern, text)
        return list(set(emails))

    def _extract_addresses_regex(self, text: str) -> list[str]:
        """Extract street addresses using regex patterns as fallback."""
        patterns = [
            r'\d+\s+[A-Za-z\s]+(?:Str\.?|Street|St\.?|Blvd\.?|Boulevard|Bul\.?|Avenue|Ave\.?)',
            r'[A-Za-z\s]+(?:Str\.?|Street|St\.?|Blvd\.?|Boulevard|Bul\.?|Avenue|Ave\.?)\s*\d*',
            r'\d+\s+[A-Za-z\s]+(?:ул\.|улица|бул\.|булевард)',
        ]
        addresses = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            addresses.extend([m.strip() for m in matches])
        return list(set(addresses))

    def _extract_websites_regex(self, text: str) -> list[str]:
        """Extract website URLs using regex patterns as fallback."""
        patterns = [
            r'https?://[^\s,]+',  # http:// or https://
            r'www\.[^\s,]+',  # www.example.com
            r'[a-zA-Z0-9][a-zA-Z0-9-]*[a-zA-Z0-9]*\.[a-zA-Z]{2,}[^\s,]*',  # example.com
        ]
        websites = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            websites.extend(matches)
        # Clean up
        websites = [w.rstrip('.,;') for w in websites]
        return list(set(websites))

    async def find_entities(self, text: str, entity_types: list[str]) -> list[dict]:
        """
        Find entities in text using NER model.

        Args:
            text: Text to analyze
            entity_types: List of entity type descriptions

        Returns:
            List of found entities with 'text' and 'label' keys
        """
        if self._ner_model is None:
            await self.load_model()
        
        if self._ner_model is None:
            raise RuntimeError("NER model not loaded")
        
        loop = asyncio.get_event_loop()
        nlp_model = self._ner_model
        found = await loop.run_in_executor(
            self._worker_pool,
            lambda: nlp_model.predict_entities(text, entity_types),
        )
        return found if found else []

    async def recognize_entities_in_record(self, record: str) -> dict[str, list[str]]:
        """
        Recognize all entities in a company record.

        Args:
            record: Company information record

        Returns:
            Dictionary with entity types as keys and lists of extracted values
        """
        email_results = await self.find_entities(
            record,
            entity_types=list(self.config.email_label.values()) if self.config.email_label else []
        )
        found_emails = [item['text'] for item in email_results] if email_results else []
        
        if not found_emails:
            found_emails = self._extract_emails_regex(record)
            logger.debug(f"Found {len(found_emails)} emails using regex fallback")

        other_results = await self.find_entities(
            record,
            entity_types=list(self.config.ner_labels.values()) if self.config.ner_labels else []
        )

        ner_labels = self.config.ner_labels or {}
        entity_map: dict[str, list[str]] = {key: [] for key in ner_labels}
        label_to_key = {v: k for k, v in ner_labels.items()}

        for result in other_results:
            key = label_to_key.get(result['label'])
            if key:
                entity_map[key].append(result['text'])

        if not entity_map.get('street_address'):
            regex_addresses = self._extract_addresses_regex(record)
            if regex_addresses:
                entity_map['street_address'].extend(regex_addresses)
                logger.debug(f"Found {len(regex_addresses)} addresses using regex fallback")

        if not entity_map.get('site'):
            regex_websites = self._extract_websites_regex(record)
            if regex_websites:
                entity_map['site'].extend(regex_websites)
                logger.debug(f"Found {len(regex_websites)} websites using regex fallback")

        entity_map['emails'] = found_emails

        return entity_map

    async def recognize_all_entities(self, records: list[str]) -> list[dict[str, list[str]]]:
        """
        Recognize entities in multiple records concurrently.

        Args:
            records: List of company information records

        Returns:
            List of entity dictionaries, one per input record
        """
        await self.load_model()

        tasks = [self.recognize_entities_in_record(record) for record in records]
        results = await asyncio.gather(*tasks)

        return results

    def release_resources(self):
        """Release resources."""
        if self._worker_pool:
            self._worker_pool.shutdown(wait=True)
