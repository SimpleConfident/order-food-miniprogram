// pages/review/create/create.js
Page({
  data: {
    orderId: null,
    foodId: null,
    foodInfo: {},
    rating: 5,
    content: ''
  },

  onLoad(options) {
    console.log('评价页面参数:', options)
    this.setData({
      orderId: options.orderId,
      foodId: options.foodId,
      foodInfo: JSON.parse(options.foodInfo || '{}')
    })
  },

  setRating(e) {
    const rating = e.currentTarget.dataset.rating
    this.setData({ rating })
  },

  onContentInput(e) {
    this.setData({ content: e.detail.value })
  },

  submitReview() {
    const { rating, content, orderId, foodId } = this.data
    
    if (rating === 0) {
      wx.showToast({ title: '请选择评分', icon: 'none' })
      return
    }
    if (!content.trim()) {
      wx.showToast({ title: '请填写评价内容', icon: 'none' })
      return
    }

    wx.showLoading({ title: '提交中...', mask: true })
    
    wx.request({
      url: 'http://127.0.0.1:5000/api/review/create',
      method: 'POST',
      data: {
        order_id: orderId,
        food_id: parseInt(foodId),
        user_id: 1,
        rating: rating,
        content: content
      },
      header: {
        'content-type': 'application/json'
      },
      success: (res) => {
        wx.hideLoading()
        console.log('提交结果:', res.data)
        
        if (res.data.code === 0) {
          wx.showToast({ title: '评价成功', icon: 'success' })
          setTimeout(() => {
            wx.navigateBack()
          }, 1500)
        } else {
          wx.showToast({ title: res.data.msg || '评价失败', icon: 'none' })
        }
      },
      fail: (err) => {
        wx.hideLoading()
        console.error('提交失败:', err)
        wx.showToast({ title: '网络错误，请重试', icon: 'none' })
      }
    })
  }
})