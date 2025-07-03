-- USERS
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT CHECK (role IN ('consumer', 'business_owner', 'admin')) DEFAULT 'consumer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- BUSINESSES
CREATE TABLE businesses (
    business_id SERIAL PRIMARY KEY,
    owner_user_id INTEGER REFERENCES users(user_id),
    name TEXT NOT NULL,
    description TEXT,
    location TEXT,
    contact_email TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SERVICES
CREATE TABLE services (
    service_id SERIAL PRIMARY KEY,
    business_id INTEGER REFERENCES businesses(business_id),
    name TEXT NOT NULL,
    description TEXT,
    duration_minutes INTEGER,
    price NUMERIC(10, 2)
);

-- AVAILABILITY
CREATE TABLE availability (
    slot_id SERIAL PRIMARY KEY,
    business_id INTEGER REFERENCES businesses(business_id),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    is_booked BOOLEAN DEFAULT FALSE
);

-- BOOKINGS
CREATE TABLE bookings (
    booking_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(user_id),
    service_id INTEGER REFERENCES services(service_id),
    slot_id INTEGER REFERENCES availability(slot_id),
    status TEXT CHECK (status IN ('pending', 'confirmed', 'cancelled')) DEFAULT 'pending',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
