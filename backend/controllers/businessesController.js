const db = require('../db');

const getAllBusinesses = async (req, res) => {
  try {
    const result = await db.query('SELECT * FROM businesses');
    res.json(result.rows);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to fetch businesses' });
  }
};

module.exports = { getAllBusinesses };
