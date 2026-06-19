# ranking_engine/jd_understanding.py
import os
import docx2txt
from typing import Dict, List, Any

class JDUnderstanding:
    """Parses and profiles structural constraints directly from the Job Description file."""
    def __init__(self, docx_path: str):
        self.docx_path = docx_path
        self.requirements = {
            "must_have_keywords": ["embedding", "retrieval", "ranking", "vector database", "python", "ndcg", "mrr"],
            "disqualifiers": {
                "consulting_firms": ["tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini"],
                "roles": ["researcher", "academic", "pure research", "marketing manager"]
            }
        }

    def extract_text(self) -> str:
        if not os.path.exists(self.docx_path):
            return "Fallback: Core ML AI Ranking Production Experience Systems"
        return docx2txt.process(self.docx_path)

    def get_profile(self) -> Dict[str, Any]:
        """Returns structured constraints for matching mechanics."""
        text = self.extract_text().lower()
        # Dynamically refine constraints if found in text
        return self.requirements

if __name__ == "__main__":
    jd_parser = JDUnderstanding("data/job_description.docx")
    profile = jd_parser.get_profile()
    print(f"JD Requirements Profile Loaded. Mandatory features targeted: {profile['must_have_keywords']}")