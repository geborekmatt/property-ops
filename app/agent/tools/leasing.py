from pydantic import BaseModel, ConfigDict, Field


class SearchAvailableUnitsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    property_id: int | None = Field(default=None, gt=0)
    location: str | None = None
    bedrooms: int | None = Field(default=None, ge=0)
    max_rent: float | None = Field(default=None, gt=0)


class AvailableUnit(BaseModel):
    property_id: int
    property_name: str
    unit_label: str
    location: str
    bedrooms: int
    monthly_rent: float


class SearchAvailableUnitsResult(BaseModel):
    units: list[AvailableUnit]


async def search_available_units(
    args: SearchAvailableUnitsArgs,
) -> SearchAvailableUnitsResult:
    units = [
        AvailableUnit(
            property_id=1,
            property_name="The Olivia",
            unit_label="101",
            location="Carmel",
            bedrooms=1,
            monthly_rent=1200.0,
        ),
        AvailableUnit(
            property_id=1,
            property_name="The Olivia",
            unit_label="201",
            location="Carmel",
            bedrooms=2,
            monthly_rent=1600.0,
        ),
        AvailableUnit(
            property_id=2,
            property_name="The Alexandria",
            unit_label="305",
            location="Carmel",
            bedrooms=2,
            monthly_rent=1400.0,
        ),
    ]

    if args.property_id is not None:
        units = [unit for unit in units if unit.property_id == args.property_id]

    if args.location is not None:
        units = [
            unit
            for unit in units
            if args.location.casefold() in unit.location.casefold()
        ]

    if args.bedrooms is not None:
        units = [unit for unit in units if unit.bedrooms == args.bedrooms]

    if args.max_rent is not None:
        units = [unit for unit in units if unit.monthly_rent <= args.max_rent]

    return SearchAvailableUnitsResult(units=units)
