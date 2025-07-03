const request = require('supertest');
const express = require('express');
const businessesRoutes = require('../routes/businesses');

const app = express();
app.use(express.json());
app.use('/businesses', businessesRoutes);

describe('GET /businesses', () => {
  test('responds with JSON array of businesses', async () => {
    const res = await request(app).get('/businesses');
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
    expect(res.body.length).toBeGreaterThan(0);
    expect(res.body[0]).toHaveProperty('name'); // basic shape check
  });
});