import { defineStore } from 'pinia'
import api from './api'

export const useCategoryStore = defineStore('categories', {
  state: () => ({
    categories: [],
    loading: false,
    error: null,
  }),

  getters: {
    categoryCount: (state) => state.categories.length,
  },

  actions: {
    async fetchCategories() {
      this.loading = true
      this.error = null
      try {
        const response = await api.get('/categories')
        this.categories = response.data
        return this.categories
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async createCategory(categoryData) {
      try {
        const response = await api.post('/categories', categoryData)
        this.categories.unshift(response.data)
        return response.data
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      }
    },

    async updateCategory(categoryId, updates) {
      try {
        const response = await api.put(`/categories/${categoryId}`, updates)
        const index = this.categories.findIndex(category => category.id === categoryId)
        if (index !== -1) {
          this.categories[index] = response.data
        }
        return response.data
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      }
    },

    async deleteCategory(categoryId) {
      try {
        await api.delete(`/categories/${categoryId}`)
        this.categories = this.categories.filter(category => category.id !== categoryId)
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      }
    },

    clearError() {
      this.error = null
    }
  }
})