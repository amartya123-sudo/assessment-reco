import json
import faiss
import settings
from llama_index.core import Document, StorageContext, VectorStoreIndex
from llama_index.vector_stores.faiss import FaissVectorStore
from pprint import pprint

EMBED_BOOL_FIELDS = [
    "remote",
    "adaptive"
]


EMBED_OPTIONAL_FIELDS = [
    "languages",
    "duration"
]


def to_str(v):
    if isinstance(v, list):
        return ", ".join(v)

    return str(v)

TEST_TYPE_MAP = {
    "Ability & Aptitude": "A",
    "Assessment Exercises": "E",
    "Biodata & Situational Judgment": "B",
    "Competencies": "C",
    "Development & 360": "D",
    "Personality & Behavior": "P",
    "Knowledge & Skills": "K",
    "Simulations": "S"
}


def get_test_types(keys):
    if not keys:
        return ""

    test_types = sorted({
        TEST_TYPE_MAP[key]
        for key in keys
        if key in TEST_TYPE_MAP
    })

    if len(test_types) == 1:
        return test_types[0]

    return test_types


def make_text(x):
    parts = []

    parts.append(f'name: {x["name"]}')
    parts.append(f'description: {x["description"]}')

    if x.get("job_levels"):
        parts.append(f'job levels: {to_str(x["job_levels"])}')

    if x.get("keys"):
        parts.append(f'assessment areas: {to_str(x["keys"])}')

    for k in EMBED_BOOL_FIELDS:
        if k in x:
            parts.append(f'{k}: {x[k]}')

    for k in EMBED_OPTIONAL_FIELDS:
        if x.get(k):
            parts.append(f'{k}: {to_str(x[k])}')

    return "\n\n".join(parts)


def make_meta(x):
    return {
        "entity_id": x["entity_id"],
        "name": x["name"],
        "url": x["link"],
        "test_type": get_test_types(x.get("keys", [])),
        "job_levels": x.get("job_levels", []),
        "keys": x.get("keys", []),
        "languages": x.get("languages", []),
        "duration": x.get("duration", ""),
        "remote": x.get("remote"),
        "adaptive": x.get("adaptive")
    }


with open("catalog.json") as f:
    items = json.load(f)

docs = []

for x in items:
    docs.append(
        Document(
            text=make_text(x),
            metadata=make_meta(x)
        )
    )


d = 1536
faiss_index = faiss.IndexFlatL2(d)
vector_store = FaissVectorStore(faiss_index=faiss_index)
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_documents(
    docs,
    storage_context=storage_context,
    show_progress=True
)

index.storage_context.persist()