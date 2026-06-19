import streamlit as st
import pandas as pd
from pathlib import Path

# --- Configuration ---
st.set_page_config(
    page_title="TalentMind-X Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- File Paths ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "output" / "final_submission.csv"

@st.cache_data
def load_data():
    """Loads the final submission CSV and caches it."""
    if not CSV_PATH.exists():
        return None
    try:
        return pd.read_csv(CSV_PATH)
    except Exception as e:
        st.error(f"Error loading CSV: {e}")
        return None

def main():
    # --- SECTION 1: Header ---
    st.title("🚀 TalentMind-X")
    st.subheader("AI-Powered Candidate Discovery Engine")
    st.markdown(
        "An end-to-end, high-precision AI candidate ranking pipeline evaluating 100,000 profiles "
        "with deep semantic understanding, authenticity validation, and recruiter-readiness scoring."
    )
    st.markdown("---")

    # --- SECTION 2: Pipeline Overview ---
    st.header("⚙️ Pipeline Overview")
    
    # We use columns to visually represent the pipeline steps
    cols = st.columns(6)
    steps = [
        ("📄 Job Description", "Input"),
        ("🔍 Semantic Retrieval", "FAISS"),
        ("🎯 Skill Alignment", "Scoring"),
        ("🛡️ Authenticity Detection", "Scoring"),
        ("💼 Recruiter Readiness", "Scoring"),
        ("🏆 Final Ranking", "Output")
    ]
    
    for col, (title, subtitle) in zip(cols, steps):
        with col:
            # Applying a small success styling to the final step to make it pop
            if "Final Ranking" in title:
                st.success(f"**{title}**\n\n*{subtitle}*")
            else:
                st.info(f"**{title}**\n\n*{subtitle}*")
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")

    # --- SECTION 3: Metrics ---
    st.header("📊 Processing Metrics")
    m1, m2, m3 = st.columns(3)
    
    with m1:
        st.metric(label="Candidates Indexed", value="100,000")
    with m2:
        st.metric(label="Retrieved Candidates", value="500")
    with m3:
        st.metric(label="Final Ranked Candidates", value="100")
        
    st.markdown("---")

    # Load the CSV data
    df = load_data()

    if df is None:
        st.error(f"⚠️ Could not find submission CSV at `{CSV_PATH}`.")
        st.info("Please ensure the TalentMind-X ranking pipeline has been run and generated `output/final_submission.csv`.")
        return

    # --- SECTION 4: Submission Results ---
    st.header("📋 Submission Results")
    
    # Search functionality
    search_id = st.text_input("🔍 Search by Candidate ID:", placeholder="e.g., CAND_0046064")
    
    display_df = df.copy()
    if search_id:
        # Filter dataframe safely handling case and NA values
        display_df = df[df["candidate_id"].astype(str).str.contains(search_id, case=False, na=False)]
    
    # Display interactive dataframe
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=400
    )
    st.markdown("---")

    # --- SECTION 5: Candidate Explorer ---
    st.header("🔎 Candidate Explorer")
    
    # Allow empty default selection
    candidate_list = [""] + df["candidate_id"].astype(str).tolist()
    selected_candidate = st.selectbox("Select a Candidate to view detailed reasoning:", candidate_list)
    
    if selected_candidate:
        cand_data = df[df["candidate_id"].astype(str) == selected_candidate].iloc[0]
        
        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            st.metric("Candidate ID", str(cand_data['candidate_id']))
        with c2:
            st.metric("Rank", str(cand_data['rank']))
        with c3:
            # Handle possible float conversion for formatting
            try:
                score_val = float(cand_data['score'])
                st.metric("Final Score", f"{score_val:.4f}")
            except (ValueError, TypeError):
                st.metric("Final Score", str(cand_data['score']))
        
        st.markdown("**Reasoning Generator Output:**")
        st.info(cand_data['reasoning'])

    st.markdown("---")

    # --- SECTION 6: Top 10 Candidates ---
    st.header("🌟 Top 10 Candidates Showcase")
    
    # Display the top 10 rows safely (in case there are fewer than 10)
    top_10_df = df.head(10)[["rank", "candidate_id", "score"]]
    st.table(top_10_df)
    
    st.markdown("---")

    # --- SECTION 7: Download ---
    st.header("📥 Export")
    st.markdown("Download the official submission CSV for the Redrob Hackathon validator.")
    
    try:
        with open(CSV_PATH, "rb") as file:
            st.download_button(
                label="⬇️ Download final_submission.csv",
                data=file,
                file_name="final_submission.csv",
                mime="text/csv",
                use_container_width=True
            )
    except Exception as e:
        st.error(f"Download unavailable: {e}")

if __name__ == "__main__":
    main()
