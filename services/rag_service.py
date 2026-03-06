import os
from dotenv import load_dotenv
from langchain_pinecone import PineconeVectorStore
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from services.embedder import get_embedder

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SYSTEM_PROMPT_PATH = os.path.join(BASE_DIR, "systemprompt.txt")

with open(SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
    system_prompt = f.read()


class RAGService:
    def __init__(self, embedder):
        self.embedder = embedder
        self.vector_store = PineconeVectorStore(
            index_name=os.getenv("PINECONE_INDEX_NAME"),
            embedding=self.embedder,
            namespace="langchain",
        )

    def query(
        self,
        query: str,
        model_name: str = "llama-3.3-70b-versatile",
        temperature: float = 0.3,
        max_tokens: int = 500,
        top_k: int = 4,
    ) -> dict:
        # Retrieve relevant chunks
        results = self.vector_store.similarity_search(query, k=top_k)
        if not results:
            return {
                "answer": "No relevant documents found.",
                "sources": [],
            }

        # build context and extract sources
        context = "\n\n".join([doc.page_content for doc in results])
        sources = list(
            set(
                [
                    os.path.basename(doc.metadata.get("source", "unknown"))
                    for doc in results
                ]
            )
        )

        # call the llm with context injected
        llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        messages = [
            SystemMessage(content=system_prompt.format(context=context)),
            HumanMessage(content=query),
        ]
        response = llm.invoke(messages)
        return {"answer": response.content, "sources": sources}
