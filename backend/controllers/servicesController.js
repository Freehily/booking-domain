const db = require('../db');

const getServices = async (req, res) => {
  const { business_id } = req.query;

  if (!business_id) {
    return res.status(400).json({ error: 'business_id is required' });
  }

  try {
    const result = await db.query(
      'SELECT * FROM services WHERE business_id = $1',
      [business_id]
    );
    res.json(result.rows);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to fetch services' });
  }
};

module.exports = { getServices };
