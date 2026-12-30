from pydantic import BaseModel, ConfigDict, Field


class SearchPropertyPolicyArgs(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    property_id: int | None = Field(default=None, gt=0)
    query: str = Field(min_length=1, max_length=1000)


class PolicyDocument(BaseModel):
    document_id: int
    property_id: int
    title: str
    content: str


class SearchPropertyPolicyResult(BaseModel):
    documents: list[PolicyDocument]


async def search_property_policy(
    args: SearchPropertyPolicyArgs,
) -> SearchPropertyPolicyResult:
    documents = [
        PolicyDocument(
            document_id=1,
            property_id=1,
            title="Pet Policy",
            content="Cats and dogs are permitted with prior approval.",
        ),
        PolicyDocument(
            document_id=2,
            property_id=1,
            title="Parking Policy",
            content="Residents must register vehicles with the leasing office.",
        ),
        PolicyDocument(
            document_id=3,
            property_id=2,
            title="Pet Policy",
            content="Pets must be registered with property management.",
        ),
        PolicyDocument(
            document_id=4,
            property_id=2,
            title="Guest Policy",
            content="Residents are responsible for their guests.",
        ),
    ]

    if args.property_id is not None:
        documents = [
            document
            for document in documents
            if document.property_id == args.property_id
        ]

    query = args.query.lower()

    documents = [
        document
        for document in documents
        if query in document.title.lower() or query in document.content.lower()
    ]

    return SearchPropertyPolicyResult(documents=documents)
