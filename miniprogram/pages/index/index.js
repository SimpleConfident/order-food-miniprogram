const { get, post } = require('../../utils/request')

Page({
  data: {
    foodList: [],
    categories: [],
    currentCategory: '',
    cartCount: 0
  },

  onLoad() {
    this.loadFoodList()
    this.loadCategories()
    this.loadCartCount()
  },

  onShow() {
    this.loadCartCount()
  },

  async loadFoodList(category = '') {
    try {
      const params = category ? { category } : {}
      const foods = await get('/food/list', params)
      this.setData({ foodList: foods })
    } catch (error) {
      console.error('加载菜品失败:', error)
    }
  },

  async loadCategories() {
    try {
      const categories = await get('/food/categories')
      this.setData({ categories })
    } catch (error) {
      console.error('加载分类失败:', error)
    }
  },

  async loadCartCount() {
    try {
      const cartList = await get('/cart/list', { user_id: 1 })
      const count = cartList.reduce((sum, item) => sum + item.quantity, 0)
      this.setData({ cartCount: count })
    } catch (error) {
      console.error('加载购物车失败:', error)
    }
  },

  onCategoryChange(e) {
    const category = e.currentTarget.dataset.category
    this.setData({ currentCategory: category })
    this.loadFoodList(category)
  },

  async addToCart(e) {
    const { id } = e.currentTarget.dataset
    try {
      await post('/cart/add', { food_id: id, quantity: 1, user_id: 1 })
      wx.showToast({ title: '已添加', icon: 'success' })
      this.loadCartCount()
    } catch (error) {
      console.error('添加失败:', error)
    }
  },

  onImageError(e) {
    const index = e.currentTarget.dataset.index
    const foodList = this.data.foodList
    if (foodList[index]) {
      foodList[index].image = '/images/food/default.jpg'
      this.setData({ foodList })
    }
  },

  goToCart() {
    wx.switchTab({ url: '/pages/cart/cart' })
  }
})