# preprocessing/parse_candidates.py
import json
import gzip
import os
from typing import Generator, Dict, Any

class CandidateStreamer:
    """Efficiently streams candidate records from compressed or raw JSONL files."""
    def __init__(self, file_path: str):
        self.file_path = file_path
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Candidate data file not found at: {file_path}")

    def stream_candidates(self) -> Generator[Dict[str, Any], None, None]:
        """Generator yielding one candidate record at a time to optimize memory."""
        is_gz = self.file_path.endswith('.gz')
        open_func = gzip.open if is_gz else open
        mode = 'rt' if is_gz else 'r'
        
        with open_func(self.file_path, mode, encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)

if __name__ == "__main__":
    # Test path targeting the root-level folder scheme shown in your workspace
    sample_path = "data/candidates.jsonl.gz"
    if not os.path.exists(sample_path):
        sample_path = "data/candidates.jsonl"
        
    try:
        streamer = CandidateStreamer(sample_path)
        print("Successfully initialized CandidateStreamer.")
        for i, candidate in enumerate(streamer.stream_candidates()):
            if i >= 1: break
            print(f"Verified Record Structure. Candidate Keys: {list(candidate.keys())}")
    except Exception as e:
        print(f"Initialization check: {e}")