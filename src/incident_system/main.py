from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from incident_system.routers import auth, equipment, incidents, users


app = FastAPI(
    title="Система обработки инцидентов",
    version="2.0",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(equipment.router)
app.include_router(incidents.router)


@app.get("/health", tags=["Система"])
def health_check():
    return {"status": "ok"}


@app.exception_handler(ValueError)
def value_error_handler(request: Request, error: ValueError):
    return JSONResponse(
        status_code=400,
        content={"detail": str(error)},
    )


@app.exception_handler(IntegrityError)
def integrity_error_handler(request: Request, error: IntegrityError):
    return JSONResponse(
        status_code=409,
        content={"detail": "Операция нарушает ограничения базы данных"},
    )
