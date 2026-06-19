import json
from typing import Dict, Any

class FeatureExtractor:
    """
    Transforms raw candidate JSON into structured formats for embedding and scoring.
    Strictly uses the schema verified from the dataset.
    """
    
    @staticmethod
    def clean_text(text: Any) -> str:
        if not text:
            return ""
        # Remove weird whitespace and force lowercase for semantic consistency
        return " ".join(str(text).split()).lower()

    def build_embedding_document(self, candidate: Dict[str, Any]) -> str:
        """Assembles resume data to maximize semantic vector search visibility."""
        text_parts = []
        
        # 1. Add Profile Narrative
        profile = candidate.get('profile', {})
        text_parts.append(self.clean_text(profile.get('headline', '')))
        text_parts.append(self.clean_text(profile.get('summary', '')))
        
        # 2. Add Career History (Crucial for "Production Experience" check)
        career_history = candidate.get('career_history', [])
        for job in career_history:
            title = job.get('title', '')
            company = job.get('company_name', '') # Assuming standard naming
            desc = job.get('description', '')
            text_parts.append(self.clean_text(f"Role: {title} at {company}. {desc}"))
            
        # 3. Add Skills Inventory
        skills = candidate.get('skills', [])
        if isinstance(skills, list):
            # Extract just the skill names if they are dictionaries, or join if strings
            skill_strings = [s.get('name', str(s)) if isinstance(s, dict) else str(s) for s in skills]
            text_parts.append(" ".join([self.clean_text(s) for s in skill_strings]))
            
        # Filter out empty strings and combine
        return " ".join([p for p in text_parts if p]).strip()

# --- Quick Test Block ---
if __name__ == "__main__":
    # A dummy candidate reflecting your exact schema
    mock_candidate = {
        "candidate_id": "CAND_001",
        "profile": {"headline": "Senior ML Engineer", "summary": "Built vector search."},
        "career_history": [{"title": "AI Dev", "company_name": "TechCorp", "description": "Used FAISS."}],
        "skills": ["Python", "Pinecone"]
    }
    extractor = FeatureExtractor()
    doc = extractor.build_embedding_document(mock_candidate)
    print("✅ Extracted Text Document for Embeddings:")
    print(doc)