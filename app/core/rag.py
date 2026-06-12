from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from app.config import get_embeddings
import os

class RAGPipeline:
    def __init__(self, persist_dir: str = "./faiss_db"):
        self.persist_dir = persist_dir
        self.embeddings = get_embeddings()

    def index_articles(self, articles: list[dict]) -> FAISS:
        """
        Splits articles into chunks, builds FAISS index, and saves it locally.
        """
        documents = []
        for art in articles:
            # Create a LangChain Document with metadata
            doc = Document(
                page_content=art["content"],
                metadata={
                    "title": art["title"],
                    "source": art["source"],
                    "url": art["url"],
                    "date": art["date"]
                }
            )
            documents.append(doc)
            
        # Split documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=600,
            chunk_overlap=100
        )
        split_docs = text_splitter.split_documents(documents)
        
        # Build FAISS vector store
        print(f"Indexing {len(split_docs)} document chunks into FAISS vector store...")
        vector_store = FAISS.from_documents(split_docs, self.embeddings)
        
        # Save vector store locally
        os.makedirs(self.persist_dir, exist_ok=True)
        vector_store.save_local(self.persist_dir)
        print(f"FAISS index successfully saved to {self.persist_dir}")
        
        return vector_store

    def retrieve_context(self, query: str, k: int = 4) -> str:
        """
        Retrieves relevant document chunks and compiles them into a single context string.
        """
        if not os.path.exists(os.path.join(self.persist_dir, "index.faiss")):
            print("FAISS index files not found. Returning empty context.")
            return ""
            
        # Load local FAISS vector store (allowing safe deserialization for our own data)
        vector_store = FAISS.load_local(
            self.persist_dir,
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        
        # Perform similarity search
        results = vector_store.similarity_search(query, k=k)
        
        # Format context
        context_blocks = []
        for i, doc in enumerate(results):
            meta = doc.metadata
            block = (
                f"Source [{i+1}]: {meta.get('source', 'Unknown')} - \"{meta.get('title', 'Untitled')}\"\n"
                f"Date: {meta.get('date', 'Unknown')}\n"
                f"Content: {doc.page_content}\n"
                f"URL: {meta.get('url', '')}\n"
                "---"
            )
            context_blocks.append(block)
            
        return "\n\n".join(context_blocks)

    def search_raw_docs(self, query: str, k: int = 4) -> list[Document]:
        """
        Performs vector search and returns raw document chunks.
        """
        if not os.path.exists(os.path.join(self.persist_dir, "index.faiss")):
            return []
        vector_store = FAISS.load_local(
            self.persist_dir,
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        return vector_store.similarity_search(query, k=k)
