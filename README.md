<div align="center">

# TalentMind-X 🚀
**Redrob AI Engineer Hackathon 2026**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FAISS](https://img.shields.io/badge/FAISS-Vector%20Search-orange.svg)](https://github.com/facebookresearch/faiss)
[![Sentence-Transformers](https://img.shields.io/badge/Sentence--Transformers-all--MiniLM--L6--v2-green.svg)](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌐 Live Demo

[![Open Streamlit App](https://img.shields.io/badge/Live%20Demo-Streamlit-red?logo=streamlit)](https://talentmind-x.streamlit.app/)

🔗 https://talentmind-x.streamlit.app/

*An end-to-end, high-precision AI candidate ranking pipeline designed to evaluate 100,000 profiles with deep semantic understanding, authenticity validation, and recruiter-readiness scoring.*

[**Methodology**](./docs/methodology.md) | [**Evaluation**](./docs/evaluation.md)

</div>

---

## 📖 Overview

TalentMind-X solves the "needle in a haystack" problem of technical recruitment. In a pool of 100,000 candidates, simple keyword matching fails—often prioritizing candidates who stuff resumes with buzzwords over true subject matter experts. 

TalentMind-X utilizes a multi-stage **Retrieval-Augmented Ranking (RAR)** pipeline to surface elite AI Engineers who have genuine production experience, high authenticity, and proven recruiter readiness.

### Key Features
- **⚡ Semantic Vector Retrieval**: FAISS-powered nearest-neighbor search to parse candidate histories against complex Job Descriptions (JDs).
- **🛡️ Authenticity Detection**: Algorithmic penalty system to filter out "honeypot" profiles, timeline discrepancies, and keyword-stuffers.
- **💼 Career Trajectory Modeling**: Evaluates product-company exposure, seniority progression, and job stability.
- **🎯 Skill Alignment Scoring**: Deep tech-stack matching specifically tuned for modern AI/ML tooling (Vector DBs, Retrieval Systems, LLMs).
- **🧠 Dynamic Explainability**: Automated generation of detailed, transparent reasoning for why a candidate was ranked highly, designed for human-in-the-loop (HITL) review.

---

## 🖥️ Dashboard Preview

<p align="center">
  <img src="assets/dashboard-overview.png" width="95%" alt="TalentMind-X Dashboard Overview" />
</p>

<br />

<p align="center">
  <img src="assets/candidate-explorer.png" width="95%" alt="Candidate Explorer and Detailed Reasoning" />
</p>

---

## 🌐 Live Application

🔗 https://talentmind-x.streamlit.app/

Users can:
* Explore the ranking pipeline
* Search candidate rankings
* View explainable AI reasoning
* Download final submission CSV

---

## ⚡ Performance Highlights

* **100,000** Candidate Profiles Indexed
* **Top 500** Semantic Retrieval
* **Top 100** Final Ranking
* **Explainable AI** Ranking Reasons
* **Real-Time** Interactive Dashboard

---

## 🏗️ System Architecture

<p align="center">
  <img src="assets/architecture.png" width="95%" alt="TalentMind-X System Architecture" />
</p>

---

## 🛠️ Technical Stack

* **Language:** Python
* **Vector Index:** FAISS (Facebook AI Similarity Search)
* **Embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)
* **Dashboard:** Streamlit
* **Data Processing:** Pandas, NumPy
* **Machine Learning:** Scikit-Learn

---

## ⚙️ Repository Structure

```text
TalentMind-X/
├── app/                    # Streamlit dashboard application
├── assets/                 # Screenshots and architectural diagrams
├── data/                   # Raw JSONL candidates and DOCX Job Descriptions
├── docs/                   # Extended methodology and evaluation reports
├── models/                 # Local embeddings and serialized FAISS indices
├── preprocessing/          # Scripts for parsing profiles and building FAISS indices
├── ranking_engine/         # Core logic: Scoring modules, Authenticity, Final Ranker
├── output/                 # Final submission outputs (CSV format)
├── main.py                 # Primary entry point to trigger the pipeline
└── requirements.txt        # Python dependencies
```

---

## 🚀 Quick Start

### 1. Installation

Clone the repository and install the required dependencies:

```bash
git clone https://github.com/Harsh-PAHADIA/TalentMind-X.git
cd TalentMind-X
pip install -r requirements.txt
```

### 2. Build Vector Index

Process the 100,000 raw profiles and generate the FAISS index:

```bash
python preprocessing/create_faiss_index.py
```

### 3. Run Pipeline

Execute the full ranking and extraction pipeline:

```bash
python main.py
```

The top 100 ranked candidates will be available in `output/final_submission.csv`.

---

## 📊 Evaluation & Metrics

Our rigorous testing demonstrated a **100% true-positive relevance rate** within the Top 20 candidates, successfully filtering out noise from similar but distinct roles (e.g., Data Analysts, Backend Engineers). 

For a deep dive into our testing procedures and ranking metrics, see our [Evaluation Report](./docs/evaluation.md).

---

## 🔮 Future Roadmap

- **Graph Database Integration**: Migrate from pure vector search to a Knowledge Graph (e.g., Neo4j) to capture relational semantics between skills and companies.
- **Agentic Reviewing**: Deploy an LLM-based agent to conduct automated, conversational technical interviews with the top 50 candidates.
- **Bias Mitigation**: Implement adversarial debiasing to ensure rankings are independent of inferred demographic markers.

---

## 👩‍💻 Author

**Harshita Pahadia**  
B.Tech Materials Science & Engineering (Minor in Artificial Intelligence)  
Indian Institute of Technology Jodhpur  

GitHub: https://github.com/Harsh-PAHADIA

---

Built for the Redrob AI Engineer Hackathon 2026 🚀
