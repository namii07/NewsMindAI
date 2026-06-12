import sys
import os
import time

# Force UTF-8 encoding for Windows terminals to support emojis
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.search import collect_news_articles
from app.core.rag import RAGPipeline
from app.core.processors import extract_keywords, extract_named_entities, run_fake_news_analyzer
from app.core.graph import compiled_graph
import app.config as config

def test_pipeline():
    output_lines = []
    output_lines.append("Starting NewsMind AI Pro Backend Verification...")
    output_lines.append(f"Using Model: {config.OPENAI_MODEL_NAME if config.OPENAI_API_KEY else config.OLLAMA_MODEL_NAME}\n")
    
    # 1. Search and RAG
    output_lines.append("=== TEST 1: News Collection & FAISS Indexing ===")
    query = "AI Safety Regulations 2026"
    articles = collect_news_articles(query, max_articles=4)
    output_lines.append(f"Collected {len(articles)} articles.")
    
    for i, a in enumerate(articles):
        output_lines.append(f"Article {i+1}: {a['title']} (Source: {a['source']})")
        
    rag = RAGPipeline(persist_dir="./faiss_test_db")
    rag.index_articles(articles)
    
    context = rag.retrieve_context("What are the regulations?", k=2)
    output_lines.append("\nRetrieved Context (first 300 chars):")
    output_lines.append(context[:300] + "...")
    output_lines.append("================================================\n")
    
    # 2. NLP Processors
    output_lines.append("=== TEST 2: NLP Processors ===")
    full_text = "\n\n".join([a["content"] for a in articles])
    keywords = extract_keywords(full_text, top_n=5)
    entities = extract_named_entities(full_text, top_n=5)
    fake_news = run_fake_news_analyzer(articles)
    
    output_lines.append(f"Top Keywords: {keywords}")
    output_lines.append(f"Entities: {entities}")
    output_lines.append(f"Fake News Warning Level: {fake_news['warning_level']}")
    output_lines.append(f"Confidence Score: {fake_news['confidence_score']}%")
    output_lines.append(f"Conflicts: {fake_news['conflicts']}")
    output_lines.append("================================================\n")
    
    # 3. LangGraph Workflow
    output_lines.append("=== TEST 3: LangGraph Agent Workflow ===")
    start_time = time.time()
    state = compiled_graph.invoke({"query": query})
    elapsed = time.time() - start_time
    
    output_lines.append(f"LangGraph execution completed in {elapsed:.2f} seconds.")
    output_lines.append("\n--- Final Report Summary ---")
    
    report_content = state.get("report", "No Report Generated")
    output_lines.append(report_content)
    output_lines.append("========================================")
    
    # Write all results to a file
    with open("test_output.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))
    
    print("Verification completed. Results written to test_output.txt.")

if __name__ == "__main__":
    try:
        test_pipeline()
    except Exception as e:
        print(f"Error in test pipeline: {e}")
        import traceback
        traceback.print_exc()
