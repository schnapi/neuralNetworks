// frontend/src/stores/tasks.ts
import { defineStore } from 'pinia';
import api from './api';
import type { Task, TaskInput, TaskUpdate, PaginatedResponse } from '../types/api';

interface TaskState {
  tasks: Task[];
  loading: boolean;
  error: string | null;
}

/**
 * Pinia store for managing task state and API operations
 */
export const useTaskStore = defineStore('tasks', {
  state: (): TaskState => ({
    tasks: [],
    loading: false,
    error: null,
  }),

  getters: {
    completedTasks: (state): Task[] => state.tasks.filter(task => task.completed),
    incompleteTasks: (state): Task[] => state.tasks.filter(task => !task.completed),
    taskCount: (state): number => state.tasks.length,
  },

  actions: {
    /**
     * Fetch all tasks from the API
     */
    async fetchTasks(): Promise<Task[]> {
      this.loading = true;
      this.error = null;
      try {
        const response = await api.get<PaginatedResponse<Task> | Task[]>('/tasks');
        // Handle both paginated and direct array responses
        this.tasks = Array.isArray(response.data) 
          ? response.data 
          : response.data.items || [];
        return this.tasks;
      } catch (error) {
        const errorMessage = error instanceof Error 
          ? error.message 
          : 'An unknown error occurred';
        this.error = errorMessage;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    /**
     * Create a new task
     */
    async createTask(taskData: TaskInput): Promise<Task> {
      try {
        const response = await api.post<Task>('/tasks', taskData);
        this.tasks.unshift(response.data);
        return response.data;
      } catch (error) {
        const errorMessage = error instanceof Error 
          ? error.message 
          : 'An unknown error occurred';
        this.error = errorMessage;
        throw error;
      }
    },

    /**
     * Update an existing task
     */
    async updateTask(taskId: number, updates: TaskUpdate): Promise<Task> {
      try {
        const response = await api.put<Task>(`/tasks/${taskId}`, updates);
        const index = this.tasks.findIndex(task => task.id === taskId);
        if (index !== -1) {
          this.tasks[index] = response.data;
        }
        return response.data;
      } catch (error) {
        const errorMessage = error instanceof Error 
          ? error.message 
          : 'An unknown error occurred';
        this.error = errorMessage;
        throw error;
      }
    },

    /**
     * Delete a task
     */
    async deleteTask(taskId: number): Promise<void> {
      try {
        await api.delete(`/tasks/${taskId}`);
        this.tasks = this.tasks.filter(task => task.id !== taskId);
      } catch (error) {
        const errorMessage = error instanceof Error 
          ? error.message 
          : 'An unknown error occurred';
        this.error = errorMessage;
        throw error;
      }
    },

    /**
     * Clear any error state
     */
    clearError(): void {
      this.error = null;
    }
  }
});