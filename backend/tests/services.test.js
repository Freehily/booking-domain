const request = require('supertest');
const express = require('express');
const servicesRoutes = require('../routes/services');

const app = express();
app.use(express.json());
app.use('/services', servicesRoutes);

describe('GET /services', () => {
  test('returns services for a valid business_id', async () => {
    const res = await request(app).get('/services?business_id=1');
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
    if (res.body.length > 0) {
      expect(res.body[0]).toHaveProperty('name');
      expect(res.body[0]).toHaveProperty('price');
    }
  });

  test('returns 400 for missing business_id', async () => {
    const res = await request(app).get('/services');
    expect(res.statusCode).toBe(400);
    expect(res.body).toHaveProperty('error');
  });
});
