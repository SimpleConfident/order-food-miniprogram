const { get, post } = require('../../utils/request')

Page({
  data: {
    foodId: null,
    reviewList: [],
    sortType: 'latest',
    page: 1,
    hasMore: true,
    loadingMore: false,
    total: 0
  },

  onLoad(options) {
    if (options.foodId) {
      this.setData({ foodId: options.foodId })
    }
    this.loadReviews()
  },

  async loadReviews(reset = true) {
    if (reset) {
      this.setData({ page: 1, reviewList: [], hasMore: true })
    }
    
    if (!this.data.hasMore) return
    
    try {
      const params = {
        sort_by: this.data.sortType,
        page: this.data.page,
        page_size: 10
      }
      
      if (this.data.foodId) {
        params.food_id = this.data.foodId
      }
      
      const result = await get('/review/list', params)
      
      const reviewList = (result.list || []).map(review => ({
        ...review,
        userLiked: false,
        userDisliked: false,
        create_time: this.formatTime(review.create_time)
      }))
      
      this.setData({
        reviewList: reset ? reviewList : [...this.data.reviewList, ...reviewList],
        hasMore: result.has_more || false,
        total: result.total || 0
      })
    } catch (error) {
      console.error('加载评价失败:', error)
      wx.showToast({ title: '加载失败', icon: 'none' })
    }
  },

  loadMore() {
    if (this.data.hasMore && !this.data.loadingMore) {
      this.setData({ loadingMore: true, page: this.data.page + 1 })
      this.loadReviews(false)
      this.setData({ loadingMore: false })
    }
  },

  switchSort(e) {
    const type = e.currentTarget.dataset.type
    if (type === this.data.sortType) return
    this.setData({ sortType: type })
    this.loadReviews(true)
  },

  async handleLike(e) {
    const reviewId = e.currentTarget.dataset.id
    try {
      const result = await post('/review/reaction', {
        review_id: reviewId,
        type: 1,
        user_id: 1
      })
      
      if (result.code !== 1) {
        this.setData({
          reviewList: this.data.reviewList.map(r => {
            if (r.id === reviewId) {
              const userLiked = result.action === 'added' || result.action === 'switched'
              return {
                ...r,
                like_count: result.like_count,
                dislike_count: result.dislike_count,
                userLiked: userLiked,
                userDisliked: false
              }
            }
            return r
          })
        })
      }
    } catch (error) {
      console.error('点赞失败:', error)
      wx.showToast({ title: '操作失败', icon: 'none' })
    }
  },

  async handleDislike(e) {
    const reviewId = e.currentTarget.dataset.id
    try {
      const result = await post('/review/reaction', {
        review_id: reviewId,
        type: 2,
        user_id: 1
      })
      
      if (result.code !== 1) {
        this.setData({
          reviewList: this.data.reviewList.map(r => {
            if (r.id === reviewId) {
              const userDisliked = result.action === 'added' || result.action === 'switched'
              return {
                ...r,
                like_count: result.like_count,
                dislike_count: result.dislike_count,
                userLiked: false,
                userDisliked: userDisliked
              }
            }
            return r
          })
        })
      }
    } catch (error) {
      console.error('踩失败:', error)
      wx.showToast({ title: '操作失败', icon: 'none' })
    }
  },

  previewImage(e) {
    const url = e.currentTarget.dataset.url
    const urls = e.currentTarget.dataset.urls
    wx.previewImage({ current: url, urls: urls })
  },

  formatTime(timeStr) {
    if (!timeStr) return ''
    const date = new Date(timeStr)
    const now = new Date()
    const diff = now - date
    
    if (diff < 3600000) {
      return `${Math.floor(diff / 60000)}分钟前`
    } else if (diff < 86400000) {
      return `${Math.floor(diff / 3600000)}小时前`
    } else {
      return `${date.getMonth() + 1}月${date.getDate()}日`
    }
  },

  onReachBottom() {
    this.loadMore()
  }
})