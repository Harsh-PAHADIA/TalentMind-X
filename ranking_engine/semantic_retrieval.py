import os
import json
import faiss
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer

class SemanticRetriever:
    """
    The core retrieval engine. 
    Loads the pre-computed FAISS index and performs sub-second similarity 
    searches on CPU without any network calls.
    """
    
    def __init__(self, top_k: int = 500):
        self.top_k = top_k
        self.model_name = 'all-MiniLM-L6-v2'
        self.model = None
        self.index = None
        self.candidate_ids = []
        
        self._initialize_retriever()

    def _initialize_retriever(self) -> None:
        """Loads the AI model, the FAISS index, and the ID mapping."""
        print(f"🧠 Loading Retrieval Model ({self.model_name})...")
        self.model = SentenceTransformer(self.model_name)
        
        # Locate the pre-computed index directory
        current_path = Path(__file__).resolve().parent
        project_root = current_path.parent
        index_dir = project_root / "models" / "faiss_index"
        
        index_path = index_dir / "candidates.index"
        ids_path = index_dir / "candidate_ids.json"
        
        if not index_path.exists() or not ids_path.exists():
            raise FileNotFoundError(
                f"❌ FAISS index not found at {index_dir}. "
                "Did you run preprocessing/build_embeddings.py first?"
            )
            
        print("📁 Loading FAISS Index and Candidate IDs into memory...")
        self.index = faiss.read_index(str(index_path))
        
        with open(ids_path, 'r', encoding='utf-8') as f:
            self.candidate_ids = json.load(f)
            
        print(f"✅ Retrieval Engine Ready. Indexed {len(self.candidate_ids)} candidates.")

    def retrieve(self, query_text: str, k: int = None) -> List[Dict[str, Any]]:
        """
        Embeds the Job Description (query) and retrieves the Top-K closest candidates.
        Returns a list of dictionaries with candidate_id and semantic_score.
        """
        search_k = k if k is not None else self.top_k
        
        if not query_text.strip():
            print("⚠️ Warning: Empty query text provided to Semantic Retriever.")
            return []

        # 1. Embed the query (JD)
        query_vector = self.model.encode([query_text], normalize_embeddings=True)
        query_vector = np.array(query_vector).astype('float32')
        
        # 2. Perform the fast FAISS search
        # D = distances (Inner Product scores), I = indices (positions in the array)
        distances, indices = self.index.search(query_vector, search_k)
        
        # 3. Map the results back to Candidate IDs
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1:
                continue # FAISS returns -1 if there aren't enough candidates
                
            candidate_id = self.candidate_ids[idx]
            score = float(distances[0][i])
            
            results.append({
                "candidate_id": candidate_id,
                "semantic_score": round(score, 4)
            })
            
        return results

# --- Quick Test Block ---
if __name__ == "__main__":
    # Simulate the core requirements of the JD
    mock_jd_text = (
        "Senior AI Engineer with 5-9 years of experience. Must have production "
        "experience with embeddings-based retrieval systems, vector databases like "
        "Pinecone or FAISS, and strong Python skills. Experience building ranking "
        "systems and evaluation frameworks (NDCG, MRR) is required."
    )
    
    try:
        retriever = SemanticRetriever(top_k=5)
        print("\n🔍 Running Semantic Search against the JD...")
        
        top_candidates = retriever.retrieve(mock_jd_text)
        
        print("\n🏆 Top 5 Semantic Matches:")
        print("-" * 50)
        for rank, cand in enumerate(top_candidates, 1):
            print(f"Rank {rank}: {cand['candidate_id']} | Score: {cand['semantic_score']}")
        print("-" * 50)
        
    except Exception as e:
        print(f"\n❌ Retrieval Failed: {e}")