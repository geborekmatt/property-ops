import argparse
import asyncio

from app.agent.model import FakeModel, ModelAdapter, OpenAIModel
from app.agent.prompts import (
    MAINTENANCE_INTAKE_INSTRUCTIONS,
    PROPERTYOPS_INSTRUCTIONS,
)
from app.config import settings
from app.schemas.intake import MaintenanceIntake


async def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify model adapter connectivity and structured outputs."
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Use the configured OpenAI model.",
    )

    parser.add_argument(
        "--structured",
        action="store_true",
        help="Validate structured maintenance intake generation.",
    )

    args = parser.parse_args()

    model: ModelAdapter

    if args.live:
        model = OpenAIModel(settings)
    elif args.structured:
        model = FakeModel(
            """
            {
                "property_hint": null,
                "unit_label": "336",
                "category": "plumbing",
                "description": "Leaking kitchen sink",
                "missing_fields": ["property_hint"]
            }
            """
        )
    else:
        model = FakeModel("Connection OK")

    if args.structured:
        intake = await model.generate_structured(
            prompt="My kitchen sink in unit 336 is leaking.",
            schema=MaintenanceIntake,
            instructions=(
                f"{PROPERTYOPS_INSTRUCTIONS}\n\n{MAINTENANCE_INTAKE_INSTRUCTIONS}"
            ),
        )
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
