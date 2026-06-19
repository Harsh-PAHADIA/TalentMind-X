import os
import json
import gzip
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# We bring the FeatureExtractor logic directly in here so we don't have import issues
class InlineFeatureExtractor:
    @staticmethod
    def clean_text(text) -> str:
        if not text: return ""
        return " ".join(str(text).split()).lower()

    def build_embedding_document(self, candidate) -> str:
        text_parts = []
        profile = candidate.get('profile', {})
        text_parts.append(self.clean_text(profile.get('headline', '')))
        text_parts.append(self.clean_text(profile.get('summary', '')))
        
        for job in candidate.get('career_history', []):
            title = job.get('title', '')
            company = job.get('company_name', '')
            desc = job.get('description', '')
            text_parts.append(self.clean_text(f"Role: {title} at {company}. {desc}"))
            
        skills = candidate.get('skills', [])
        if isinstance(skills, list):
            skill_strings = [s.get('name', str(s)) if isinstance(s, dict) else str(s) for s in skills]
            text_parts.append(" ".join([self.clean_text(s) for s in skill_strings]))
            
        return " ".join([p for p in text_parts if p]).strip()

def locate_data_file():
    """Hunts down the candidates file automatically."""
    current_path = Path(__file__).resolve().parent
    for parent in [current_path] + list(current_path.parents):
        jsonl_path = parent / "data" / "candidates.jsonl"
        gz_path = parent / "data" / "candidates.jsonl.gz"
        if jsonl_path.exists(): return str(jsonl_path)
        if gz_path.exists(): return str(gz_path)
    return None

def build_faiss_index():
    print("🧠 Loading AI Model (all-MiniLM-L6-v2)...")
    # This might throw a NumPy warning, but it won't crash
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    data_file = locate_data_file()
    if not data_file:
        print("❌ CRITICAL ERROR: Could not find candidates data file.")
        return

    extractor = InlineFeatureExtractor()
    dimension = 384 
    index = faiss.IndexFlatIP(dimension)
    
    candidate_ids = []
    batch_texts = []
    batch_ids = []
    BATCH_SIZE = 2000
    
    print("🚀 Processing candidates and building embeddings...")
    
    # We open the file and read it line by line directly here
    is_gz = data_file.endswith('.gz')
    open_func = gzip.open if is_gz else open
    mode = 'rt' if is_gz else 'r'
    
    # Count lines first so tqdm can give an accurate ETA
    print("📏 Scanning file size...")
    total_lines = sum(1 for _ in open_func(data_file, mode, encoding='utf-8'))
    
    with open_func(data_file, mode, encoding='utf-8') as f:
        for line in tqdm(f, total=total_lines, desc="Indexing Candidates"):
            line = line.strip()
            if not line: continue
            
            try:
                candidate = json.loads(line)
            except json.JSONDecodeError:
                continue

            doc_text = extractor.build_embedding_document(candidate)
            if not doc_text.strip(): continue
                
            batch_texts.append(doc_text)
            batch_ids.append(candidate.get("candidate_id"))
            
            if len(batch_texts) >= BATCH_SIZE:
                embeddings = model.encode(batch_texts, normalize_embeddings=True)
                index.add(np.array(embeddings).astype('float32'))
                candidate_ids.extend(batch_ids)
                batch_texts = []
                batch_ids = []

    # Process final leftover batch
    if batch_texts:
        embeddings = model.encode(batch_texts, normalize_embeddings=True)
        index.add(np.array(embeddings).astype('float32'))
        candidate_ids.extend(batch_ids)

    # Save outputs
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    save_dir = os.path.join(project_root, "models", "faiss_index")
    os.makedirs(save_dir, exist_ok=True)
    
    faiss.write_index(index, os.path.join(save_dir, "candidates.index"))
    with open(os.path.join(save_dir, "candidate_ids.json"), "w") as f:
        json.dump(candidate_ids, f)
        
    print(f"\n✅ Success! Indexed {len(candidate_ids)} candidates.")
    print(f"📁 Index saved to {save_dir}/candidates.index")

if __name__ == "__main__":
    build_faiss_index()