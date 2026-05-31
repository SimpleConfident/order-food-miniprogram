const { get, post } = require('../../utils/request')

Page({
  data: {
    cartList: [],
    totalPrice: 0
  },

  onShow() {
    this.loadCartList()
  },

  async loadCartList() {
    try {
      const cartList = await get('/cart/list', { user_id: 1 })
      let totalPrice = 0
      cartList.forEach(item => {
        totalPrice += item.price * item.quantity
      })
      this.setData({ 
        cartList, 
        totalPrice: totalPrice.toFixed(2)
      })
    } catch (error) {
      console.error('加载购物车失败:', error)
    }
  },

  async increaseQuantity(e) {
    const { id } = e.currentTarget.dataset
    try {
      await post('/cart/update', { cart_id: id, delta: 1 })
      this.loadCartList()
    } catch (error) {
      console.error('更新失败:', error)
      wx.showToast({ title: '操作失败', icon: 'none' })
    }
  },

  async decreaseQuantity(e) {
    const { id, quantity } = e.currentTarget.dataset
    if (quantity <= 1) {
      wx.showModal({
        title: '提示',
        content: '确定要删除这个商品吗？',
        success: async (res) => {
          if (res.confirm) {
            try {
              await post('/cart/remove', { cart_id: id })
              this.loadCartList()
            } catch (error) {
              console.error('删除失败:', error)
            }
          }
        }
      })
    } else {
      try {
        await post('/cart/update', { cart_id: id, delta: -1 })
        this.loadCartList()
      } catch (error) {
        console.error('更新失败:', error)
      }
    }
  },

  async submitOrder() {
    if (this.data.cartList.length === 0) {
      wx.showToast({ title: '购物车为空', icon: 'none' })
      return
    }

    wx.showLoading({ title: '下单中...', mask: true })
    
    try {
      const cartIds = this.data.cartList.map(item => item.id)
      
      console.log('提交订单，cartIds:', cartIds)
      
      const result = await post('/order/create', { 
        user_id: 1,
        cart_ids: cartIds
      })
      
      wx.hideLoading()
      console.log('下单结果:', result)
      
      if (result && result.code !== 1) {
        wx.showToast({ title: '下单成功！', icon: 'success' })
        this.setData({ cartList: [], totalPrice: 0 })
        setTimeout(() => {
          wx.switchTab({ url: '/pages/order/order' })
        }, 1500)
      } else {
        wx.showToast({ title: result?.msg || '下单失败', icon: 'error' })
      }
    } catch (error) {
      wx.hideLoading()
      console.error('下单失败:', error)
      wx.showToast({ title: '下单失败，请重试', icon: 'none' })
    }
  },

  goToIndex() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})