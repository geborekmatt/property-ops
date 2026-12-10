import argparse
import asyncio

from app.agent.model import FakeModel, ModelAdapter, OpenAIModel
from app.config import settings


async def main():
    parser = argparse.ArgumentParser()

    # Choice of real model or fake model
    parser.add_argument("--live", action="store_true")

    args = parser.parse_args()

    model: ModelAdapter
    if args.live:
        model = OpenAIModel(settings)
    else:
        model = FakeModel("Connection OK")

    response = await model.generate("Reply with only: Connection OK")

    print("Response:", response.text)
    print("Status:", response.status)
    print("Input tokens:", response.input_tokens)
    print("Output tokens:", response.output_tokens)


if __name__ == "__main__":
    asyncio.run(main())
