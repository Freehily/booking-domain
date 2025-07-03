const request = require('supertest');
const express = require('express');
const availabilityRoutes = require('../routes/availability');

const app = express();
app.use(express.json());
app.use('/availability', availabilityRoutes);

describe('GET /availability', () => {
  test('returns slots for a valid business_id and date', async () => {
    const res = await request(app).get('/availability?business_id=1&date=2025-07-02');
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
    if (res.body.length > 0) {
      expect(res.body[0]).toHaveProperty('start_time');
      expect(res.body[0]).toHaveProperty('end_time');
    }
  });

  test('returns 400 if business_id is missing', async () => {
    const res = await request(app).get('/availability?date=2025-07-02');
    expect(res.statusCode).toBe(400);
    expect(res.body).toHaveProperty('error');
  });

  test('returns 400 if date is missing', async () => {
    const res = await request(app).get('/availability?business_id=1');
    expect(res.statusCode).toBe(400);
    expect(res.body).toHaveProperty('error');
  });
});
