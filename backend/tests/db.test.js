// ensures our database is not failing at connection
const db = require('../db');

test('can connect to the database', async () => {
  const res = await db.query('SELECT 1+1 AS result');
  expect(res.rows[0].result).toBe(2);
});