const { get, post } = require('../../utils/request')

Page({
  data: {
    orderList: [],
    activeTab: 0,
    tabs: ['全部', '待付款', '待收货', '已完成', '已取消'],
    statusMap: { 0: '待付款', 1: '已付款', 2: '配送中', 3: '已完成', 4: '已取消' }
  },

  onShow() {
    this.loadOrderList()
  },

  async loadOrderList() {
    wx.showLoading({ title: '加载中...' })
    try {
      const orders = await get('/order/list', { user_id: 1 })
      console.log('加载到的订单:', orders)
      
      const processedOrders = orders.map(order => ({
        ...order,
        totalItems: order.items ? order.items.length : 0
      }))

      let filteredOrders = processedOrders
      if (this.data.activeTab !== 0) {
        const statusMap = { 1: 0, 2: 2, 3: 3, 4: 4 }
        const status = statusMap[this.data.activeTab]
        filteredOrders = processedOrders.filter(o => o.status === status)
      }
      
      this.setData({ orderList: filteredOrders })
    } catch (error) {
      console.error('加载订单失败:', error)
      wx.showToast({ title: '加载失败', icon: 'none' })
    } finally {
      wx.hideLoading()
    }
  },

  onTabChange(e) {
    const tab = parseInt(e.currentTarget.dataset.tab)
    this.setData({ activeTab: tab })
    this.loadOrderList()
  },

  async handlePay(e) {
    const order = e.currentTarget.dataset.order
    
    console.log('点击支付，订单号:', order.order_no)
    
    wx.showModal({
      title: '确认支付',
      content: `订单金额：¥${order.total_price}\n\n确定要支付吗？`,
      confirmText: '确认支付',
      confirmColor: '#ff6b6b',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '支付中...', mask: true })
          
          try {
            const result = await post('/pay/mock_success', {
              order_no: order.order_no,
              user_id: 1
            })
            
            wx.hideLoading()
            console.log('支付结果:', result)
            
            if (result && result.code !== 1) {
              wx.showToast({ title: '支付成功！', icon: 'success' })
              setTimeout(() => {
                this.loadOrderList()
              }, 1500)
            } else {
              wx.showToast({ title: result?.msg || '支付失败', icon: 'error' })
            }
          } catch (error) {
            wx.hideLoading()
            console.error('支付错误:', error)
            wx.showToast({ title: '支付失败，请重试', icon: 'error' })
          }
        }
      }
    })
  },

  async cancelOrder(e) {
    const orderNo = e.currentTarget.dataset.orderNo
    
    wx.showModal({
      title: '提示',
      content: '确定取消订单吗？',
      confirmColor: '#ff6b6b',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...' })
          try {
            await post('/order/update_status', {
              order_no: orderNo,
              status: 4
            })
            wx.hideLoading()
            wx.showToast({ title: '已取消', icon: 'success' })
            this.loadOrderList()
          } catch (error) {
            wx.hideLoading()
            wx.showToast({ title: '取消失败', icon: 'none' })
          }
        }
      }
    })
  },

  async confirmReceive(e) {
    const orderNo = e.currentTarget.dataset.orderNo
    
    wx.showModal({
      title: '提示',
      content: '确认已收到商品？',
      confirmColor: '#ff6b6b',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...' })
          try {
            await post('/order/update_status', {
              order_no: orderNo,
              status: 3
            })
            wx.hideLoading()
            wx.showToast({ title: '确认成功', icon: 'success' })
            this.loadOrderList()
          } catch (error) {
            wx.hideLoading()
            wx.showToast({ title: '操作失败', icon: 'none' })
          }
        }
      }
    })
  },

  async buyAgain(e) {
    const items = e.currentTarget.dataset.items
    
    if (!items || items.length === 0) {
      wx.showToast({ title: '暂无商品可购买', icon: 'none' })
      return
    }
    
    wx.showModal({
      title: '提示',
      content: '将商品重新加入购物车？',
      confirmColor: '#ff6b6b',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '添加中...' })
          try {
            for (const item of items) {
              await post('/cart/add', {
                food_id: item.food_id,
                quantity: item.quantity,
                user_id: 1
              })
            }
            wx.hideLoading()
            wx.showToast({ title: '已添加到购物车', icon: 'success' })
            setTimeout(() => {
              wx.switchTab({ url: '/pages/cart/cart' })
            }, 1000)
          } catch (error) {
            wx.hideLoading()
            console.error('添加失败:', error)
            wx.showToast({ title: '添加失败', icon: 'none' })
          }
        }
      }
    })
  },

  goReview(e) {
    const order = e.currentTarget.dataset.order
    
    if (!order.items || order.items.length === 0) {
      wx.showToast({ title: '暂无商品可评价', icon: 'none' })
      return
    }
    
    const food = order.items[0]
    const foodInfo = {
      id: food.food_id,
      name: food.name,
      price: food.price,
      image: food.image || '/images/food/default.jpg'
    }
    
    wx.navigateTo({
      url: `/pages/review/create/create?orderId=${order.order_no}&foodId=${food.food_id}&foodInfo=${JSON.stringify(foodInfo)}`,
      fail: (err) => {
        console.error('跳转失败:', err)
        wx.showToast({ title: '页面不存在', icon: 'none' })
      }
    })
  },

  goToIndex() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})