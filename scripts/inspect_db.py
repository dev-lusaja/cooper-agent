import os
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv

def inspect_db():
    load_dotenv()
    
    db_path = os.getenv("KNOWLEDGE_DB_PATH", "knowledge_db")
    collection_name = "agent_knowledge"
    
    print(f"--- Inspecting ChromaDB at: {db_path} ---")
    
    if not os.path.exists(db_path):
        print(f"Error: Database directory '{db_path}' not found.")
        return

    try:
        # Connect to Chroma
        client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get collection
        try:
            collection = client.get_collection(name=collection_name)
        except Exception:
            print(f"Collection '{collection_name}' not found.")
            return

        # Fetch all data
        results = collection.get()
        
        ids = results.get('ids', [])
        documents = results.get('documents', [])
        metadatas = results.get('metadatas', [])

        if not ids:
            print("The database is empty.")
            return

        print(f"Found {len(ids)} documents:\n")
        print(f"{'ID':<20} | {'Filename':<30} | {'Snippet'}")
        print("-" * 80)
        
        for i in range(len(ids)):
            doc_id = ids[i]
            metadata = metadatas[i] if metadatas else {}
            content = documents[i] if documents else ""
            
            filename = metadata.get('source', 'N/A')
            # Short snippet of content
            snippet = content.replace('\n', ' ')[:50] + "..." if len(content) > 50 else content.replace('\n', ' ')
            
            print(f"{str(doc_id):<20} | {str(filename):<30} | {snippet}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    inspect_db()
