const db = require('../db');

const createBooking = async (req, res) => {
  const { user_id, service_id, slot_id, notes } = req.body;

  if (!user_id || !service_id || !slot_id) {
    return res.status(400).json({ error: 'Missing required fields' });
  }

  try {
    // 1. Check if slot exists and is not booked
    const slotCheck = await db.query(
      'SELECT * FROM availability WHERE slot_id = $1 AND is_booked = FALSE',
      [slot_id]
    );

    if (slotCheck.rows.length === 0) {
      return res.status(409).json({ error: 'Slot is already booked or invalid' });
    }

    // 2. Create booking
    const booking = await db.query(
      `INSERT INTO bookings (user_id, service_id, slot_id, notes, status)
       VALUES ($1, $2, $3, $4, 'confirmed')
       RETURNING *`,
      [user_id, service_id, slot_id, notes]
    );

    // 3. Mark slot as booked
    await db.query(
      'UPDATE availability SET is_booked = TRUE WHERE slot_id = $1',
      [slot_id]
    );

    res.status(201).json(booking.rows[0]);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Could not create booking' });
  }
};

module.exports = { createBooking };
