// frontend/src/types/api.ts
/**
 * API response types that mirror the Django-Ninja Pydantic schemas
 */

// Neural Network Types
export interface LayerConfig {
  layer_type: string;
  units?: number | null;
  activation?: string | null;
  dropout_rate?: number | null;
  filters?: number | null;
  kernel_size?: number[] | null;
}

export interface HyperparametersConfig {
  learning_rate: number;
  batch_size: number;
  optimizer: string;
  loss_function: string;
  metrics: string[];
}

export interface NeuralNetwork {
  id: number;
  name: string;
  description: string | null;
  architecture: 'feedforward' | 'cnn' | 'rnn' | 'lstm';
  layers_config: LayerConfig[];
  hyperparameters: HyperparametersConfig;
  status: 'draft' | 'training' | 'completed' | 'failed';
  training_accuracy: number | null;
  validation_accuracy: number | null;
  training_loss: number | null;
  validation_loss: number | null;
  epochs_completed: number;
  total_epochs: number;
  training_progress?: number | null;
  created_at: string;
  updated_at: string;
  training_started_at: string | null;
  training_completed_at: string | null;
}

export interface NeuralNetworkInput {
  name: string;
  description?: string | null;
  architecture: 'feedforward' | 'cnn' | 'rnn' | 'lstm';
  layers_config: LayerConfig[];
  hyperparameters?: HyperparametersConfig;
  total_epochs?: number;
}

export interface NeuralNetworkUpdate {
  name?: string | null;
  description?: string | null;
  layers_config?: LayerConfig[] | null;
  hyperparameters?: HyperparametersConfig | null;
  total_epochs?: number | null;
}

export interface TrainingSession {
  id: number;
  epoch: number;
  training_loss: number;
  training_accuracy: number | null;
  validation_loss: number | null;
  validation_accuracy: number | null;
  learning_rate: number | null;
  timestamp: string;
}

export interface TrainingStartRequest {
  dataset_path?: string | null;
  validation_split?: number;
  save_checkpoints?: boolean;
}

export interface TrainingStopRequest {
  save_current_state?: boolean;
}

export interface NeuralNetworkTrainResponse {
  trainPredictions: number[];
  trainActual: number[];
  trainLosses: number[];
  trainMse: number;
  testMse: number;
  testPredictions: number[];
  testActual: number[];
  originalData: number[];
}

export interface MessageResponse {
  message: string;
}

export interface ApiError {
  error: string;
  details?: Record<string, unknown> | null;
}

export interface PaginatedResponse<T> {
  items: T[];
  count: number;
  page: number;
  page_size: number;
}

export interface HomeSalesData {
  Month: string;
  Sales: number;
}

export interface HomeSalesResponse {
  data: HomeSalesData[];
  total_count: number;
  date_range: {
    start_date: string;
    end_date: string;
  };
}