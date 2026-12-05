
from fastapi import FastAPI

app = FastAPI(
    title="DevOpsForge",
    description="Cloud-Native Appointment Management System",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to DevOpsForge",
        "status": "Running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "DevOpsForge"
    }

@app.get("/appointments")
def appointments():
    return {
        "appointments": [
            {"id": 1, "name": "John", "token": "A001"},
            {"id": 2, "name": "David", "token": "A002"}
        ]
    }
