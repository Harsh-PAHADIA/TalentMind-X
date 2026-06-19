import unittest

from ranking_engine.authenticity_detector import AuthenticityDetector


class TestAuthenticityDetector(unittest.TestCase):
    def setUp(self):
        self.detector = AuthenticityDetector()

    def test_honeypot_detection(self):
        candidate = {
            'profile': {'current_title': 'AI Engineer', 'years_of_experience': 8},
            'career_history': [],
            'education': [],
            'skills': [{'name': 'LangChain', 'duration_months': 60}]
        }
        full_text = 'Senior AI Engineer with 8 years of experience in LangChain and ChatGPT.'
        result = self.detector.evaluate_candidate(candidate, full_text)
        self.assertEqual(result['flags'], [])
        self.assertEqual(result['authenticity_score'], 1.0)

    def test_keyword_stuffing_detection(self):
        candidate = {
            'profile': {'current_title': 'Senior Marketing Manager', 'years_of_experience': 10},
            'career_history': [
                {'title': 'Marketing Manager', 'company': 'Acme', 'description': 'Owned social media campaigns.', 'duration_months': 60}
            ],
            'education': [{'institution': 'State College', 'degree': 'MBA', 'field_of_study': 'Marketing', 'start_year': 2010, 'end_year': 2012}],
            'skills': [
                {'name': 'FAISS', 'duration_months': 12},
                {'name': 'Pinecone', 'duration_months': 8},
                {'name': 'RAG', 'duration_months': 10},
                {'name': 'SEO', 'duration_months': 84}
            ]
        }
        full_text = 'Senior Marketing Manager with strong FAISS, Pinecone, RAG, embeddings, and vector search knowledge.'
        result = self.detector.evaluate_candidate(candidate, full_text)
        self.assertIn('suspicious_keyword_stuffing', result['flags'])
        self.assertLess(result['authenticity_score'], 1.0)

    def test_education_conflict_detection(self):
        candidate = {
            'profile': {'current_title': 'Data Analyst', 'years_of_experience': 5},
            'career_history': [],
            'education': [
                {'institution': 'University A', 'degree': 'BSc', 'field_of_study': 'Math', 'start_year': 2018, 'end_year': 2017}
            ],
            'skills': []
        }
        result = self.detector.evaluate_candidate(candidate)
        self.assertIn('education_timeline_conflicts', result['flags'])
        self.assertEqual(result['authenticity_score'], 0.85)

    def test_impossible_skill_duration(self):
        candidate = {
            'profile': {'current_title': 'Junior Data Scientist', 'years_of_experience': 2},
            'career_history': [
                {'title': 'Data Science Intern', 'company': 'Startup', 'description': 'Worked on model pipelines.', 'duration_months': 24}
            ],
            'education': [{'institution': 'Tech Institute', 'degree': 'BTech', 'field_of_study': 'CS', 'start_year': 2013, 'end_year': 2017}],
            'skills': [{'name': 'Python', 'duration_months': 60}, {'name': 'Pandas', 'duration_months': 48}]
        }
        result = self.detector.evaluate_candidate(candidate)
        self.assertIn('impossible_skill_duration', result['flags'])
        self.assertLess(result['authenticity_score'], 1.0)

    def test_clean_profile_returns_full_score(self):
        candidate = {
            'profile': {'current_title': 'Senior Machine Learning Engineer', 'years_of_experience': 7},
            'career_history': [
                {'title': 'ML Engineer', 'company': 'BigData Inc', 'description': 'Built recommendation systems and embedding search.', 'duration_months': 84}
            ],
            'education': [{'institution': 'Institute of Technology', 'degree': 'MTech', 'field_of_study': 'Computer Science', 'start_year': 2012, 'end_year': 2017}],
            'skills': [
                {'name': 'Python', 'duration_months': 84},
                {'name': 'TensorFlow', 'duration_months': 60},
                {'name': 'PyTorch', 'duration_months': 48}
            ]
        }
        result = self.detector.evaluate_candidate(candidate)
        self.assertEqual(result['flags'], [])
        self.assertEqual(result['authenticity_score'], 1.0)


if __name__ == '__main__':
    unittest.main()
