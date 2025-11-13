"""Extraction pipeline orchestrator."""

import logging

from ..config import Settings
from ..models import Company
from .web_fetcher import WebFetcher
from .entity_recognizer import EntityRecognizer
from .data_processor import DataProcessor
from .result_writer import ResultWriter

logger = logging.getLogger(__name__)


class ExtractionPipeline:
    """Orchestrates the entire extraction pipeline."""

    def __init__(self, config: Settings):
        """
        Initialize extraction pipeline.

        Args:
            config: Application configuration
        """
        self.config = config
        self.fetcher = WebFetcher(config)
        self.recognizer = EntityRecognizer(config)
        self.processor = DataProcessor()
        self.writer = ResultWriter(config.output_file or "output/result.csv")

    async def execute(self) -> list[Company]:
        """
        Execute the complete extraction pipeline.

        Returns:
            List of Company models with extracted and processed data
        """
        try:
            # Stage 1: Fetch raw records from website
            async with self.fetcher:
                raw_records = await self.fetcher.get_raw_records()

            # Stage 2: Recognize entities in all records
            logger.info("Recognizing entities in records...")
            entities_list = await self.recognizer.recognize_all_entities(raw_records)

            # Stage 3: Process records with validated data
            logger.info("Processing records with validated data...")
            companies = await self.processor.process_all_records(raw_records, entities_list)

            # Stage 4: Write results to file
            logger.info("Writing results to file...")
            output_path = await self.writer.write_results(companies)

            logger.info(f"Pipeline completed: {len(companies)} companies extracted")
            logger.info(f"Results saved to: {output_path}")

            return companies

        except Exception as e:
            logger.error(f"Pipeline error: {e}", exc_info=True)
            raise
        finally:
            self.recognizer.release_resources()

