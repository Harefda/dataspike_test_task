"""Data cleaning and validation using specialized validator classes."""

import re


class PhoneValidator:
    """Validates and normalizes phone numbers using pattern matching."""

    BULGARIA_CODE: str = "+359"
    MIN_LENGTH: int = 10
    MAX_LENGTH: int = 13

    @classmethod
    def normalize(cls, phone: str) -> str | None:
        """
        Normalize phone number to international format.

        Args:
            phone: Raw phone number string

        Returns:
            Normalized phone in +359XXXXXXXXX format or None if invalid
        """
        if not phone:
            return None

        cleaned = re.sub(r'[^\d+]', '', phone.strip())

        cleaned = re.split(r'[^\d+]', cleaned)[0] if cleaned else ""

        if '+' in cleaned:
            cleaned = '+' + cleaned.replace('+', '')

        if cleaned.startswith('0'):
            cleaned = cls.BULGARIA_CODE + cleaned[1:]
        elif not cleaned.startswith('+'):
            cleaned = cls.BULGARIA_CODE + cleaned
        elif cleaned.startswith('+3590'):
            cleaned = cls.BULGARIA_CODE + cleaned[5:]

        if (cls.MIN_LENGTH <= len(cleaned) <= cls.MAX_LENGTH and 
            cleaned.startswith('+') and 
            cleaned[1:].isdigit()):
            return cleaned

        return None

    @classmethod
    def process_batch(cls, phones: list[str]) -> list[str]:
        """Process multiple phone numbers."""
        if not phones:
            return []

        normalized = []
        seen = set()
        for phone in phones:
            result = cls.normalize(phone)
            if result and result not in seen:
                normalized.append(result)
                seen.add(result)

        return normalized


class EmailValidator:
    """Validates and sanitizes email addresses."""

    EMAIL_PATTERN = re.compile(
        r'^[a-zA-Z0-9][a-zA-Z0-9._%+-]*@[a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z]{2,}$'
    )
    ARTIFACTS: list[str] = ['www', 'web', 'mail']

    @classmethod
    def sanitize(cls, email: str) -> str | None:
        """
        Sanitize email address.

        Args:
            email: Raw email string

        Returns:
            Sanitized email or None if invalid
        """
        if not email:
            return None

        email = email.strip().lower()

        parts = email.split('@')
        if len(parts) != 2:
            return None

        local, domain = parts

        domain_parts = domain.split('.')
        domain_parts = [p for p in domain_parts if p not in cls.ARTIFACTS]
        domain = '.'.join(domain_parts)

        email = f"{local}@{domain}"

        if cls.EMAIL_PATTERN.match(email):
            return email

        return None

    @classmethod
    def process_batch(cls, emails: list[str]) -> list[str]:
        """Process multiple email addresses."""
        if not emails:
            return []

        sanitized = []
        seen = set()
        for email in emails:
            result = cls.sanitize(email)
            if result and result not in seen:
                sanitized.append(result)
                seen.add(result)

        return sanitized


class AddressValidator:
    """Validates street addresses using pattern recognition."""

    STREET_PATTERNS: list[str] = [
        r'\d+\s+[A-Za-z\s]+(?:Str\.?|Street|St\.?|Blvd\.?|Boulevard|Bul\.?|Avenue|Ave\.?|ул\.|улица|бул\.|булевард)',
        r'[A-Za-z\s]+(?:Str\.?|Street|St\.?|Blvd\.?|Boulevard|Bul\.?|Avenue|Ave\.?|ул\.|улица|бул\.|булевард)\s*\d*',
    ]

    @classmethod
    def is_valid(cls, address: str) -> bool:
        """
        Check if address contains street indicators.

        Args:
            address: Address string to validate

        Returns:
            True if address appears valid
        """
        if not address:
            return False

        address_lower = address.lower()
        indicators = ['str', 'street', 'st.', 'blvd', 'boulevard', 'bul.', 
                     'avenue', 'ave.', 'ул.', 'улица', 'бул.', 'булевард']

        return any(indicator in address_lower for indicator in indicators)

    @classmethod
    def process_batch(cls, addresses: list[str]) -> list[str]:
        """Process multiple addresses."""
        if not addresses:
            return []

        valid = []
        seen = set()
        for addr in addresses:
            cleaned = addr.strip()
            if cls.is_valid(cleaned) and cleaned not in seen:
                valid.append(cleaned)
                seen.add(cleaned)

        return valid


class PostcodeValidator:
    """Validates postal codes."""

    POSTCODE_PATTERN = re.compile(r'^\d{4}$')

    @classmethod
    def is_valid(cls, code: str) -> bool:
        """
        Validate postal code format.

        Args:
            code: Postal code string

        Returns:
            True if code is valid 4-digit format
        """
        if not code:
            return False
        return bool(cls.POSTCODE_PATTERN.match(code.strip()))

    @classmethod
    def process_batch(cls, codes: list[str]) -> list[str]:
        """Process multiple postal codes."""
        if not codes:
            return []

        valid = []
        seen = set()
        for code in codes:
            cleaned = code.strip()
            if cls.is_valid(cleaned) and cleaned not in seen:
                valid.append(cleaned)
                seen.add(cleaned)

        return valid

    @classmethod
    def extract_from_text(cls, text: str) -> str | None:
        """
        Extract postal code from text.

        Args:
            text: Source text

        Returns:
            First valid 4-digit code found or None
        """
        matches = re.findall(r'\b\d{4}\b', text)
        for match in matches:
            if cls.is_valid(match):
                return match
        return None


class DataCleaningEngine:
    """Main engine for cleaning extracted entity data."""

    def clean_entities(self, entities: dict[str, list[str]], source_text: str) -> dict[str, list[str]]:
        """
        Clean all entity types using specialized validators.

        Args:
            entities: Dictionary of extracted entities
            source_text: Original text for fallback extraction

        Returns:
            Dictionary with cleaned entities
        """
        cleaned = {}

        cleaned['phone'] = PhoneValidator.process_batch(
            entities.get('phone', [])
        )

        cleaned['emails'] = EmailValidator.process_batch(
            entities.get('emails', [])
        )

        cleaned['street_address'] = AddressValidator.process_batch(
            entities.get('street_address', [])
        )

        postcodes = PostcodeValidator.process_batch(
            entities.get('postal_code', [])
        )
        if not postcodes:
            fallback = PostcodeValidator.extract_from_text(source_text)
            if fallback:
                postcodes = [fallback]
        cleaned['postal_code'] = postcodes

        cleaned['site'] = entities.get('site', [])
        cleaned['city'] = entities.get('city', [])
        cleaned['country'] = entities.get('country', [])

        return cleaned


def normalize_phones(phone_list: list[str]) -> list[str]:
    """Backward compatibility wrapper."""
    return PhoneValidator.process_batch(phone_list)


def sanitize_emails(email_list: list[str]) -> list[str]:
    """Backward compatibility wrapper."""
    return EmailValidator.process_batch(email_list)


def validate_addresses(values: list[str]) -> list[str]:
    """Backward compatibility wrapper."""
    return AddressValidator.process_batch(values)


def validate_postcodes(values: list[str]) -> list[str]:
    """Backward compatibility wrapper."""
    return PostcodeValidator.process_batch(values)


def find_postcode_in_text(text: str) -> str | None:
    """Backward compatibility wrapper."""
    return PostcodeValidator.extract_from_text(text)
