-- USERS
INSERT INTO users (name, email, password_hash, role)
VALUES 
('Alice Smith', 'alice@demo.com', 'hash123', 'consumer'),
('Bob Barber', 'bob@barbershop.com', 'hash456', 'business_owner');

-- BUSINESS
INSERT INTO businesses (owner_user_id, name, description, location, contact_email)
VALUES 
(2, 'Bobs Barbershop', 'Classic cuts with care.', '123 Main St', 'contact@barbershop.com');

-- SERVICES
INSERT INTO services (business_id, name, description, duration_minutes, price)
VALUES 
(1, 'Haircut', 'Standard haircut', 30, 15.00),
(1, 'Beard Trim', 'Shape and trim', 15, 8.00);

-- AVAILABILITY
INSERT INTO availability (business_id, start_time, end_time)
VALUES 
(1, '2025-07-02 10:00:00', '2025-07-02 10:30:00'),
(1, '2025-07-02 11:00:00', '2025-07-02 11:30:00');

-- BOOKINGS
INSERT INTO bookings (user_id, service_id, slot_id, status, notes)
VALUES 
(1, 1, 1, 'confirmed', 'Looking sharp!');
