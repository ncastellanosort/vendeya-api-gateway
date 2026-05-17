"""
FastAPI backend para el API Gateway de Vendeya.
Cada instancia se identifica con un nombre (ej: "linux", "windows").
"""

import os
import time
import random
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Vendeya Broker Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Identidad del servidor — se pasa como variable de entorno
SERVER_ID = os.getenv("SERVER_ID", "unknown")

# Contador simple para verificar distribución de carga
request_count = {"health": 0, "process": 0}


@app.get("/health")
async def health():
    request_count["health"] += 1
    return {
        "status": "ok",
        "server": SERVER_ID,
        "health_checks": request_count["health"],
    }


@app.post("/process")
async def process(request: Request):
    request_count["process"] += 1
    body = await request.json()

    # Simula tiempo de procesamiento aleatorio
    processing_time = random.uniform(0.05, 0.3)
    time.sleep(processing_time)

    return {
        "status": "completed",
        "server": SERVER_ID,
        "processing_time_ms": round(processing_time * 1000, 2),
        "input": body,
        "request_number": request_count["process"],
    }


@app.get("/stats")
async def stats():
    """Devuelve estadísticas del servidor — útil para debugging."""
    return {
        "server": SERVER_ID,
        "uptime_seconds": time.time() - start_time,
        "requests": dict(request_count),
    }


start_time = time.time()
