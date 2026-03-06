import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_pinecone import Pinecone
from services.embedder import get_embedder

load_dotenv()


class IngestionService:
    def __init__(self):
        self.embedder = get_embedder()
        self.index_name = os.getenv("PINECONE_INDEX_NAME")

    def _load_documents(self, file_path: str):
        if file_path.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
        elif file_path.endswith(".docx"):
            loader = Docx2txtLoader(file_path)
        elif file_path.endswith(".txt"):
            loader = TextLoader(file_path)
        else:
            raise ValueError("Unsupported file format")
        return loader.load()

    def _chunk_documents(self, documents: list):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            is_separator_regex=False,
        )
        return text_splitter.split_documents(documents)

    def ingest(self, file_path: str) -> int:
        documents = self._load_documents(file_path)
        chunks = self._chunk_documents(documents)
        PineconeVectorStore = Pinecone.from_documents(
            documents=chunks,
            embedding=self.embedder,
            index_name=self.index_name,
            namespace="langchain",
        )
        return len(chunks)
