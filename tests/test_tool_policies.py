import pytest
from pydantic import ValidationError

from backend.agent.tools.policies import (
    SearchPropertyPolicyArgs,
    search_property_policy,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("filters", "expected_ids"),
    [
        ({"query": "pet"}, [1, 3]),
        ({"query": "PET"}, [1, 3]),
        ({"query": " pet "}, [1, 3]),
        ({"query": "pet", "property_id": 1}, [1]),
        ({"query": "pet", "property_id": 2}, [3]),
        ({"query": "parking", "property_id": 1}, [2]),
        ({"query": "parking", "property_id": 2}, []),
        ({"query": "dogs"}, [1]),
        ({"query": "guest"}, [4]),
        ({"query": "swimming pool"}, []),
    ],
)
async def test_search_property_policy(filters, expected_ids):
    args = SearchPropertyPolicyArgs(**filters)

    result = await search_property_policy(args)

    assert [document.document_id for document in result.documents] == expected_ids


@pytest.mark.parametrize(
    "filters",
    [
        {},
        {"query": ""},
        {"query": " "},
        {"query": "a" * 1001},
        {"query": 123},
        {"query": "pet", "property_id": 0},
        {"query": "pet", "property_id": -1},
        {"query": "pet", "property_id": "1"},
        {"query": "pet", "unsupported_field": True},
    ],
)
def test_invalid_policy_search_args(filters):
    with pytest.raises(ValidationError):
        SearchPropertyPolicyArgs(**filters)
