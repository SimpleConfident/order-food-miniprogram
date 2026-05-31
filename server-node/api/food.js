const express = require('express');
const axios = require('axios');
const router = express.Router();
const config = require('../config');

router.get('/list', async (req, res) => {
  try {
    const response = await axios.get(`${config.pythonApi}/api/food/list`, {
      params: req.query
    });
    res.json(response.data);
  } catch (err) {
    res.status(500).json({ code: 1, msg: err.message });
  }
});

module.exports = router;