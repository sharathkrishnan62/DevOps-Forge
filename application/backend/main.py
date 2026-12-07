import json

import redis
from database import Base, SessionLocal, engine
from fastapi import FastAPI, HTTPException
from models import Appointment
from pydantic import BaseModel
from redis_client import redis_client
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

# Initialize FastAPI
app = FastAPI(
    title="DevOpsForge",
    description="Cloud-Native Appointment Management System",
    version="1.0.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)


# Appointment request schema
class AppointmentCreate(BaseModel):
    name: str
    token: str


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to DevOpsForge",
        "status": "Running"
    }


# Application health check
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "DevOpsForge"
    }


# Create appointment
@app.post("/appointments")
def create_appointment(appointment: AppointmentCreate):

    db = SessionLocal()

    try:
        new_appointment = Appointment(
            name=appointment.name,
            token=appointment.token
        )

        db.add(new_appointment)
        db.commit()
        db.refresh(new_appointment)

        # Invalidate Redis cache
        redis_client.delete("appointments")

        return {
            "message": "Appointment created successfully",
            "appointment": {
                "id": new_appointment.id,
                "name": new_appointment.name,
                "token": new_appointment.token
            }
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Appointment token already exists"
        )

    finally:
        db.close()


# Get all appointments from PostgreSQL
@app.get("/appointments")
def get_appointments():

    db = SessionLocal()

    try:
        records = db.query(Appointment).all()

        return {
            "appointments": [
                {
                    "id": item.id,
                    "name": item.name,
                    "token": item.token
                }
                for item in records
            ]
        }

    finally:
        db.close()


# Get appointments using Redis caching
@app.get("/appointments/cache")
def cached_appointments():

    cached_data = redis_client.get("appointments")

    if cached_data:
        return {
            "source": "Redis Cache",
            "appointments": json.loads(cached_data)
        }

    db = SessionLocal()

    try:
        records = db.query(Appointment).all()

        appointments = [
            {
                "id": item.id,
                "name": item.name,
                "token": item.token
            }
            for item in records
        ]

        redis_client.setex(
            "appointments",
            60,
            json.dumps(appointments)
        )

        return {
            "source": "PostgreSQL",
            "appointments": appointments
        }

    finally:
        db.close()


# Redis health check
@app.get("/redis-health")
def redis_health():

    try:
        redis_client.ping()
        return {"redis": "connected"}

    except redis.exceptions.RedisError as e:
        return {
            "redis": "disconnected",
            "error": str(e)
        }


# PostgreSQL health check
@app.get("/db-health")
def database_health():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"database": "connected"}

    except SQLAlchemyError as e:
        return {
            "database": "disconnected",
            "error": str(e)
        }
