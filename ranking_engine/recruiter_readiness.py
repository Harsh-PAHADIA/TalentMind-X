from typing import Dict, Any
from datetime import datetime

class RecruiterReadiness:
    """
    Evaluates the 'redrob_signals' to determine if a candidate is actually
    hirable, catching the 'ghost' traps outlined in the JD.
    """
    
    def __init__(self):
        # We define strict cutoffs based on the hackathon rules
        self.MIN_RESPONSE_RATE = 0.10 # Disqualify if under 10%
        self.MAX_NOTICE_PERIOD = 60 # JD prefers sub-30, accepts up to 60. 90+ is a penalty.
        
    def calculate_readiness_score(self, signals: Dict[str, Any]) -> float:
        """Returns a score from 0.0 (Un-hirable) to 1.0 (Perfectly Ready)."""
        if not signals:
            return 0.5 # Neutral fallback if missing
            
        score = 1.0
        
        # 1. The Ghost Trap: Recruiter Response Rate
        response_rate = signals.get('recruiter_response_rate', 1.0)
        if response_rate < self.MIN_RESPONSE_RATE:
            return 0.0 # Instant fail, they never reply
        score *= (response_rate) # Scale score by response reliability
        
        # 2. The Availability Trap: Notice Period
        notice_days = signals.get('notice_period_days', 30)
        if notice_days > self.MAX_NOTICE_PERIOD:
            score *= 0.5 # Heavy penalty for 90-day notice periods
            
        # 3. The Active Seeker Bonus: Open to Work & Interview Completion
        if signals.get('open_to_work_flag') is True:
            score = min(1.0, score + 0.1)
            
        interview_rate = signals.get('interview_completion_rate', 0.8)
        if interview_rate < 0.5:
            score *= 0.7 # Penalty for flaking on interviews
            
        return round(score, 3)

    def is_viable(self, signals: Dict[str, Any]) -> bool:
        """A hard boolean filter to drop candidates immediately."""
        return self.calculate_readiness_score(signals) >= 0.3

# --- Quick Test Block ---
if __name__ == "__main__":
    readiness_engine = RecruiterReadiness()
    
    # Simulating the Trap Candidate mentioned in the JD
    ghost_signals = {
        "recruiter_response_rate": 0.05, # The trap!
        "notice_period_days": 30,
        "open_to_work_flag": True
    }
    
    # Simulating a highly viable candidate
    active_signals = {
        "recruiter_response_rate": 0.95,
        "notice_period_days": 15,
        "open_to_work_flag": True,
        "interview_completion_rate": 1.0
    }
    
    print(f"Ghost Candidate Score: {readiness_engine.calculate_readiness_score(ghost_signals)} (Viable: {readiness_engine.is_viable(ghost_signals)})")
    print(f"Active Candidate Score: {readiness_engine.calculate_readiness_score(active_signals)} (Viable: {readiness_engine.is_viable(active_signals)})")