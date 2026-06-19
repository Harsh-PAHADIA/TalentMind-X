from typing import Dict, Any, List


class SkillAlignmentScorer:
    """
    Measures how well a candidate aligns with the actual JD.

    Focuses on:
    - Retrieval systems
    - Ranking systems
    - Embeddings
    - Vector databases
    - Evaluation frameworks
    - Production ML experience

    Returns:
    {
        "skill_alignment_score": 0.82,
        "matched_skills": [...],
        "missing_skills": [...]
    }
    """

    def __init__(self):

        self.skill_groups = {
            "retrieval": [
                "retrieval",
                "search",
                "ranking",
                "recommendation",
                "matching",
                "information retrieval",
                "recommender"
            ],

            "embeddings": [
                "embedding",
                "embeddings",
                "sentence transformer",
                "sentence-transformers",
                "bge",
                "e5"
            ],

            "vector_db": [
                "faiss",
                "pinecone",
                "qdrant",
                "milvus",
                "weaviate",
                "elasticsearch",
                "opensearch"
            ],

            "evaluation": [
                "ndcg",
                "mrr",
                "map",
                "evaluation",
                "a/b testing",
                "ab testing",
                "offline benchmark"
            ],

            "production_ml": [
                "production",
                "deployed",
                "deployment",
                "serving",
                "inference",
                "scale",
                "scalable"
            ],

            "llm": [
                "llm",
                "llms",
                "fine tuning",
                "fine-tuning",
                "lora",
                "qlora",
                "peft"
            ]
        }

    def _build_candidate_text(
        self,
        candidate: Dict[str, Any]
    ) -> str:

        text_parts = []

        profile = candidate.get("profile", {})
        text_parts.append(
            str(profile.get("headline", ""))
        )

        text_parts.append(
            str(profile.get("summary", ""))
        )

        for job in candidate.get(
            "career_history",
            []
        ):

            text_parts.append(
                str(job.get("title", ""))
            )

            text_parts.append(
                str(job.get("description", ""))
            )

        skills = candidate.get(
            "skills",
            []
        )

        if isinstance(skills, list):

            for skill in skills:

                if isinstance(skill, dict):
                    text_parts.append(
                        str(skill.get("name", ""))
                    )
                else:
                    text_parts.append(
                        str(skill)
                    )

        return " ".join(
            text_parts
        ).lower()

    def calculate_score(
        self,
        candidate: Dict[str, Any]
    ) -> Dict[str, Any]:

        candidate_text = self._build_candidate_text(
            candidate
        )

        matched_skills = []
        missing_skills = []

        category_scores = {}

        total_categories = len(
            self.skill_groups
        )

        matched_categories = 0

        for category, keywords in (
            self.skill_groups.items()
        ):

            found = False

            for keyword in keywords:

                if keyword in candidate_text:

                    found = True
                    matched_skills.append(
                        keyword
                    )

            if found:
                matched_categories += 1
                category_scores[
                    category
                ] = 1.0
            else:
                category_scores[
                    category
                ] = 0.0

                missing_skills.append(
                    category
                )

        score = (
            matched_categories /
            total_categories
        )

        # Bonus if both retrieval and evaluation exist
        if (
            category_scores["retrieval"] > 0
            and
            category_scores["evaluation"] > 0
        ):
            score += 0.10

        # Bonus if both embeddings and vector DB exist
        if (
            category_scores["embeddings"] > 0
            and
            category_scores["vector_db"] > 0
        ):
            score += 0.10

        score = min(
            score,
            1.0
        )

        # --- Title relevance scoring ---
        title = str(candidate.get("profile", {}).get("current_title", "")).lower()
        positive_title_keywords = [
            "ai engineer", "ml engineer", "machine learning engineer", "data scientist",
            "search engineer", "recommendation systems", "nlp engineer",
            "ranking engineer", "information retrieval", "retrieval engineer"
        ]

        negative_title_keywords = [
            "graphic designer", "civil engineer", "mechanical engineer", "electrical engineer",
            "project manager", "marketing manager", "hr manager", "business analyst",
            "analyst", "consultant", "accountant", "sales", "recruiter", "qa engineer",
            "quality assurance", "test engineer", "support engineer", "customer support",
            "operations manager", "product manager", "scrum master", "technical writer",
            "hardware engineer", "product owner", "marketing coordinator", "hr specialist",
            "sales executive", "designer"
        ]

        title_relevance_score = 0.5
        if any(kw in title for kw in positive_title_keywords):
            title_relevance_score = 1.0
        elif any(kw in title for kw in negative_title_keywords):
            title_relevance_score = 0.0

        return {
            "skill_alignment_score": round(
                score,
                3
            ),

            "matched_skills": sorted(
                list(
                    set(matched_skills)
                )
            ),

            "missing_skills": missing_skills,

            "category_scores": category_scores,

            "title_relevance_score": round(title_relevance_score, 3)
        }


# -----------------------------
# Local Test
# -----------------------------

if __name__ == "__main__":

    sample_candidate = {
        "profile": {
            "headline":
            "Senior ML Engineer"
        },

        "career_history": [
            {
                "title":
                "ML Engineer",

                "description":
                """
                Built retrieval and ranking
                systems using FAISS and
                embeddings. Evaluated using
                NDCG and MRR.
                """
            }
        ],

        "skills": [
            "Python",
            "FAISS",
            "Sentence Transformers"
        ]
    }

    scorer = SkillAlignmentScorer()

    result = scorer.calculate_score(
        sample_candidate
    )

    print(result)