"""The two tools of the Campus Assistant track."""
import datetime as dt
from typing import List, Optional

# EDIT to match the grading scale in your university's academic policy PDF.
GRADE_POINTS = {"A+": 4.0, "A": 4.0, "A-": 3.67, "B+": 3.33, "B": 3.0, "B-": 2.67,
                "C+": 2.33, "C": 2.0, "C-": 1.67, "D+": 1.33, "D": 1.0, "F": 0.0}


def gpa_calculator(courses: List[dict], prev_cgpa: Optional[float] = None,
                   prev_credits: Optional[float] = None) -> dict:
    """courses: [{'grade': 'A-', 'credits': 3}, ...] -> semester GPA (+ new CGPA if previous CGPA & credits given)."""
    pts = cr = 0.0
    for c in courses:
        g = str(c["grade"]).strip().upper()
        if g in GRADE_POINTS:
            gp = GRADE_POINTS[g]
        else:
            try:
                gp = float(g)           # allow grade points given directly (e.g. "3.5")
            except ValueError:
                raise ValueError(f"Unknown grade '{g}'")
        pts += gp * float(c["credits"])
        cr += float(c["credits"])
    if cr == 0:
        raise ValueError("No credit hours given")
    res = {"semester_gpa": round(pts / cr, 2), "semester_credits": cr}
    if prev_cgpa is not None and prev_credits:
        res["new_cgpa"] = round((prev_cgpa * prev_credits + pts) / (prev_credits + cr), 2)
        res["total_credits"] = prev_credits + cr
    return res


def date_calculator(operation: str, date1: str, date2: Optional[str] = None,
                    date3: Optional[str] = None, days: Optional[int] = None) -> dict:
    """Dates are ISO strings (YYYY-MM-DD). Operations:
      days_between(date1, date2)        -> days from date1 to date2
      add_days(date1, days)             -> date1 + days
      is_on_or_before(date1, date2)     -> is date1 on/before the deadline date2?
      is_between(date1, date2, date3)   -> is date1 inside the window [date2, date3]?
      weekday(date1)
    """
    d1 = dt.date.fromisoformat(date1)
    if operation == "days_between":
        return {"days": (dt.date.fromisoformat(date2) - d1).days}
    if operation == "add_days":
        r = d1 + dt.timedelta(days=int(days))
        return {"result": r.isoformat(), "weekday": r.strftime("%A")}
    if operation == "is_on_or_before":
        d2 = dt.date.fromisoformat(date2)
        return {"within_deadline": d1 <= d2, "days_difference": (d2 - d1).days}
    if operation == "is_between":
        a, b = dt.date.fromisoformat(date2), dt.date.fromisoformat(date3)
        return {"within_window": a <= d1 <= b}
    if operation == "weekday":
        return {"weekday": d1.strftime("%A")}
    raise ValueError(f"Unknown operation '{operation}'")
