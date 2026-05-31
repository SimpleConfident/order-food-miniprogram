const { get } = require('../../utils/request')

Page({
  data: {
    userInfo: {},
    isLogin: false,
    orderCounts: {
      waitPay: 0,
      waitReceive: 0,
      completed: 0
    }
  },

  onLoad() {
    this.checkLogin()
  },

  onShow() {
    if (this.data.isLogin) {
      this.loadOrderCounts()
    }
    this.loadUserInfo()
  },

  checkLogin() {
    const userInfo = wx.getStorageSync('userInfo')
    if (userInfo) {
      this.setData({ userInfo, isLogin: true })
    }
  },

  loadUserInfo() {
    const userInfo = wx.getStorageSync('userInfo')
    if (userInfo) {
      this.setData({ userInfo })
    }
  },

  async loadOrderCounts() {
    try {
      const orders = await get('/order/list', { user_id: 1 })
      const counts = {
        waitPay: orders.filter(o => o.status === 0).length,
        waitReceive: orders.filter(o => o.status === 2).length,
        completed: orders.filter(o => o.status === 3).length
      }
      this.setData({ orderCounts: counts })
    } catch (error) {
      console.error('加载订单统计失败:', error)
    }
  },

  handleLogin() {
    wx.getUserProfile({
      desc: '用于完善用户资料',
      success: (res) => {
        const userInfo = res.userInfo
        wx.setStorageSync('userInfo', userInfo)
        this.setData({ userInfo, isLogin: true })
        wx.showToast({ title: '登录成功', icon: 'success' })
      },
      fail: () => {
        wx.showToast({ title: '登录失败', icon: 'none' })
      }
    })
  },

  goToOrders() {
    wx.switchTab({ url: '/pages/order/order' })
  },

  goToAddress() {
    wx.navigateTo({ url: '/pages/address/address' })
  },

  goToSetting() {
    wx.navigateTo({ url: '/pages/setting/setting' })
  },

  logout() {
    wx.showModal({
      title: '提示',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          wx.clearStorageSync()
          this.setData({ isLogin: false, userInfo: {} })
          wx.showToast({ title: '已退出', icon: 'success' })
        }
      }
    })
  }
})