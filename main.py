from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional
import pytz

app = FastAPI(title='ShrimpCalc')

# --- DATA ---

SHRIMP_TYPES = {
    "default": {"name": "Standard Shrimp", "generation_days": 547.5}, # 1.5 years
    "cherry": {"name": "Cherry Shrimp", "generation_days": 90.0},     # ~3 months
    "tiger": {"name": "Tiger Prawn", "generation_days": 365.0},       # ~1 year
    "brine": {"name": "Sea Monkey (Brine)", "generation_days": 25.0}, # Fast life
    "mantis": {"name": "Mantis Shrimp", "generation_days": 1095.0},   # ~3 years (complex life cycle)
}

# --- MODELS ---

class CalcRequest(BaseModel):
    start_date: date
    shrimp_type: Optional[str] = "default"
    timezone: Optional[str] = "UTC"  # Defaults to UTC if not provided

class CalcResponse(BaseModel):
    shrimp_generations: float
    days_passed: float
    shrimp_type_used: str
    generation_length_days: float
    calculation_date: date

# --- ENDPOINTS ---
#

@app.get("/")
def home():
    return {"message": "ShrimpCalc API is ready. POST to /calc"}


@app.get("/shrimptypes")
def get_shrimp_types():
    """Returns available shrimp types and their generation length in days."""
    return SHRIMP_TYPES

@app.post("/calc", response_model=CalcResponse)
def calculate_generations(request: CalcRequest):
    """Calculates time passed in Shrimp Generations relative to a specific timezone."""

    # 1. Validate Shrimp Type
    shrimp_key = request.shrimp_type.lower() if request.shrimp_type else "default"
    if shrimp_key not in SHRIMP_TYPES:
        shrimp_key = "default"

    shrimp_data = SHRIMP_TYPES[shrimp_key]
    gen_days = shrimp_data["generation_days"]

    # 2. Determine "Today" based on Timezone
    try:
        # Use provided TZ or default to UTC
        tz_name = request.timezone if request.timezone else "UTC"
        target_tz = pytz.timezone(tz_name)

        # Get current time in that timezone, then extract the date
        now_in_tz = datetime.now(target_tz)
        today_in_tz = now_in_tz.date()

    except pytz.UnknownTimeZoneError:
        raise HTTPException(status_code=400, detail=f"Unknown timezone: {request.timezone}")

    # 3. Date Calculation
    delta = today_in_tz - request.start_date
    days_passed = delta.days

    # 4. Generation Math
    if gen_days <= 0:
        raise HTTPException(status_code=500, detail="Invalid shrimp generation constant.")

    generations = days_passed / gen_days

    return {
        "shrimp_generations": round(generations, 4),
        "days_passed": days_passed,
        "shrimp_type_used": shrimp_data["name"],
        "generation_length_days": gen_days,
        "calculation_date": today_in_tz
    }
