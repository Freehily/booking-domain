const express = require('express');
const router = express.Router();
const { getAllBusinesses } = require('../controllers/businessesController');

router.get('/', getAllBusinesses);

module.exports = router;
