from backend.rag.vector_store import SchemaVectorStore
from backend.schema.schema_documents import build_schema_documents


class DatasetRAG:
    def __init__(self):
        self.stores: dict[int, SchemaVectorStore] = {}

    def index_dataset(self, dataset_id: int):
        documents = build_schema_documents(dataset_id)

        store = SchemaVectorStore()
        store.build(documents)

        self.stores[dataset_id] = store

    def search(
        self,
        dataset_id: int,
        query: str,
        top_k: int = 3,
    ):
        if dataset_id not in self.stores:
            self.index_dataset(dataset_id)

        return self.stores[dataset_id].search(
            query,
            top_k,
        )