import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions
from .config import settings

# Initialize ChromaDB client
chroma_client = chromadb.PersistentClient(
    path=settings.CHROMA_PERSIST_DIR,
    settings=ChromaSettings(allow_reset=True)
)

# Use sentence-transformers embedding function
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Get or create the collection
collection = chroma_client.get_or_create_collection(
    name="skills",
    embedding_function=sentence_transformer_ef
)

def add_skill_to_index(skill_id: str, content: str, metadata: dict):
    """Add or update a skill in the vector database."""
    collection.upsert(
        documents=[content],
        ids=[str(skill_id)],
        metadatas=[metadata]
    )

def search_similar_skills(query: str, n_results: int = 5):
    """Search for relevant skills in the vector database."""
    # We only return active skills, filtered on the DB or metadata side.
    # Since ChromaDB allows filtering, we can filter active=True here if added to metadata.
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where={"active": True}
    )

    matched_skills = []
    if results['ids']:
        for i, doc_id in enumerate(results['ids'][0]):
            confidence = 1.0 - results['distances'][0][i] if 'distances' in results and results['distances'] else 0.0
            matched_skills.append({
                "skill_id": doc_id,
                "confidence": confidence,
                "metadata": results['metadatas'][0][i] if results['metadatas'] else {}
            })

    return matched_skills

def deactivate_skill_in_index(skill_id: str):
    """Update metadata to mark skill as inactive in vector index."""
    # Fetch current document
    res = collection.get(ids=[str(skill_id)])
    if res and res['ids']:
        metadata = res['metadatas'][0]
        metadata['active'] = False
        collection.update(
            ids=[str(skill_id)],
            metadatas=[metadata]
        )

def activate_skill_in_index(skill_id: str):
    """Update metadata to mark skill as active in vector index."""
    res = collection.get(ids=[str(skill_id)])
    if res and res['ids']:
        metadata = res['metadatas'][0]
        metadata['active'] = True
        collection.update(
            ids=[str(skill_id)],
            metadatas=[metadata]
        )
