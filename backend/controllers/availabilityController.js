const db = require('../db');

const getAvailability = async (req, res) => {
  const { business_id, date } = req.query;

  if (!business_id || !date) {
    return res.status(400).json({ error: 'business_id and date are required' });
  }

  try {
    const result = await db.query(
      `SELECT * FROM availability 
       WHERE business_id = $1 
       AND DATE(start_time) = $2 
       AND is_booked = FALSE
       ORDER BY start_time ASC`,
      [business_id, date]
    );

    res.json(result.rows);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to fetch availability' });
  }
};

module.exports = { getAvailability };
