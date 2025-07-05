from fastapi import FastAPI

from booking_system.routes import (availabilities, bookings, businesses,
                                   services)

app = FastAPI()

# Register routers
app.include_router(businesses.router)
app.include_router(services.router)
app.include_router(availabilities.router)
app.include_router(bookings.router)
