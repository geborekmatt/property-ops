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

# pieces of information can be reported as missing
MaintenanceMissingField = Literal[
    "property_hint",
    "unit_label",
    "category",
    "description",
]


class MaintenanceIntake(BaseModel):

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
    missing_fields: list[MaintenanceMissingField]

    @model_validator(mode="after")
    def validate_missing_fields(self) -> "MaintenanceIntake":

        # Fields that can contain missing information
        fields = [
            "property_hint",
            "unit_label",
            "category",
            "description",
        ]

        expected_missing = {field for field in fields if getattr(self, field) is None}

        actual_missing = set(self.missing_fields)

        # Verify that the reported missing fields match the fields that are actually missing
        if expected_missing != actual_missing:
            raise ValueError("missing_fields must match fields containing None")

        # Reject duplicate entries in missing_fields
        if len(self.missing_fields) != len(actual_missing):
            raise ValueError("missing_fields must not contain duplicates")
        # Return validated MaintenanceIntake instance
        return self


# Allowed leasing intake categories
LeasingCategory = Literal[
    "general_question",
    "availability_inquiry",
    "tour_request",
    "application_question",
]

# Fields that can be reported as missing
LeasingMissingField = Literal[
    "request_type",
    "property_hint",
    "desired_location",
    "bedrooms",
    "budget",
    "move_in_date",
    "lease_term",
    "pets",
    "question",
]


class LeasingIntake(BaseModel):
    """Structured information extracted from a leasing request."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    request_type: LeasingCategory | None
    property_hint: str | None = Field(
        min_length=1,
        max_length=100,
    )
    desired_location: str | None = Field(
        min_length=1,
        max_length=150,
    )
    bedrooms: int | None = Field(ge=0)
    budget: float | None = Field(gt=0)
    move_in_date: str | None = Field(
        min_length=1,
        max_length=50,
    )
    lease_term: int | None = Field(gt=0)
    pets: bool | None
    question: str | None = Field(
        min_length=1,
        max_length=2000,
    )

    missing_fields: list[LeasingMissingField]

    @model_validator(mode="after")
    def validate_missing_fields(self) -> "LeasingIntake":
        fields = [
            "request_type",
            "property_hint",
            "desired_location",
            "bedrooms",
            "budget",
            "move_in_date",
            "lease_term",
            "pets",
            "question",
        ]

        expected_missing = {
            field for field in fields
            if getattr(self, field) is None
        }
        actual_missing = set(self.missing_fields)

        if expected_missing != actual_missing:
            raise ValueError(
                "missing_fields must match fields containing None"
            )

        if len(self.missing_fields) != len(actual_missing):
            raise ValueError(
                "missing_fields must not contain duplicates"
            )

        return self