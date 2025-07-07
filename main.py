from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from booking_system.routes import (availabilities, bookings, businesses,
                                   service_discovery)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
# app.include_router(businesses.router)
app.include_router(service_discovery.router)
# app.include_router(availabilities.router)
# app.include_router(bookings.router)
