const express = require('express');
const axios = require('axios');
const cors = require('cors');
const app = express();
const config = require('./config');

app.use(cors());
app.use(express.json());

// 转发到 Python 服务
app.use('/api/cart', require('./api/cart'));
app.use('/api/food', require('./api/food'));
app.use('/api/order', require('./api/order'));

app.listen(3000, () => console.log('Node BFF running on 3000'));