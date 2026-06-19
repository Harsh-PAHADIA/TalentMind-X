from typing import Dict, Any


class ReasonGenerator:
    """
    Generates recruiter-friendly explanations for why a candidate
    ranked highly for the Redrob Senior AI Engineer role.
    """

    def generate_reason(
        self,
        candidate: Dict[str, Any],
        semantic_score: float,
        career_data: Dict[str, Any],
        readiness_score: float,
        authenticity_data: Dict[str, Any],
        skill_data: Dict[str, Any]
    ) -> Dict[str, str]:

        profile = candidate.get("profile", {})

        title = profile.get(
            "current_title",
            profile.get("headline", "AI Professional")
        )

        years_exp = profile.get(
            "years_of_experience",
            career_data.get("years_calculated", 0)
        )

        matched_skills = skill_data.get("matched_skills", [])
        top_skills = matched_skills[:3]

        if top_skills:
            skills_text = ", ".join(top_skills)
        else:
            skills_text = "AI/ML technologies"

        authenticity_score = authenticity_data.get(
            "authenticity_score",
            1.0
        )

        product_jobs = career_data.get(
            "product_jobs",
            0
        )

        company_signal = (
            "product-company experience"
            if product_jobs > 0
            else "applied ML experience"
        )

        short_reason = (
            f"{title} with {years_exp} years experience, "
            f"strong retrieval/ranking relevance, and high recruiter readiness."
        )

        detailed_reason = (
            f"{title} with {years_exp} years of experience demonstrates strong alignment "
            f"with the Redrob Senior AI Engineer role. "
            f"The candidate achieved a semantic relevance score of "
            f"{round(semantic_score, 3)}, recruiter readiness score of "
            f"{round(readiness_score, 3)}, and authenticity score of "
            f"{round(authenticity_score, 3)}. "
            f"Key matching skills include {skills_text}. "
            f"The profile also reflects {company_signal}, making the candidate a strong fit "
            f"for production AI, retrieval, ranking, recommendation, and search systems."
        )

        return {
            "short_reason": short_reason,
            "detailed_reason": detailed_reason
        }


if __name__ == "__main__":

    generator = ReasonGenerator()

    sample_candidate = {
        "profile": {
            "current_title": "Senior AI Engineer",
            "years_of_experience": 7
        }
    }

    result = generator.generate_reason(
        candidate=sample_candidate,
        semantic_score=0.82,
        career_data={
            "career_score": 0.8,
            "product_jobs": 2,
            "years_calculated": 7
        },
        readiness_score=0.91,
        authenticity_data={
            "authenticity_score": 1.0
        },
        skill_data={
            "matched_skills": [
                "FAISS",
                "Embeddings",
                "Python",
                "Vector Search",
                "Pinecone"
            ]
        }
    )

    print("SHORT REASON:")
    print(result["short_reason"])

    print("\nDETAILED REASON:")
    print(result["detailed_reason"])