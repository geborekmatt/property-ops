from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator 

# Allowed maintenance categories
MaintenanceCategory = Literal[
    "plumbing",
    "electrical",
    "hvac",
    "appliance",
    "structural",
    "other",
]

#pieces of information can be reported as missing
MissingField = Literal[
    "property_hint",
    "unit_label",
    "category",
    "description",
]

class MaintenanceIntake(BaseModel):
    """Structured information extracted from a maintenance request."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )
    property_hint: str | None = Field(
        min_length=1,
        max_length=100,
    )
    unit_label: str | None = Field(
        min_length=1,
        max_length=50,
    )
    category: MaintenanceCategory | None
    description: str | None = Field(
        min_length=1,
        max_length=2000,
    )
    missing_fields: list[MissingField]

    @model_validator(mode="after")
    def validate_missing_fields(self) -> "MaintenanceIntake":

        # Fields that can contain missing information
        fields = [
            "property_hint",
            "unit_label",
            "category",
            "description",
        ]

        expected_missing = {
            field for field in fields
            if getattr(self, field) is None
        }

        actual_missing = set(self.missing_fields)

        # Verify that the reported missing fields match the fields that are actually missing
        if expected_missing != actual_missing:
            raise ValueError(
                "missing_fields must match fields containing None"
            )

        # Reject duplicate entries in missing_fields
        if len(self.missing_fields) != len(actual_missing):
            raise ValueError(
                "missing_fields must not contain duplicates"
            )
        # Return validated MaintenanceIntake instance
        return self