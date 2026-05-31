Page({
  data: {
    addressList: [],
    showModal: false,
    isEdit: false,
    editId: null,
    formData: {
      name: '',
      phone: '',
      province: '',
      city: '',
      district: '',
      detail: '',
      isDefault: false
    }
  },

  onShow() {
    this.loadAddressList()
  },

  loadAddressList() {
    const addresses = wx.getStorageSync('addresses') || []
    this.setData({ addressList: addresses })
  },

  addAddress() {
    this.setData({
      showModal: true,
      isEdit: false,
      editId: null,
      formData: {
        name: '',
        phone: '',
        province: '',
        city: '',
        district: '',
        detail: '',
        isDefault: false
      }
    })
  },

  editAddress(e) {
    const id = e.currentTarget.dataset.id
    const address = this.data.addressList.find(a => a.id === id)
    if (address) {
      this.setData({
        showModal: true,
        isEdit: true,
        editId: id,
        formData: { ...address }
      })
    }
  },

  deleteAddress(e) {
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '提示',
      content: '确定删除这个地址吗？',
      success: (res) => {
        if (res.confirm) {
          const addresses = this.data.addressList.filter(a => a.id !== id)
          wx.setStorageSync('addresses', addresses)
          this.setData({ addressList: addresses })
          wx.showToast({ title: '删除成功', icon: 'success' })
        }
      }
    })
  },

  selectAddress(e) {
    const address = e.currentTarget.dataset.address
    wx.setStorageSync('selectedAddress', address)
    wx.navigateBack()
  },

  saveAddress() {
    const { name, phone, province, detail, isDefault } = this.data.formData
    
    if (!name) {
      wx.showToast({ title: '请输入姓名', icon: 'none' })
      return
    }
    if (!phone || !/^1[3-9]\d{9}$/.test(phone)) {
      wx.showToast({ title: '请输入正确手机号', icon: 'none' })
      return
    }
    if (!province) {
      wx.showToast({ title: '请选择地区', icon: 'none' })
      return
    }
    if (!detail) {
      wx.showToast({ title: '请输入详细地址', icon: 'none' })
      return
    }

    let addresses = this.data.addressList
    
    if (isDefault) {
      addresses = addresses.map(a => ({ ...a, isDefault: false }))
    }

    if (this.data.isEdit) {
      addresses = addresses.map(a => 
        a.id === this.data.editId ? { ...this.data.formData, id: a.id } : a
      )
    } else {
      const newAddress = {
        ...this.data.formData,
        id: Date.now()
      }
      addresses.push(newAddress)
    }

    wx.setStorageSync('addresses', addresses)
    this.setData({ addressList: addresses, showModal: false })
    wx.showToast({ title: '保存成功', icon: 'success' })
  },

  onNameInput(e) {
    this.setData({ 'formData.name': e.detail.value })
  },

  onPhoneInput(e) {
    this.setData({ 'formData.phone': e.detail.value })
  },

  onRegionChange(e) {
    const [province, city, district] = e.detail.value
    this.setData({
      'formData.province': province,
      'formData.city': city,
      'formData.district': district
    })
  },

  onDetailInput(e) {
    this.setData({ 'formData.detail': e.detail.value })
  },

  onDefaultChange(e) {
    this.setData({ 'formData.isDefault': e.detail.value })
  },

  hideModal() {
    this.setData({ showModal: false })
  },

  stopPropagation() {}
})