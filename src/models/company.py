"""Company data model."""
from pydantic import BaseModel, Field, field_validator


class Company(BaseModel):
    """Model representing company information extracted from FSC website."""

    company_name: str = Field(..., description="Company name")
    telephone_numbers: list[str] = Field(default_factory=list, description="List of phone numbers")
    emails: list[str] = Field(default_factory=list, description="List of email addresses")
    websites: list[str] = Field(default_factory=list, description="List of website URLs")
    street_address: str | None = Field(default=None, description="Street address")
    city: str | None = Field(default=None, description="City name")
    country: str | None = Field(default=None, description="Country name")
    postal_code: str | None = Field(default=None, description="Postal code")

    @field_validator("telephone_numbers", "emails", "websites", mode="before")
    @classmethod
    def ensure_list(cls, v):
        """Ensure field is a list."""
        if v is None:
            return []
        if isinstance(v, str):
            return [v] if v else []
        return v

    def to_dict(self) -> dict:
        """Convert company to dictionary for DataFrame export."""
        return {
            "Company Name": self.company_name,
            "Telephone Numbers": ", ".join(self.telephone_numbers) if self.telephone_numbers else "N/A",
            "Website": ", ".join(self.websites) if self.websites else "N/A",
            "Email": ", ".join(self.emails) if self.emails else "N/A",
            "Street Address": self.street_address or "N/A",
            "Country": self.country or "N/A",
            "City": self.city or "N/A",
            "Postal Code": self.postal_code or "N/A",
        }
