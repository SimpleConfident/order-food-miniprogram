Page({
  data: {
    isLogin: false
  },

  onLoad() {
    this.checkLoginStatus()
  },

  onShow() {
    this.checkLoginStatus()
  },

  checkLoginStatus() {
    const userInfo = wx.getStorageSync('userInfo')
    this.setData({ isLogin: !!userInfo })
  },

  clearCache() {
    wx.showModal({
      title: '提示',
      content: '确定要清空所有缓存数据吗？',
      confirmColor: '#ff6b6b',
      success: (res) => {
        if (res.confirm) {
          const userInfo = wx.getStorageSync('userInfo')
          wx.clearStorageSync()
          if (userInfo) {
            wx.setStorageSync('userInfo', userInfo)
          }
          wx.showToast({ title: '清空成功', icon: 'success' })
        }
      }
    })
  },

  goToAddress() {
    wx.navigateTo({ url: '/pages/address/address' })
  },

  aboutUs() {
    wx.showModal({
      title: '关于我们',
      content: '🍽️ 点单系统\n\n版本：v1.0.0\n\n一款便捷的在线点餐小程序',
      showCancel: false,
      confirmText: '知道了',
      confirmColor: '#ff6b6b'
    })
  },

  logout() {
    wx.showModal({
      title: '提示',
      content: '确定要退出登录吗？',
      confirmColor: '#ff6b6b',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('userInfo')
          this.setData({ isLogin: false })
          wx.showToast({ title: '已退出登录', icon: 'success' })
          setTimeout(() => {
            wx.switchTab({ url: '/pages/mine/mine' })
          }, 1500)
        }
      }
    })
  }
})