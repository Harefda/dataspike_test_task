"""Main entry point for company information extraction."""

import asyncio
import logging
import os
from typing import List

from src.config import Settings
from src.models import Company
from src.services.extraction_pipeline import ExtractionPipeline

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_extraction() -> List[Company]:
    """
    Run the complete extraction process.

    Returns:
        List of Company models with extracted and processed data
    """
    # Ensure output directory exists
    os.makedirs("output", exist_ok=True)
    
    config = Settings()
    pipeline = ExtractionPipeline(config)
    
    return await pipeline.execute()


async def display_results(companies: List[Company]):
    """
    Display extraction results.

    Args:
        companies: List of Company models
    """
    print('-' * 60)
    print('Extraction completed successfully!')
    print('-' * 60)
    print(f"Total companies extracted: {len(companies)}")
    print('\nFirst 5 companies:')
    print('-' * 60)

    for i, company in enumerate(companies[:5], 1):
        print(f"\n{i}. {company.company_name}")
        print(f"   Phone: {', '.join(company.telephone_numbers) if company.telephone_numbers else 'N/A'}")
        print(f"   Email: {', '.join(company.emails) if company.emails else 'N/A'}")
        print(f"   Website: {', '.join(company.websites) if company.websites else 'N/A'}")
        print(f"   Address: {company.street_address or 'N/A'}")
        print(f"   City: {company.city or 'N/A'}")
        print(f"   Country: {company.country or 'N/A'}")
        print(f"   Postal Code: {company.postal_code or 'N/A'}")


async def main():
    """
    Main async entry point.

    Executes the extraction pipeline and displays results.
    """
    try:
        companies = await run_extraction()
        await display_results(companies)

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    asyncio.run(main())
