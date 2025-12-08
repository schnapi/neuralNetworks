// frontend/src/stores/categories.ts
import { defineStore } from 'pinia';
import api from './api';
import type { Category, CategoryInput, CategoryUpdate, PaginatedResponse } from '../types/api';

interface CategoryState {
  categories: Category[];
  loading: boolean;
  error: string | null;
}

/**
 * Pinia store for managing category state and API operations
 */
export const useCategoryStore = defineStore('categories', {
  state: (): CategoryState => ({
    categories: [],
    loading: false,
    error: null,
  }),

  getters: {
    categoryCount: (state): number => state.categories.length,
  },

  actions: {
    /**
     * Fetch all categories from the API
     */
    async fetchCategories(): Promise<Category[]> {
      this.loading = true;
      this.error = null;
      try {
        const response = await api.get<PaginatedResponse<Category> | Category[]>('/categories');
        // Handle both paginated and direct array responses
        this.categories = Array.isArray(response.data) 
          ? response.data 
          : response.data.items || [];
        return this.categories;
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
     * Create a new category
     */
    async createCategory(categoryData: CategoryInput): Promise<Category> {
      try {
        const response = await api.post<Category>('/categories', categoryData);
        this.categories.unshift(response.data);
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
     * Update an existing category
     */
    async updateCategory(categoryId: number, updates: CategoryUpdate): Promise<Category> {
      try {
        const response = await api.put<Category>(`/categories/${categoryId}`, updates);
        const index = this.categories.findIndex(category => category.id === categoryId);
        if (index !== -1) {
          this.categories[index] = response.data;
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
     * Delete a category
     */
    async deleteCategory(categoryId: number): Promise<void> {
      try {
        await api.delete(`/categories/${categoryId}`);
        this.categories = this.categories.filter(category => category.id !== categoryId);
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