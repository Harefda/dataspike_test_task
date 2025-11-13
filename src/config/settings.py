from dataclasses import dataclass
from datetime import datetime


@dataclass
class Settings:
    """Application configuration settings."""

    target_url: str = "https://www.fsc.bg/en/investment-avtivity/lists-of-supervised-entities/investment-firms/"

    ner_model_name: str = "urchade/gliner_medium-v2.1"

    ner_labels: dict[str, str] | None = None
    email_label: dict[str, str] | None = None

    http_headers: dict[str, str] | None = None

    output_file: str | None = None

    def __post_init__(self):
        """Initialize default values."""
        if self.ner_labels is None:
            self.ner_labels = {
                "phone": "phone number like +359 2 439 81 50 or starting with +359",
                "site": "website address like www.bank.bg or www.domain.com",
                "street_address": "street address with number and street name, examples: '16 Srebarna Str.', '5 Vitosha Blvd.', '12 Main Street', 'ул. Витоша 5'",
                "city": "city name in Bulgaria (e.g. Sofia, Plovdiv, Varna)",
                "country": "country name like Bulgaria",
                "postal_code": "postal code with 4 digits like 1000, 9000",
            }

        if self.email_label is None:
            self.email_label = {"email": "email address containing @ symbol and domain, examples: info@company.bg, contact@example.com, admin@site.org"}

        if self.http_headers is None:
            self.http_headers = {
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Encoding": "gzip, deflate, br",
                "Accept-Language": "en-US,en;q=0.9",
                "Connection": "keep-alive",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            }
        
        # Generate output filename with timestamp if not set
        if self.output_file is None:
            now = datetime.now()
            timestamp = now.strftime("%d_%m_%y_%H%M")
            self.output_file = f"output/result_{timestamp}.csv"
