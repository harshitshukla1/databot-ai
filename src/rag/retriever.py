from langchain.tools import tool
from src.rag.knowledge_base import search_documents, add_document

@tool
def search_knowledge_base(query: str) -> str:
    """Search documentation and guides. Input is a search query string."""
    try:
        results = search_documents(query)
        if not results:
            return "No documents found in knowledge base."
        
        output = f"Found {len(results)} relevant documents:\n\n"
        for r in results:
            output += f"File: {r['filename']} (relevance: {r['score']:.2f})\n"
            output += f"Content: {r['content'][:400]}\n\n"
        return output
    except Exception as e:
        return f"Error searching knowledge base: {str(e)}"

@tool
def add_to_knowledge_base(filename_and_content: str) -> str:
    """Add a document to knowledge base. Input format: filename|content"""
    try:
        parts = filename_and_content.split("|", 1)
        filename, content = parts[0].strip(), parts[1].strip()
        add_document(filename, content)
        return f"Successfully added {filename} to knowledge base"
    except Exception as e:
        return f"Error: {str(e)}"
