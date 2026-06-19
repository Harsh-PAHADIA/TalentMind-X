from typing import Dict, Any, List


class FinalScorer:
    """
    Combines all ranking signals into one final score.

    Inputs:
    - semantic similarity
    - career quality
    - recruiter readiness
    - authenticity

    Output:
    - final score
    - ranking evidence
    - red flags
    """

    def __init__(self):

        self.weights = {
            "semantic": 0.30,
            "career": 0.15,
            "readiness": 0.15,
            "authenticity": 0.20,
            "skill": 0.20
        }

        self.flag_multipliers = {
            "impossible_skill_duration": 0.70,
            "education_timeline_conflicts": 0.80,
            "skill_history_mismatch": 0.40,
            "suspicious_keyword_stuffing": 0.50
        }

        self.authenticity_threshold = 0.70

    def _normalize_score(self, score: float) -> float:
        try:
            normalized = float(score)
        except (TypeError, ValueError):
            return 0.0
        return max(0.0, min(normalized, 1.0))

    def _is_failed_honeypot(self, authenticity_flags: List[str], authenticity_score: float) -> bool:
        if "suspicious_keyword_stuffing" in authenticity_flags:
            if "title_description_mismatch" in authenticity_flags:
                return True
            if authenticity_score < 0.50:
                return True
        return False

    def _apply_flag_penalties(self, authenticity_flags: List[str]) -> float:
        multiplier = 1.0
        for flag, penalty in self.flag_multipliers.items():
            if flag in authenticity_flags:
                multiplier *= penalty
        return multiplier

    def generate_final_score(
        self,
        candidate_id: str,
        semantic_score: float,
        authenticity_data: Dict[str, Any],
        readiness_score: float,
        career_data: Dict[str, Any],
        skill_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:

        authenticity_score = self._normalize_score(authenticity_data.get("authenticity_score", 1.0))
        career_score = self._normalize_score(career_data.get("career_score", 0.5))
        semantic_score = self._normalize_score(semantic_score)
        readiness_score = self._normalize_score(readiness_score)

        authenticity_flags = authenticity_data.get("flags", [])

        if self._is_failed_honeypot(authenticity_flags, authenticity_score):
            red_flags = list(set(authenticity_flags + career_data.get("flags", [])))
            red_flags.append("failed_honeypot")
            return {
                "candidate_id": candidate_id,
                "final_score": 0.0,
                "component_scores": {
                    "semantic": semantic_score,
                    "career": career_score,
                    "readiness": readiness_score,
                    "authenticity": authenticity_score
                },
                "strengths": [],
                "red_flags": red_flags,
                "years_experience": career_data.get("years_reported", 0)
            }

        # Compute AI relevance: multiply skill alignment by title relevance to check if skills are relevant to the role
        skill_alignment_score = 0.0
        title_relevance_score = 0.5
        if skill_data is not None:
            skill_alignment_score = self._normalize_score(skill_data.get("skill_alignment_score", 0.0))
            title_relevance_score = self._normalize_score(skill_data.get("title_relevance_score", 0.5))

        ai_relevance = skill_alignment_score * title_relevance_score

        base_score = (
            semantic_score * self.weights["semantic"]
            + career_score * self.weights["career"]
            + readiness_score * self.weights["readiness"]
            + authenticity_score * self.weights["authenticity"]
            + ai_relevance * self.weights["skill"]
        )

        penalty_multiplier = self._apply_flag_penalties(authenticity_flags)

        if authenticity_score < self.authenticity_threshold:
            penalty_multiplier *= 0.90

        # Penalize explicitly for unrelated or neutral titles
        if title_relevance_score <= 0.0:
            penalty_multiplier *= 0.40
        elif title_relevance_score <= 0.5:
            penalty_multiplier *= 0.70

        # Penalize candidates who are not viable due to extremely low recruiter responsiveness
        if readiness_score < 0.30:
            penalty_multiplier *= 0.20

        final_score = max(0.0, min(base_score * penalty_multiplier, 1.0))

        red_flags = list(set(authenticity_flags + career_data.get("flags", [])))
        if readiness_score < 0.30:
            red_flags.append("low_recruiter_engagement")

        strengths = []
        if semantic_score > 0.80:
            strengths.append("strong_jd_match")
        if career_score > 0.70:
            strengths.append("strong_career_profile")
        if readiness_score > 0.70:
            strengths.append("high_recruiter_readiness")
        if authenticity_score > 0.80:
            strengths.append("high_authenticity")

        return {
            "candidate_id": candidate_id,
            "final_score": round(final_score, 4),
            "component_scores": {
                "semantic": round(semantic_score, 3),
                "career": round(career_score, 3),
                "readiness": round(readiness_score, 3),
                "authenticity": round(authenticity_score, 3)
            },
            "strengths": strengths,
            "red_flags": red_flags,
            "years_experience": career_data.get("years_reported", 0)
        }


# ----------------------------------
# Quick Local Test
# ----------------------------------

if __name__ == "__main__":

    scorer = FinalScorer()

    result = scorer.generate_final_score(
        candidate_id="candidate_001",

        semantic_score=0.91,

        authenticity_data={
            "authenticity_score": 0.88,
            "flags": []
        },

        readiness_score=0.82,

        career_data={
            "career_score": 0.79,
            "flags": [
                "product_company_experience"
            ],
            "years_reported": 6
        }
    )

    print(result)