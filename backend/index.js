const express = require('express');
const cors = require('cors');
require('dotenv').config();

const app = express();
app.use(cors());
app.use(express.json());

const businessesRoutes = require('./routes/businesses');
const servicesRoutes = require('./routes/services');
const availabilityRoutes = require('./routes/availability');
const bookingsRoutes = require('./routes/bookings');

app.use('/businesses', businessesRoutes);
app.use('/services', servicesRoutes);
app.use('/availability', availabilityRoutes);
app.use('/bookings', bookingsRoutes);

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`🚀 Server running on http://localhost:${PORT}`);
});
