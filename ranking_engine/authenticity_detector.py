import re
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional


class AuthenticityDetector:
    """Heuristic authenticity scoring for Redrob candidate ranking.

    Designed for CPU-only evaluation over large candidate sets. This class
    is deterministic and avoids generative models.
    """

    RECENT_TOOL_RELEASE_YEARS = {
        'langchain': 2022,
        'qlora': 2023,
        'llamaindex': 2022,
        'chatgpt': 2022,
        'gpt-4': 2023,
        'mistral': 2023,
    }

    TECHNICAL_ROLE_INDICATORS = [
        'engineer', 'developer', 'data scientist', 'machine learning', 'ml', 'ai',
        'scientist', 'architect', 'researcher'
    ]

    NON_TECH_ROLE_INDICATORS = [
        'marketing', 'sales', 'hr', 'recruiter', 'finance', 'operations', 'account',
        'customer success', 'business development', 'bd', 'product owner'
    ]

    SUSPICIOUS_KEYWORDS = {
        'rag', 'faiss', 'pinecone', 'milvus', 'weaviate', 'qdrant', 'embeddings',
        'transformers', 'llm', 'llms', 'langchain', 'chatgpt', 'gpt-4', 'gpt4',
        'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'mlops', 'deepspeed',
        'vector database', 'vector db', 'retrieval', 'prompt engineering'
    }

    FLAG_WEIGHTS = {
        'title_description_mismatch': 0.18,
        'skill_history_mismatch': 0.20,
        'unrealistic_experience_claims': 0.20,
        'education_timeline_conflicts': 0.15,
        'impossible_skill_duration': 0.15,
        'suspicious_keyword_stuffing': 0.20,
    }

    def __init__(self) -> None:
        pattern = (
            r'(?P<years>\d{1,2})\+?\s+years?\s+(experience|exp)?\s*'
            r'(in|with|using)?\s*(?P<tool>'
            + '|'.join(map(re.escape, self.RECENT_TOOL_RELEASE_YEARS.keys()))
            + r')'
        )
        self._recent_tool_pattern = re.compile(pattern, re.IGNORECASE)
        self._word_pattern = re.compile(r"\b[\w\-\+]+\b", re.IGNORECASE)

    def evaluate_candidate(
        self,
        candidate: Dict[str, Any],
        full_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Return a continuous authenticity score and a list of flags."""
        full_text = full_text or self._build_candidate_text(candidate)
        text = self._normalize_text(full_text)

        flags: List[str] = []

        if self.title_description_mismatch(candidate, text):
            flags.append('title_description_mismatch')
        if self.skill_history_mismatch(candidate, text):
            flags.append('skill_history_mismatch')
        if self.unrealistic_experience_claims(candidate, text):
            flags.append('unrealistic_experience_claims')
        if self.education_timeline_conflicts(candidate):
            flags.append('education_timeline_conflicts')
        if self.impossible_skill_duration(candidate):
            flags.append('impossible_skill_duration')
        if self.suspicious_keyword_stuffing(candidate, text):
            flags.append('suspicious_keyword_stuffing')

        return {
            'authenticity_score': self._score_from_flags(flags),
            'flags': flags,
        }

    def title_description_mismatch(self, candidate: Dict[str, Any], full_text: str) -> bool:
        current_title = str(candidate.get('profile', {}).get('current_title', '')).lower()
        if not current_title:
            return False

        normalized_text = self._normalize_text(full_text)
        tech_hits = self._count_keyword_hits(normalized_text, self.SUSPICIOUS_KEYWORDS)
        nontech_title = any(token in current_title for token in self.NON_TECH_ROLE_INDICATORS)
        tech_title = any(token in current_title for token in self.TECHNICAL_ROLE_INDICATORS)

        if nontech_title and tech_hits >= 4:
            return True
        if tech_title and tech_hits <= 1:
            return True
        if tech_title and 'marketing' in normalized_text and tech_hits <= 1:
            return True

        return False

    def skill_history_mismatch(self, candidate: Dict[str, Any], full_text: str) -> bool:
        skill_names = self._extract_skill_names(candidate.get('skills', []))
        if len(skill_names) < 4:
            return False

        support_text = self._normalize_text(' '.join(self._career_and_education_text(candidate)))
        if not support_text:
            return False

        unsupported = sum(1 for skill in skill_names if skill not in support_text)
        unsupported_ratio = unsupported / len(skill_names)

        if not self._has_technical_career_history(candidate):
            return unsupported_ratio >= 0.75

        return unsupported_ratio >= 0.9

    def unrealistic_experience_claims(self, candidate: Dict[str, Any], full_text: str) -> bool:
        profile_years = self._safe_number(candidate.get('profile', {}).get('years_of_experience'))
        if profile_years is None:
            return False

        total_months = self._career_total_duration(candidate)
        if total_months > 0 and abs(profile_years * 12 - total_months) > 18:
            return True

        title = str(candidate.get('profile', {}).get('current_title', '')).lower()
        if profile_years < 3 and any(term in title for term in ('senior', 'lead', 'principal', 'director', 'head', 'chief', 'architect')):
            return True

        if self._recent_tool_claims(full_text):
            return True

        return False

    def _recent_tool_claims(self, full_text: str) -> bool:
        for match in self._recent_tool_pattern.finditer(self._normalize_text(full_text)):
            years = self._safe_int(match.group('years'))
            tool = match.group('tool').lower()
            if years is None or tool not in self.RECENT_TOOL_RELEASE_YEARS:
                continue
            release_year = self.RECENT_TOOL_RELEASE_YEARS[tool]
            allowed_months = self._months_since_year(release_year) + 6
            if years * 12 > allowed_months:
                return True
        return False

    def education_timeline_conflicts(self, candidate: Dict[str, Any]) -> bool:
        education = candidate.get('education', [])
        if not isinstance(education, list) or not education:
            return False

        parsed_intervals = []
        current_year = datetime.utcnow().year

        for record in education:
            start_year = self._safe_int(record.get('start_year'))
            end_year = self._safe_int(record.get('end_year'))
            if start_year is None or end_year is None:
                continue
            if start_year > end_year:
                return True
            if start_year > current_year + 1 or end_year > current_year + 1:
                return True
            parsed_intervals.append((start_year, end_year))

        parsed_intervals.sort()
        for (start_a, end_a), (start_b, end_b) in zip(parsed_intervals, parsed_intervals[1:]):
            if start_b < end_a:
                return True

        return False

    def impossible_skill_duration(self, candidate: Dict[str, Any]) -> bool:
        profile_years = self._safe_number(candidate.get('profile', {}).get('years_of_experience'))
        total_months = self._career_total_duration(candidate)
        allowed_months = max((profile_years or 0) * 12, total_months, 12) + 12

        for skill in candidate.get('skills', []):
            duration = self._safe_int(skill.get('duration_months') if isinstance(skill, dict) else None)
            if duration is None:
                continue
            if duration > allowed_months:
                return True
            skill_name = str(skill.get('name', skill)).lower() if isinstance(skill, dict) else str(skill).lower()
            recent_tool_excess = any(
                tool in skill_name and duration > self._months_since_year(release_year) + 12
                for tool, release_year in self.RECENT_TOOL_RELEASE_YEARS.items()
            )
            if recent_tool_excess:
                return True

        return False

    def suspicious_keyword_stuffing(self, candidate: Dict[str, Any], full_text: str) -> bool:
        normalized_text = self._normalize_text(full_text)
        suspicious_hits = self._count_keyword_hits(normalized_text, self.SUSPICIOUS_KEYWORDS)
        title = str(candidate.get('profile', {}).get('current_title', '')).lower()
        nontech_title = any(token in title for token in self.NON_TECH_ROLE_INDICATORS)
        token_count = len(self._tokenize(normalized_text))

        if suspicious_hits >= 4 and nontech_title:
            return True
        if suspicious_hits >= 6 and token_count < 140:
            return True
        if suspicious_hits >= 5 and not self._has_technical_career_history(candidate):
            return True

        return False

    def _score_from_flags(self, flags: List[str]) -> float:
        penalty = sum(self.FLAG_WEIGHTS.get(flag, 0.15) for flag in flags)
        score = max(0.0, 1.0 - min(penalty, 0.95))
        return round(score, 3)

    def _career_total_duration(self, candidate: Dict[str, Any]) -> int:
        career_history = candidate.get('career_history', [])
        if not isinstance(career_history, list):
            return 0

        total_months = 0
        for job in career_history:
            duration = self._safe_int(job.get('duration_months'))
            if duration is not None and duration >= 0:
                total_months += duration
                continue
            start_date = self._safe_date(job.get('start_date'))
            end_date = self._safe_date(job.get('end_date'))
            if start_date and end_date and end_date >= start_date:
                total_months += int((end_date - start_date).days / 30)
        return total_months

    def _build_candidate_text(self, candidate: Dict[str, Any]) -> str:
        parts: List[str] = []
        profile = candidate.get('profile', {})
        for field in ('headline', 'summary', 'current_title', 'current_company'):
            parts.append(str(profile.get(field, '') or ''))

        for job in candidate.get('career_history', []):
            parts.append(str(job.get('title', '') or ''))
            parts.append(str(job.get('company', '') or ''))
            parts.append(str(job.get('description', '') or ''))

        for record in candidate.get('education', []):
            parts.append(str(record.get('degree', '') or ''))
            parts.append(str(record.get('field_of_study', '') or ''))
            parts.append(str(record.get('institution', '') or ''))

        for certification in candidate.get('certifications', []):
            parts.append(str(certification.get('name', '') or ''))

        for skill_name in self._extract_skill_names(candidate.get('skills', [])):
            parts.append(skill_name)

        return ' '.join(part for part in parts if part)

    def _career_and_education_text(self, candidate: Dict[str, Any]) -> List[str]:
        parts: List[str] = []
        for job in candidate.get('career_history', []):
            parts.append(str(job.get('title', '') or ''))
            parts.append(str(job.get('company', '') or ''))
            parts.append(str(job.get('description', '') or ''))
        for record in candidate.get('education', []):
            parts.append(str(record.get('degree', '') or ''))
            parts.append(str(record.get('field_of_study', '') or ''))
            parts.append(str(record.get('institution', '') or ''))
        return [part for part in parts if part]

    def _extract_skill_names(self, skills: Any) -> List[str]:
        if not isinstance(skills, list):
            return []
        names: List[str] = []
        for skill in skills:
            if isinstance(skill, dict):
                name = skill.get('name')
            else:
                name = skill
            if name is None:
                continue
            cleaned = str(name).strip().lower()
            if cleaned:
                names.append(cleaned)
        return names

    def _count_keyword_hits(self, text: str, keywords: Iterable[str]) -> int:
        return sum(1 for keyword in keywords if keyword in text)

    def _normalize_text(self, text: str) -> str:
        return ' '.join(str(text or '').lower().split())

    def _tokenize(self, text: str) -> List[str]:
        return [match.group(0) for match in self._word_pattern.finditer(text)]

    def _has_technical_career_history(self, candidate: Dict[str, Any]) -> bool:
        for job in candidate.get('career_history', []):
            title = str(job.get('title', '')).lower()
            description = str(job.get('description', '')).lower()
            if any(term in title or term in description for term in self.TECHNICAL_ROLE_INDICATORS):
                return True
        return False

    def _safe_number(self, value: Any) -> Optional[float]:
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def _safe_int(self, value: Any) -> Optional[int]:
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def _safe_date(self, value: Any) -> Optional[datetime]:
        if not isinstance(value, str):
            return None
        for fmt in ('%Y-%m-%d', '%Y/%m/%d', '%Y'):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        return None

    def _months_since_year(self, year: int) -> int:
        current_year = datetime.utcnow().year
        return max(0, (current_year - year) * 12)


if __name__ == '__main__':
    detector = AuthenticityDetector()
    candidate = {
        'profile': {
            'years_of_experience': 8,
            'current_title': 'Lead AI Engineer',
            'headline': 'AI leader with end-to-end retrieval and embedding systems.',
            'summary': 'Experienced in Python, LangChain, ChatGPT, and RAG architectures.'
        },
        'career_history': [
            {
                'company': 'TechLabs',
                'title': 'Senior Software Engineer',
                'start_date': '2018-01-01',
                'end_date': '2023-01-01',
                'duration_months': 60,
                'description': 'Built recommendation systems and vector search infrastructure.'
            }
        ],
        'education': [
            {'institution': 'State University', 'degree': 'B.Tech', 'field_of_study': 'Computer Science', 'start_year': 2013, 'end_year': 2017}
        ],
        'skills': [
            {'name': 'Python', 'proficiency': 'expert', 'endorsements': 15, 'duration_months': 72},
            {'name': 'LangChain', 'proficiency': 'advanced', 'endorsements': 3, 'duration_months': 18}
        ]
    }
    print(detector.evaluate_candidate(candidate))
