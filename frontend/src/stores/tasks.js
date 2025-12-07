import { defineStore } from 'pinia'
import api from './api'

export const useTaskStore = defineStore('tasks', {
  state: () => ({
    tasks: [],
    loading: false,
    error: null,
  }),

  getters: {
    completedTasks: (state) => state.tasks.filter(task => task.completed),
    incompleteTasks: (state) => state.tasks.filter(task => !task.completed),
    taskCount: (state) => state.tasks.length,
  },

  actions: {
    async fetchTasks() {
      this.loading = true
      this.error = null
      try {
        const response = await api.get('/tasks')
        this.tasks = response.data.items || response.data
        return this.tasks
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async createTask(taskData) {
      try {
        const response = await api.post('/tasks', taskData)
        this.tasks.unshift(response.data)
        return response.data
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      }
    },

    async updateTask(taskId, updates) {
      try {
        const response = await api.put(`/tasks/${taskId}`, updates)
        const index = this.tasks.findIndex(task => task.id === taskId)
        if (index !== -1) {
          this.tasks[index] = response.data
        }
        return response.data
      } catch (error) {
        this.error = error.response?.data?.message || error.message
        throw error
      }
    },

    async deleteTask(taskId) {
      try {
        await api.delete(`/tasks/${taskId}`)
        this.tasks = this.tasks.filter(task => task.id !== taskId)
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