from typing import Dict, Any

class CareerQualityScorer:
    """
    Evaluates the quality of a candidate's career trajectory.

    Signals:
    - Product company experience
    - Services-only penalty
    - Job hopping detection
    - Seniority progression
    - Experience consistency
    - JD experience alignment
    """

    def __init__(self):
        self.services_firms = {
            "tcs",
            "infosys",
            "wipro",
            "accenture",
            "cognizant",
            "capgemini",
            "tech mahindra",
            "hcl",
            "mindtree",
            "ltimindtree"
        }

        self.product_companies = {
            "google",
            "amazon",
            "microsoft",
            "meta",
            "uber",
            "atlassian",
            "swiggy",
            "zomato",
            "flipkart",
            "razorpay",
            "paytm",
            "phonepe",
            "linkedin",
            "airbnb",
            "netflix"
        }

        self.senior_keywords = {
            "senior",
            "lead",
            "staff",
            "principal",
            "manager",
            "director",
            "head"
        }

    def calculate_score(self, candidate: Dict[str, Any]) -> Dict[str, Any]:
        career_history = candidate.get("career_history", [])
        profile = candidate.get("profile", {})

        if not career_history:
            return {
                "career_score": 0.30,
                "flags": ["no_career_history"],
                "years_calculated": 0
            }

        score = 0.50
        flags = []

        total_jobs = len(career_history)

        services_jobs = 0
        product_jobs = 0
        senior_roles = 0
        total_months = 0

        for job in career_history:
            company = str(job.get("company_name", "")).lower()
            title = str(job.get("title", "")).lower()
            duration = job.get("duration_months", 0)

            if isinstance(duration, (int, float)):
                total_months += duration

            if any(firm in company for firm in self.services_firms):
                services_jobs += 1

            if any(prod in company for prod in self.product_companies):
                product_jobs += 1

            if any(keyword in title for keyword in self.senior_keywords):
                senior_roles += 1

        # -------------------------
        # Services vs Product
        # -------------------------

        if services_jobs == total_jobs:
            score -= 0.20
            flags.append("pure_services_background")

        if product_jobs > 0:
            score += 0.15
            flags.append("product_company_experience")

        # -------------------------
        # Tenure Analysis
        # -------------------------

        avg_tenure = total_months / total_jobs if total_jobs > 0 else 0

        if total_jobs >= 3 and avg_tenure < 18:
            score -= 0.15
            flags.append("potential_job_hopper")
        elif avg_tenure >= 24:
            score += 0.10

        # -------------------------
        # Seniority Progression
        # -------------------------

        if senior_roles > 0:
            score += 0.10
            flags.append("senior_role_experience")

        # -------------------------
        # Experience Calculation
        # -------------------------

        calculated_years = round(total_months / 12, 1)
        reported_years = profile.get("years_of_experience", calculated_years)

        try:
            reported_years = float(reported_years)
        except (TypeError, ValueError):
            reported_years = calculated_years

        # -------------------------
        # Consistency Check
        # -------------------------

        if abs(reported_years - calculated_years) > 3:
            score -= 0.10
            flags.append("experience_mismatch")

        # -------------------------
        # JD Experience Match
        # -------------------------

        if 4 <= reported_years <= 10:
            score += 0.10
            flags.append("experience_range_match")

        # -------------------------
        # Clamp Score
        # -------------------------

        score = max(0.0, min(1.0, score))

        return {
            "career_score": round(score, 3),
            "flags": flags,
            "years_calculated": calculated_years,
            "years_reported": reported_years,
            "services_jobs": services_jobs,
            "product_jobs": product_jobs,
            "avg_tenure_months": round(avg_tenure, 1)
        }


# -----------------------------------
# Quick Local Test
# -----------------------------------

if __name__ == "__main__":
    sample_candidate = {
        "profile": {
            "years_of_experience": 6
        },
        "career_history": [
            {
                "company_name": "Swiggy",
                "title": "Software Engineer",
                "duration_months": 24
            },
            {
                "company_name": "Uber",
                "title": "Senior ML Engineer",
                "duration_months": 36
            }
        ]
    }

    scorer = CareerQualityScorer()
    result = scorer.calculate_score(sample_candidate)
    print(result)
