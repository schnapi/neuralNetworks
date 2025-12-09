// frontend/src/stores/neural-network.ts
import api from './api';
import type {
  NeuralNetwork,
  NeuralNetworkInput,
  NeuralNetworkUpdate,
  TrainingSession,
  TrainingStartRequest,
  TrainingStopRequest,
  MessageResponse
} from '../types/api';

/**
 * Neural Network Service for API communication
 * Handles all neural network related operations including CRUD operations,
 * training management, and validation
 */
class NeuralNetworkService {
  private readonly basePath = '/neural-networks';

  /**
   * Get all neural networks with optional pagination
   */
  async getAllNetworks(): Promise<NeuralNetwork[]> {
    try {
      const response = await api.get<NeuralNetwork[]>(this.basePath);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch neural networks:', error);
      throw error;
    }
  }

  /**
   * Get a specific neural network by ID
   */
  async getNetworkById(id: number): Promise<NeuralNetwork> {
    try {
      const response = await api.get<NeuralNetwork>(`${this.basePath}/${id}`);
      return response.data;
    } catch (error) {
      console.error(`Failed to fetch neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Create a new neural network
   */
  async createNetwork(networkData: NeuralNetworkInput): Promise<NeuralNetwork> {
    try {
      const response = await api.post<NeuralNetwork>(this.basePath, networkData);
      return response.data;
    } catch (error) {
      console.error('Failed to create neural network:', error);
      throw error;
    }
  }

  /**
   * Update an existing neural network
   */
  async updateNetwork(id: number, updateData: NeuralNetworkUpdate): Promise<NeuralNetwork> {
    try {
      const response = await api.put<NeuralNetwork>(`${this.basePath}/${id}`, updateData);
      return response.data;
    } catch (error) {
      console.error(`Failed to update neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Delete a neural network
   */
  async deleteNetwork(id: number): Promise<MessageResponse> {
    try {
      const response = await api.delete<MessageResponse>(`${this.basePath}/${id}`);
      return response.data;
    } catch (error) {
      console.error(`Failed to delete neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Start training a neural network
   */
  async startTraining(id: number, trainingConfig?: TrainingStartRequest): Promise<MessageResponse> {
    try {
      const config = trainingConfig || {
        validation_split: 0.2,
        save_checkpoints: true
      };
      const response = await api.post<MessageResponse>(`${this.basePath}/${id}/train`, config);
      return response.data;
    } catch (error) {
      console.error(`Failed to start training for neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Stop training a neural network
   */
  async stopTraining(id: number, stopConfig?: TrainingStopRequest): Promise<MessageResponse> {
    try {
      const config = stopConfig || { save_current_state: true };
      const response = await api.post<MessageResponse>(`${this.basePath}/${id}/stop`, config);
      return response.data;
    } catch (error) {
      console.error(`Failed to stop training for neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Get training sessions for a neural network
   */
  async getTrainingSessions(id: number): Promise<TrainingSession[]> {
    try {
      const response = await api.get<TrainingSession[]>(`${this.basePath}/${id}/training-sessions`);
      return response.data;
    } catch (error) {
      console.error(`Failed to fetch training sessions for neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Validate a trained neural network
   */
  async validateNetwork(id: number): Promise<MessageResponse> {
    try {
      const response = await api.post<MessageResponse>(`${this.basePath}/${id}/validate`);
      return response.data;
    } catch (error) {
      console.error(`Failed to validate neural network ${id}:`, error);
      throw error;
    }
  }

  /**
   * Get network architectures available for selection
   */
  getAvailableArchitectures(): Array<{ value: string; label: string }> {
    return [
      { value: 'feedforward', label: 'Feedforward Neural Network' },
      { value: 'cnn', label: 'Convolutional Neural Network (CNN)' },
      { value: 'rnn', label: 'Recurrent Neural Network (RNN)' },
      { value: 'lstm', label: 'Long Short-Term Memory (LSTM)' }
    ];
  }

  /**
   * Get common layer types for network configuration
   */
  getAvailableLayerTypes(): Array<{ value: string; label: string }> {
    return [
      { value: 'dense', label: 'Dense (Fully Connected)' },
      { value: 'conv2d', label: 'Convolutional 2D' },
      { value: 'maxpooling2d', label: 'Max Pooling 2D' },
      { value: 'lstm', label: 'LSTM Layer' },
      { value: 'gru', label: 'GRU Layer' },
      { value: 'dropout', label: 'Dropout Layer' },
      { value: 'flatten', label: 'Flatten Layer' }
    ];
  }

  /**
   * Get common activation functions
   */
  getAvailableActivations(): Array<{ value: string; label: string }> {
    return [
      { value: 'relu', label: 'ReLU' },
      { value: 'sigmoid', label: 'Sigmoid' },
      { value: 'tanh', label: 'Tanh' },
      { value: 'softmax', label: 'Softmax' },
      { value: 'linear', label: 'Linear' },
      { value: 'leaky_relu', label: 'Leaky ReLU' }
    ];
  }
}

// Export singleton instance
export const neuralNetworkService = new NeuralNetworkService();
export default neuralNetworkService;