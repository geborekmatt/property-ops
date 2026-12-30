import argparse
import asyncio
import json

from backend.agent.intake import (
    extract_leasing_intake,
    extract_maintenance_intake,
)
from backend.agent.model import FakeModel, ModelAdapter, OpenAIModel
from backend.agent.orchestrator import process_request
from backend.config import settings


async def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify model connectivity and intake workflows."
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Use the configured OpenAI model.",
    )

    group = parser.add_mutually_exclusive_group()

    group.add_argument(
        "--maintenance",
        action="store_true",
        help="Validate maintenance intake generation.",
    )

    group.add_argument(
        "--leasing",
        action="store_true",
        help="Validate leasing intake generation.",
    )

    args = parser.parse_args()

    model: ModelAdapter

    if args.live:
        model = OpenAIModel(settings)

    elif args.maintenance:
        model = FakeModel(
            json.dumps(
                {
                    "property_hint": None,
                    "unit_label": "336",
                    "category": "plumbing",
                    "description": "Leaking kitchen sink",
                    "missing_fields": ["property_hint"],
                }
            )
        )

    elif args.leasing:
        model = FakeModel(
            json.dumps(
                {
                    "request_type": "availability_inquiry",
                    "property_hint": None,
                    "desired_location": "Indianapolis",
                    "bedrooms": 2,
                    "budget": 1500.0,
                    "move_in_date": None,
                    "lease_term": None,
                    "pets": None,
                    "question": "Are there any available apartments?",
                    "missing_fields": [
                        "property_hint",
                        "move_in_date",
                        "lease_term",
                        "pets",
                    ],
                }
            )
        )

    else:
        model = FakeModel("Connection OK")

    if args.maintenance:
        prompt = "My kitchen sink in unit 336 is leaking."

        if args.live:
            intake = await process_request(model, prompt)
        else:
            intake = await extract_maintenance_intake(model, prompt)

        print(intake.model_dump_json(indent=4))

    elif args.leasing:
        prompt = (
            "Are there any available two-bedroom apartments "
            "in Indianapolis for $1500 per month?"
        )

        if args.live:
            intake = await process_request(model, prompt)
        else:
            intake = await extract_leasing_intake(model, prompt)

        print(intake.model_dump_json(indent=4))

    else:
        response = await model.generate(
            prompt="Respond with Connection OK.",
        )

        print(f"Response: {response.text}")
        print(f"Status: {response.status}")
        print(f"Input tokens: {response.input_tokens}")
        print(f"Output tokens: {response.output_tokens}")


if __name__ == "__main__":
    asyncio.run(main())
