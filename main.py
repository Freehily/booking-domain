from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from booking_system.routes import (availabilities, bookings, businesses,
                                   services)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(businesses.router)
app.include_router(services.router)
app.include_router(availabilities.router)
app.include_router(bookings.router)
