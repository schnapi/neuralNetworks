import { defineStore } from 'pinia'
import api from './api'

export const useApiStore = defineStore('api', {
  state: () => ({
    isConnected: false,
  }),

  actions: {
    async checkHealth() {
      try {
        const response = await api.get('/health')
        this.isConnected = true
        return response.data
      } catch (error) {
        this.isConnected = false
        throw error
      }
    }
  }
})