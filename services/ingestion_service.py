import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_pinecone import Pinecone

load_dotenv()


class IngestionService:
    def __init__(self, embedder):
        self.embedder = embedder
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

    def ingest(self, docs_folder: str) -> int:
        all_documents = []
        for filename in os.listdir(docs_folder):
            file_path = os.path.join(docs_folder, filename)
            if not os.path.isfile(file_path):
                continue
            if filename.endswith((".pdf", ".docx", ".txt")):
                all_documents.extend(self._load_documents(file_path))

        if not all_documents:
            raise ValueError(f"No supported documents found in '{docs_folder}'")

        chunks = self._chunk_documents(all_documents)
        Pinecone.from_documents(
            documents=chunks,
            embedding=self.embedder,
            index_name=self.index_name,
            namespace="langchain",
        )
        return len(chunks)
