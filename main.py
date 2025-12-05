from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional
import pytz

app = FastAPI(title='ShrimpCalc API')

origins = [
    "https://shrimpcalc.com",  
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DATA ---
SHRIMP_TYPES = {
    "default": {"name": "Standard Shrimp", "generation_days": 547.5}, 
    "cherry": {"name": "Cherry Shrimp", "generation_days": 90.0},     
    "tiger": {"name": "Tiger Prawn", "generation_days": 365.0},       
    "brine": {"name": "Sea Monkey (Brine)", "generation_days": 25.0}, 
    "mantis": {"name": "Mantis Shrimp", "generation_days": 1095.0},   
}

# --- MODELS ---
class CalcRequest(BaseModel):
    start_date: date
    shrimp_type: Optional[str] = "default"
    timezone: Optional[str] = "UTC"

class CalcResponse(BaseModel):
    shrimp_generations: float
    days_passed: float
    shrimp_type_used: str
    generation_length_days: float
    calculation_date: date

# --- ENDPOINTS ---

@app.get("/")
def home():
    return {"status": "ok", "message": "ShrimpCalc API is running. Send POST requests to /calc"}

@app.get("/shrimptypes")
def get_shrimp_types():
    return SHRIMP_TYPES

@app.post("/calc", response_model=CalcResponse)
def calculate_generations(request: CalcRequest):
    # 1. Validate Shrimp Type
    shrimp_key = request.shrimp_type.lower() if request.shrimp_type else "default"
    if shrimp_key not in SHRIMP_TYPES:
        shrimp_key = "default"

    shrimp_data = SHRIMP_TYPES[shrimp_key]
    gen_days = shrimp_data["generation_days"]

    # 2. Determine "Today" based on Timezone
    try:
        tz_name = request.timezone if request.timezone else "UTC"
        target_tz = pytz.timezone(tz_name)
        today_in_tz = datetime.now(target_tz).date()
    except pytz.UnknownTimeZoneError:
        # Fallback to UTC if timezone is weird
        today_in_tz = datetime.now(pytz.utc).date()

    # 3. Calculate
    delta = today_in_tz - request.start_date
    days_passed = float(delta.days)

    if gen_days <= 0:
        raise HTTPException(status_code=500, detail="Invalid generation constant.")

    generations = days_passed / gen_days

    return {
        "shrimp_generations": round(generations, 4),
        "days_passed": days_passed,
        "shrimp_type_used": shrimp_data["name"],
        "generation_length_days": gen_days,
        "calculation_date": today_in_tz
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
