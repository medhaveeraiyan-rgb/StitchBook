from fastapi import FastAPI
from app.api import tailor, customer, family_member, measurement, order
from app.api import payment
from app.api import order_image
from app.api import dashboard
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.exceptions import register_exception_handlers

app = FastAPI(
    title="StitchBook API",
    version="0.1.0"
)

app.include_router(tailor.router)
app.include_router(customer.router)
app.include_router(family_member.router)
app.include_router(measurement.router)
app.include_router(order.router)
app.include_router(payment.router)
app.include_router(order_image.router)
app.include_router(dashboard.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

@app.get("/")
def read_root():
    return {"message": "StitchBook API is running"}