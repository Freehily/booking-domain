const request = require('supertest');
const express = require('express');
const bookingsRoutes = require('../routes/bookings');
const db = require('../db');

const app = express();
app.use(express.json());
app.use('/bookings', bookingsRoutes);

// Optional teardown: reset slot after test
const resetSlot = async (slot_id) => {
  await db.query('UPDATE availability SET is_booked = FALSE WHERE slot_id = $1', [slot_id]);
};

describe('POST /bookings', () => {
  const validPayload = {
    user_id: 1,
    service_id: 1,
    slot_id: 1,
    notes: 'Unit test booking!'
  };

  afterEach(async () => {
    await db.query('DELETE FROM bookings WHERE user_id = $1 AND slot_id = $2', [1, 1]);
    await resetSlot(1);
  });

  test('should create a booking successfully', async () => {
    const res = await request(app).post('/bookings').send(validPayload);

    expect(res.statusCode).toBe(201);
    expect(res.body).toHaveProperty('booking_id');
    expect(res.body.user_id).toBe(1);
    expect(res.body.slot_id).toBe(1);
  });

  test('should reject booking for already booked slot', async () => {
    // First booking to take the slot
    await request(app).post('/bookings').send(validPayload);

    // Second booking should fail
    const res = await request(app).post('/bookings').send(validPayload);

    expect(res.statusCode).toBe(409);
    expect(res.body).toHaveProperty('error');
  });

  test('should reject booking with missing user_id', async () => {
    const badPayload = { ...validPayload };
    delete badPayload.user_id;

    const res = await request(app).post('/bookings').send(badPayload);

    expect(res.statusCode).toBe(400);
    expect(res.body).toHaveProperty('error');
  });
});
