from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document


class SchemaVectorStore:
    """
    LangChain-based vector store for schema retrieval.
    """

    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.vector_store = None

    def build(self, documents: list[Document]):
        if not documents:
            raise ValueError("No documents provided.")

        self.vector_store = FAISS.from_documents(
            documents,
            self.embeddings,
        )

    def as_retriever(self, top_k: int = 3):
        if self.vector_store is None:
            raise ValueError("Vector store has not been built.")

        return self.vector_store.as_retriever(
            search_kwargs={"k": top_k}
        )

    def search(self, query: str, top_k: int = 3) -> list[Document]:
        retriever = self.as_retriever(top_k)

        return retriever.invoke(query)