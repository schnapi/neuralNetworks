// frontend/src/stores/index.ts
import { defineStore } from 'pinia';
import api from './api';
import type { MessageResponse } from '../types/api';

interface ApiState {
  isConnected: boolean;
}

/**
 * General API store for health checks and connection status
 */
export const useApiStore = defineStore('api', {
  state: (): ApiState => ({
    isConnected: false,
  }),

  actions: {
    /**
     * Check API health status
     */
    async checkHealth(): Promise<MessageResponse> {
      try {
        const response = await api.get<MessageResponse>('/health');
        this.isConnected = true;
        return response.data;
      } catch (error) {
        this.isConnected = false;
        throw error;
      }
    }
  }
});