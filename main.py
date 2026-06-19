import csv
import logging
from pathlib import Path
from typing import Dict, Any, Iterable, List

from tqdm import tqdm

from preprocessing.parse_candidates import CandidateStreamer
from ranking_engine.authenticity_detector import AuthenticityDetector
from ranking_engine.career_quality import CareerQualityScorer
from ranking_engine.final_score import FinalScorer
from ranking_engine.reason_generator import ReasonGenerator
from ranking_engine.recruiter_readiness import RecruiterReadiness
from ranking_engine.semantic_retrieval import SemanticRetriever
from ranking_engine.skill_alignment import SkillAlignmentScorer


logger = logging.getLogger(__name__)


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def read_job_description(root_path: Path) -> str:
    docx_path = root_path / "data" / "job_description.docx"
    if docx_path.exists():
        try:
            from docx import Document
        except ImportError as exc:
            logger.error(
                "python-docx is required to read %s. Install it before running the pipeline.",
                docx_path,
            )
            raise

        document = Document(docx_path)
        paragraphs = [p.text.strip() for p in document.paragraphs if p.text and p.text.strip()]
        jd_text = "\n".join(paragraphs).strip()

        logger.info("Loaded job description from %s", docx_path)
        return jd_text

    primary_path = root_path / "job_description.md"
    fallback_path = root_path / "data" / "job_description.md"

    if primary_path.exists():
        logger.info(f"Loading job description from {primary_path}")
        return primary_path.read_text(encoding="utf-8")

    if fallback_path.exists():
        logger.info(f"Loading job description from {fallback_path}")
        return fallback_path.read_text(encoding="utf-8")

    logger.warning(
        "job_description.docx not found. Falling back to a default Senior AI Engineer description."
    )
    return (
        "Senior AI Engineer with 5-9 years of experience. Must have production experience "
        "building embeddings-based retrieval systems, vector database integrations, and "
        "ranking pipelines. Preference for candidates with strong Python, ML infrastructure, "
        "and evaluation framework experience."
    )


def load_retrieved_candidate_ids(retriever: SemanticRetriever, query_text: str) -> List[Dict[str, Any]]:
    logger.info("Starting semantic retrieval for top candidates")
    results = retriever.retrieve(query_text, k=retriever.top_k)
    logger.info(f"Semantic retrieval returned {len(results)} candidates")
    return results


def stream_top_candidates(
    candidates_path: Path,
    selected_ids: set,
) -> Iterable[Dict[str, Any]]:
    streamer = CandidateStreamer(str(candidates_path))
    remaining = set(selected_ids)

    with tqdm(total=len(selected_ids), desc="Collecting top candidates", unit="candidate") as progress:
        for candidate in streamer.stream_candidates():
            candidate_id = candidate.get("candidate_id")
            if not candidate_id:
                continue
            if candidate_id in remaining:
                remaining.remove(candidate_id)
                progress.update(1)
                yield candidate
                if not remaining:
                    break

    if remaining:
        logger.warning(
            "Did not find %d retrieved candidate(s) in %s",
            len(remaining),
            candidates_path,
        )


def safe_score(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def build_output_rows(
    candidate_rows: Iterable[Dict[str, Any]],
    semantic_map: Dict[str, float],
    authenticity_detector: AuthenticityDetector,
    readiness_scorer: RecruiterReadiness,
    career_scorer: CareerQualityScorer,
    skill_scorer: SkillAlignmentScorer,
    final_scorer: FinalScorer,
    reason_generator: ReasonGenerator,
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    for candidate in tqdm(candidate_rows, total=len(semantic_map), desc="Scoring candidates"):
        candidate_id = candidate.get("candidate_id")
        if not candidate_id:
            logger.warning("Skipping candidate with missing candidate_id")
            continue

        try:
            semantic_score = safe_score(semantic_map.get(candidate_id, 0.0), 0.0)
            authenticity_data = authenticity_detector.evaluate_candidate(candidate)
            readiness_score = readiness_scorer.calculate_readiness_score(candidate.get("redrob_signals", {}))
            career_data = career_scorer.calculate_score(candidate)
            skill_data = skill_scorer.calculate_score(candidate)

            final_data = final_scorer.generate_final_score(
                candidate_id=candidate_id,
                semantic_score=semantic_score,
                authenticity_data=authenticity_data,
                readiness_score=readiness_score,
                career_data=career_data,
                skill_data=skill_data,
            )

            reasoning = reason_generator.generate_reason(
                candidate=candidate,
                semantic_score=semantic_score,
                career_data=career_data,
                readiness_score=readiness_score,
                authenticity_data=authenticity_data,
                skill_data=skill_data,
            )

            rows.append(
                {
                    "candidate_id": candidate_id,
                    "final_score": final_data["final_score"],
                    "reasoning": reasoning,
                    "semantic_score": round(semantic_score, 3),
                    "career_score": round(career_data.get("career_score", 0.0), 3),
                    "readiness_score": round(readiness_score, 3),
                    "authenticity_score": round(authenticity_data.get("authenticity_score", 0.0), 3),
                    "skill_alignment_score": safe_score(skill_data.get("skill_alignment_score", 0.0), 0.0),
                    "red_flags": sorted(set(final_data.get("red_flags", []))),
                    "skill_history_mismatch": "skill_history_mismatch" in authenticity_data.get("flags", []),
                }
            )

        except Exception as exc:
            logger.exception("Failed to score candidate %s: %s", candidate_id, exc)

    return rows


def validate_submission_rows(rows: List[Dict[str, Any]]) -> None:
    if len(rows) != 100:
        raise ValueError(f"Submission must contain exactly 100 rows, found {len(rows)}")

    candidate_ids = [row["candidate_id"] for row in rows]
    blank_ids = [cid for cid in candidate_ids if not cid or not str(cid).strip()]
    if blank_ids:
        raise ValueError("Submission contains blank candidate_id values")

    if len(set(candidate_ids)) != len(candidate_ids):
        raise ValueError("Submission contains duplicate candidate_id values")

    ranks = [row["rank"] for row in rows]
    if set(ranks) != set(range(1, 101)):
        raise ValueError("Submission ranks must contain every integer from 1 to 100 exactly once")

    scores = [row["score"] for row in rows]
    if any(score is None for score in scores):
        raise ValueError("Submission contains missing score values")
    if any(score < 0.0 or score > 1.0 for score in scores):
        raise ValueError("Submission scores must be between 0.0 and 1.0")

    for i in range(1, len(scores)):
        if scores[i] > scores[i - 1] + 1e-9:
            raise ValueError(
                f"Scores must be non-increasing by rank; row {i+1} has score {scores[i]} greater than previous score {scores[i-1]}"
            )

    missing_reasons = [row for row in rows if not row.get("reasoning") or not str(row["reasoning"]).strip()]
    if missing_reasons:
        raise ValueError("Submission contains missing reasoning for one or more candidates")


def write_final_submission_csv(output_path: Path, rows: List[Dict[str, Any]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["candidate_id", "rank", "score", "reasoning"]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "candidate_id": row["candidate_id"],
                "rank": row["rank"],
                "score": f"{row['score']:.4f}",
                "reasoning": row["reasoning"],
            })

    logger.info("Saved final submission to %s", output_path)


def log_top20_summary(rows: List[Dict[str, Any]]) -> None:
    top20 = rows[:20]
    if not top20:
        return

    avg_authenticity = sum(row["authenticity_score"] for row in top20) / len(top20)
    avg_readiness = sum(row["readiness_score"] for row in top20) / len(top20)
    avg_career = sum(row["career_score"] for row in top20) / len(top20)
    avg_skill_alignment = sum(row["skill_alignment_score"] for row in top20) / len(top20)

    severe_count = sum(1 for row in top20 if row.get("authenticity_score", 0.0) < 0.70)
    mismatch_count = sum(1 for row in top20 if row.get("skill_history_mismatch"))

    logger.info(
        "Top 20 summary: avg_authenticity=%.3f, avg_readiness=%.3f, avg_career=%.3f, avg_skill_alignment=%.3f",
        avg_authenticity,
        avg_readiness,
        avg_career,
        avg_skill_alignment,
    )

    if severe_count > 2:
        logger.warning(
            "Top 20 has %d candidates (%.1f%%) with authenticity < 0.70",
            severe_count,
            severe_count / len(top20) * 100,
        )
    if mismatch_count > 4:
        logger.warning(
            "Top 20 has %d candidates (%.1f%%) with skill_history_mismatch",
            mismatch_count,
            mismatch_count / len(top20) * 100,
        )


def main() -> None:
    setup_logging()

    project_root = Path(__file__).resolve().parent
    data_path = project_root / "data" / "candidates.jsonl"
    output_path = project_root / "output" / "top_100_candidates.csv"
    jd_text = read_job_description(project_root)

    if not data_path.exists():
        logger.error("Candidate data file not found at %s", data_path)
        raise FileNotFoundError(data_path)

    retriever = SemanticRetriever(top_k=500)
    # Use a focused query to target the core technical requirements and filter out document noise
    retrieval_query = (
        "Senior AI Engineer machine learning ML retrieval ranking embeddings "
        "vector database search evaluation NDCG MRR python"
    )
    retrieved_results = load_retrieved_candidate_ids(retriever, retrieval_query)
    retrieved_ids = [result["candidate_id"] for result in retrieved_results]
    semantic_map = {result["candidate_id"]: result["semantic_score"] for result in retrieved_results}

    if not retrieved_ids:
        logger.error("No candidates retrieved from semantic search.")
        return

    authenticity_detector = AuthenticityDetector()
    readiness_scorer = RecruiterReadiness()
    career_scorer = CareerQualityScorer()
    skill_scorer = SkillAlignmentScorer()
    final_scorer = FinalScorer()
    reason_generator = ReasonGenerator()

    candidate_rows = stream_top_candidates(data_path, set(retrieved_ids))
    scored_rows = build_output_rows(
        candidate_rows=candidate_rows,
        semantic_map=semantic_map,
        authenticity_detector=authenticity_detector,
        readiness_scorer=readiness_scorer,
        career_scorer=career_scorer,
        skill_scorer=skill_scorer,
        final_scorer=final_scorer,
        reason_generator=reason_generator,
    )

    if not scored_rows:
        logger.error("No candidates were scored. Exiting.")
        return

    scored_rows.sort(key=lambda row: row["final_score"], reverse=True)
    scored_rows = scored_rows[:100]

    for rank, row in enumerate(scored_rows, start=1):
        row["rank"] = rank
        row["score"] = round(row["final_score"], 4)

    validate_submission_rows(scored_rows)
    log_top20_summary(scored_rows)

    output_path = project_root / "output" / "final_submission.csv"
    write_final_submission_csv(output_path, scored_rows)
    logger.info("Ranking pipeline completed successfully.")


if __name__ == "__main__":
    main()
