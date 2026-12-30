import pytest

from backend.agent.tools.leasing import (
    SearchAvailableUnitsArgs,
    search_available_units,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("filters", "expected_units"),
    [
        ({}, ["101", "201", "305"]),
        ({"property_id": 1}, ["101", "201"]),
        ({"property_id": 2}, ["305"]),
        ({"bedrooms": 2}, ["201", "305"]),
        ({"max_rent": 1500.0}, ["101", "305"]),
        ({"max_rent": 1400.0}, ["101", "305"]),
        ({"location": "carmel"}, ["101", "201", "305"]),
        ({"location": "Indianapolis"}, []),
        (
            {"property_id": 2, "bedrooms": 2, "max_rent": 1400.0},
            ["305"],
        ),
        (
            {"property_id": 1, "bedrooms": 2, "max_rent": 1500.0},
            [],
        ),
    ],
)
async def test_search_available_units(
    filters: dict,
    expected_units: list[str],
):
    args = SearchAvailableUnitsArgs(**filters)

    result = await search_available_units(args)

    assert [unit.unit_label for unit in result.units] == expected_units
