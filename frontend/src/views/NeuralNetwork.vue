<template>
  <div class="neural-network-page">
    <div class="page-header">
      <h1>Neural Networks</h1>
      <button @click="showCreateModal = true" class="btn-primary" style="margin-left: 15px;" :disabled="isLoading">
        Create New Network
      </button>
    </div>

    <div>
      <NeuralNetworkGraph />
    </div>
    <div>
      <NeuralNetworkResultsGraph :data="predictionResults" />
    </div>

    <!-- Loading State -->
    <div v-if="isLoading && networks.length === 0" class="loading">
      Loading neural networks...
    </div>

    <!-- Error State -->
    <div v-if="error" class="error-message">
      {{ error }}
    </div>

    <!-- Neural Networks Grid -->
    <div v-if="!isLoading || networks.length > 0" class="networks-grid">
      <div v-for="network in networks" :key="network.id" class="network-card"
        :class="{ 'training': network.status === 'training' }">
        <div class="network-header">
          <h3>{{ network.name }}</h3>
          <span class="status" :class="network.status">{{ network.status }}</span>
        </div>

        <p class="description">{{ network.description || 'No description provided' }}</p>

        <div class="network-info">
          <div class="info-item">
            <span class="label">Architecture:</span>
            <span class="value">{{ network.architecture.toUpperCase() }}</span>
          </div>
          <div class="info-item">
            <span class="label">Layers:</span>
            <span class="value">{{ network.layers_config.length }}</span>
          </div>
          <div class="info-item">
            <span class="label">Progress:</span>
            <span class="value">{{ network.epochs_completed }}/{{ network.total_epochs }} epochs</span>
          </div>
        </div>

        <!-- Training Progress Bar -->
        <div v-if="network.status === 'training' || network.epochs_completed > 0" class="progress-section">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: `${getTrainingProgress(network)}%` }"></div>
          </div>
          <span class="progress-text">{{ getTrainingProgress(network).toFixed(1) }}%</span>
        </div>

        <!-- Metrics -->
        <div v-if="network.training_accuracy || network.validation_accuracy" class="metrics">
          <div v-if="network.training_accuracy" class="metric">
            <span class="metric-label">Training Accuracy:</span>
            <span class="metric-value">{{ (network.training_accuracy * 100).toFixed(2) }}%</span>
          </div>
          <div v-if="network.validation_accuracy" class="metric">
            <span class="metric-label">Validation Accuracy:</span>
            <span class="metric-value">{{ (network.validation_accuracy * 100).toFixed(2) }}%</span>
          </div>
        </div>

        <!-- Actions -->
        <div class="network-actions">
          <button v-if="network.status === 'draft' || network.status === 'completed'" @click="startTraining(network.id)"
            class="btn-success" :disabled="isLoading">
            {{ network.status === 'completed' ? 'Retrain' : 'Start Training' }}
          </button>

          <button v-if="network.status === 'training'" @click="stopTraining(network.id)" class="btn-warning"
            :disabled="isLoading">
            Stop Training
          </button>

          <button v-if="network.status === 'completed'" @click="validateNetwork(network.id)" class="btn-info"
            :disabled="isLoading">
            Validate
          </button>

          <button @click="editNetwork(network)" class="btn-secondary"
            :disabled="isLoading || network.status === 'training'">
            Edit
          </button>

          <button @click="deleteNetwork(network.id)" class="btn-danger"
            :disabled="isLoading || network.status === 'training'">
            Delete
          </button>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="!isLoading && networks.length === 0 && !error" class="empty-state">
      <h3>No Neural Networks Found</h3>
      <p>Create your first neural network to get started with training and validation.</p>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showCreateModal || editingNetwork" class="modal-overlay" @click="closeModal">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h2>{{ editingNetwork ? 'Edit Neural Network' : 'Create Neural Network' }}</h2>
          <button @click="closeModal" class="close-btn">&times;</button>
        </div>

        <form @submit.prevent="saveNetwork" class="modal-body">
          <div class="form-group">
            <label for="name">Name</label>
            <input id="name" v-model="form.name" type="text" required class="form-control"
              placeholder="Enter network name" />
          </div>

          <div class="form-group">
            <label for="description">Description</label>
            <textarea id="description" v-model="form.description" class="form-control" rows="3"
              placeholder="Enter network description (optional)"></textarea>
          </div>

          <div class="form-group">
            <label for="architecture">Architecture</label>
            <select id="architecture" v-model="form.architecture" required class="form-control">
              <option value="">Select Architecture</option>
              <option v-for="arch in availableArchitectures" :key="arch.value" :value="arch.value">
                {{ arch.label }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label for="epochs">Total Epochs</label>
            <input id="epochs" v-model.number="form.total_epochs" type="number" min="1" max="10000" required
              class="form-control" />
          </div>

          <!-- Layers Configuration -->
          <div class="form-group">
            <label>Network Layers</label>
            <div class="layers-config">
              <div v-for="(layer, index) in form.layers_config" :key="index" class="layer-item">
                <div class="layer-header">
                  <span>Layer {{ index + 1 }}</span>
                  <button type="button" @click="removeLayer(index)" class="btn-danger btn-small"
                    :disabled="form.layers_config.length <= 1">
                    Remove
                  </button>
                </div>

                <div class="layer-config-grid">
                  <div class="config-item">
                    <label>Type</label>
                    <select v-model="layer.layer_type" class="form-control">
                      <option v-for="type in availableLayerTypes" :key="type.value" :value="type.value">
                        {{ type.label }}
                      </option>
                    </select>
                  </div>

                  <div v-if="layer.layer_type === 'dense'" class="config-item">
                    <label>Units</label>
                    <input v-model.number="layer.units" type="number" min="1" class="form-control" />
                  </div>

                  <div v-if="layer.layer_type === 'conv2d'" class="config-item">
                    <label>Filters</label>
                    <input v-model.number="layer.filters" type="number" min="1" class="form-control" />
                  </div>

                  <div class="config-item">
                    <label>Activation</label>
                    <select v-model="layer.activation" class="form-control">
                      <option value="">None</option>
                      <option v-for="activation in availableActivations" :key="activation.value"
                        :value="activation.value">
                        {{ activation.label }}
                      </option>
                    </select>
                  </div>

                  <div class="config-item">
                    <label>Dropout Rate</label>
                    <input v-model.number="layer.dropout_rate" type="number" min="0" max="1" step="0.1"
                      class="form-control" placeholder="0.0 - 1.0" />
                  </div>
                </div>
              </div>

              <button type="button" @click="addLayer" class="btn-secondary">
                Add Layer
              </button>
            </div>
          </div>

          <!-- Hyperparameters -->
          <div class="form-group">
            <label>Hyperparameters</label>
            <div class="hyperparameters-grid">
              <div class="config-item">
                <label>Learning Rate</label>
                <input v-model.number="form.hyperparameters.learning_rate" type="number" min="0.0001" max="1"
                  step="0.0001" class="form-control" />
              </div>

              <div class="config-item">
                <label>Batch Size</label>
                <input v-model.number="form.hyperparameters.batch_size" type="number" min="1" max="1024"
                  class="form-control" />
              </div>

              <div class="config-item">
                <label>Optimizer</label>
                <select v-model="form.hyperparameters.optimizer" class="form-control">
                  <option value="adam">Adam</option>
                  <option value="sgd">SGD</option>
                  <option value="rmsprop">RMSprop</option>
                  <option value="adagrad">Adagrad</option>
                </select>
              </div>

              <div class="config-item">
                <label>Loss Function</label>
                <select v-model="form.hyperparameters.loss_function" class="form-control">
                  <option value="categorical_crossentropy">Categorical Crossentropy</option>
                  <option value="binary_crossentropy">Binary Crossentropy</option>
                  <option value="mse">Mean Squared Error</option>
                  <option value="mae">Mean Absolute Error</option>
                </select>
              </div>
            </div>
          </div>

          <div class="modal-actions">
            <button type="button" @click="closeModal" class="btn-secondary">
              Cancel
            </button>
            <button type="submit" class="btn-primary" :disabled="isLoading">
              {{ editingNetwork ? 'Update' : 'Create' }} Network
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue';
import neuralNetworkService from '../stores/neural-network';
import NeuralNetworkGraph from '../components/NeuralNetworkGraph.vue';
import NeuralNetworkResultsGraph from '@/components/NeuralNetworkResultsGraph.vue';
import { connectWebsocket, getWebocketUrl } from '../utils/websockets';
import type {
  NeuralNetwork,
  NeuralNetworkInput,
  LayerConfig,
  HyperparametersConfig,
  NeuralNetworkTrainResponse
} from '../types/api';

// Reactive state
const networks = ref<NeuralNetwork[]>([]);
const isLoading = ref(false);
const error = ref<string | null>(null);
const showCreateModal = ref(false);
const editingNetwork = ref<NeuralNetwork | null>(null);


const predictionResults = ref<NeuralNetworkTrainResponse>({
  originalData: [],
  trainPredictions: [],
  testPredictions: [],
  testActual: [],
  trainActual: [],
  trainLosses: [],
  trainMse: 0,
  testMse: 0
});
// Form data
const defaultHyperparameters: HyperparametersConfig = {
  learning_rate: 0.001,
  batch_size: 32,
  optimizer: 'adam',
  loss_function: 'categorical_crossentropy',
  metrics: ['accuracy']
};

const defaultLayer: LayerConfig = {
  layer_type: 'dense',
  units: 64,
  activation: 'relu',
  dropout_rate: null,
  filters: null,
  kernel_size: null
};

const form = reactive<NeuralNetworkInput>({
  name: '',
  description: '',
  architecture: 'feedforward',
  layers_config: [{ ...defaultLayer }],
  hyperparameters: { ...defaultHyperparameters },
  total_epochs: 100
});

// Computed properties
const availableArchitectures = computed(() => neuralNetworkService.getAvailableArchitectures());
const availableLayerTypes = computed(() => neuralNetworkService.getAvailableLayerTypes());
const availableActivations = computed(() => neuralNetworkService.getAvailableActivations());

// Methods
const fetchNetworks = async (): Promise<void> => {
  try {
    isLoading.value = true;
    error.value = null;
    networks.value = await neuralNetworkService.getAllNetworks();
  } catch (err) {
    error.value = 'Failed to load neural networks. Please try again.';
    console.error('Error fetching networks:', err);
  } finally {
    isLoading.value = false;
  }
};

const getTrainingProgress = (network: NeuralNetwork): number => {
  if (network.total_epochs === 0) return 0;
  return (network.epochs_completed / network.total_epochs) * 100;
};

function setPredictionResults(res: NeuralNetworkTrainResponse) {
  predictionResults.value = {
    originalData: res.originalData,
    trainPredictions: res.trainPredictions,
    testPredictions: res.testPredictions,
    testActual: res.testActual,
    trainActual: res.trainActual,
    trainLosses: res.trainLosses,
    trainMse: res.trainMse,
    testMse: res.testMse
  };
}

function connectToWebSocket() {
  try {
    let ws = connectWebsocket(getWebocketUrl())
    ws.onmessage = function (e: any) {
      const data = JSON.parse(e.data);
      console.log("Websocket message received: ", data)
      let foundNetwork = networks.value.find((n) => n.id === data.network_id)
      if (data.type == "nn_training") {
        if (foundNetwork) {
          foundNetwork.epochs_completed = data.progress;
        }
      } else if (data.type == "nn_results") {
        if (foundNetwork) {
          foundNetwork.epochs_completed = 100;
          foundNetwork.status = data.network_status
          setPredictionResults(data);
        }
      }
    };
    return ws
  } catch (error) {
    console.error("Connection to websocket failed: " + error)
  }
}

const startTraining = async (networkId: number): Promise<void> => {
  try {
    isLoading.value = true;
    // TODO clear predictionResults
    await neuralNetworkService.startTraining(networkId) as unknown as NeuralNetworkTrainResponse;
    await fetchNetworks(); // Refresh the list
  } catch (err) {
    error.value = 'Failed to start training. Please try again.';
    console.error('Error starting training:', err);
  } finally {
    isLoading.value = false;
  }
};

const stopTraining = async (networkId: number): Promise<void> => {
  try {
    isLoading.value = true;
    await neuralNetworkService.stopTraining(networkId);
    await fetchNetworks(); // Refresh the list
  } catch (err) {
    error.value = 'Failed to stop training. Please try again.';
    console.error('Error stopping training:', err);
  } finally {
    isLoading.value = false;
  }
};

const validateNetwork = async (networkId: number): Promise<void> => {
  try {
    isLoading.value = true;
    await neuralNetworkService.validateNetwork(networkId);
    // You might want to show a success message here
  } catch (err) {
    error.value = 'Failed to validate network. Please try again.';
    console.error('Error validating network:', err);
  } finally {
    isLoading.value = false;
  }
};

const editNetwork = (network: NeuralNetwork): void => {
  editingNetwork.value = network;

  // Populate form with network data
  form.name = network.name;
  form.description = network.description || '';
  form.architecture = network.architecture;
  form.layers_config = [...network.layers_config];
  form.hyperparameters = { ...network.hyperparameters };
  form.total_epochs = network.total_epochs;
};

const deleteNetwork = async (networkId: number): Promise<void> => {
  if (!confirm('Are you sure you want to delete this neural network? This action cannot be undone.')) {
    return;
  }

  try {
    isLoading.value = true;
    await neuralNetworkService.deleteNetwork(networkId);
    await fetchNetworks(); // Refresh the list
  } catch (err) {
    error.value = 'Failed to delete network. Please try again.';
    console.error('Error deleting network:', err);
  } finally {
    isLoading.value = false;
  }
};

const addLayer = (): void => {
  form.layers_config.push({ ...defaultLayer });
};

const removeLayer = (index: number): void => {
  if (form.layers_config.length > 1) {
    form.layers_config.splice(index, 1);
  }
};

const resetForm = (): void => {
  form.name = '';
  form.description = '';
  form.architecture = 'feedforward';
  form.layers_config = [{ ...defaultLayer }];
  form.hyperparameters = { ...defaultHyperparameters };
  form.total_epochs = 100;
};

const closeModal = (): void => {
  showCreateModal.value = false;
  editingNetwork.value = null;
  resetForm();
};

const saveNetwork = async (): Promise<void> => {
  try {
    isLoading.value = true;

    if (editingNetwork.value) {
      // Update existing network
      await neuralNetworkService.updateNetwork(editingNetwork.value.id, {
        name: form.name,
        description: form.description,
        layers_config: form.layers_config,
        hyperparameters: form.hyperparameters,
        total_epochs: form.total_epochs
      });
    } else {
      // Create new network
      await neuralNetworkService.createNetwork(form);
    }

    await fetchNetworks(); // Refresh the list
    closeModal();
  } catch (err) {
    error.value = editingNetwork.value
      ? 'Failed to update network. Please try again.'
      : 'Failed to create network. Please try again.';
    console.error('Error saving network:', err);
  } finally {
    isLoading.value = false;
  }
};

// Lifecycle
onMounted(() => {
  fetchNetworks();
  connectToWebSocket()
});
</script>

<style scoped>
/* Base styles */
.neural-network-page {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e5e7eb;
}

.page-header h1 {
  margin: 0;
  color: #1f2937;
  font-size: 2rem;
  font-weight: 600;
}

/* Buttons */
.btn-primary,
.btn-secondary,
.btn-success,
.btn-warning,
.btn-info,
.btn-danger {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 0.375rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  text-decoration: none;
  display: inline-block;
}

.btn-small {
  padding: 0.25rem 0.5rem;
  font-size: 0.75rem;
}

.btn-primary {
  background-color: #3b82f6;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #2563eb;
}

.btn-secondary {
  background-color: #6b7280;
  color: white;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #4b5563;
}

.btn-success {
  background-color: #10b981;
  color: white;
}

.btn-success:hover:not(:disabled) {
  background-color: #059669;
}

.btn-warning {
  background-color: #f59e0b;
  color: white;
}

.btn-warning:hover:not(:disabled) {
  background-color: #d97706;
}

.btn-info {
  background-color: #06b6d4;
  color: white;
}

.btn-info:hover:not(:disabled) {
  background-color: #0891b2;
}

.btn-danger {
  background-color: #ef4444;
  color: white;
}

.btn-danger:hover:not(:disabled) {
  background-color: #dc2626;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Loading and error states */
.loading {
  text-align: center;
  padding: 3rem;
  color: #6b7280;
  font-size: 1.1rem;
}

.error-message {
  background-color: #fee2e2;
  border: 1px solid #fecaca;
  color: #dc2626;
  padding: 1rem;
  border-radius: 0.375rem;
  margin-bottom: 1rem;
}

.empty-state {
  text-align: center;
  padding: 4rem;
  color: #6b7280;
}

.empty-state h3 {
  margin-bottom: 0.5rem;
  color: #374151;
}

/* Networks grid */
.networks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 1.5rem;
}

.network-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  padding: 1.5rem;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
  transition: all 0.2s;
}

.network-card:hover {
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  transform: translateY(-1px);
}

.network-card.training {
  border-color: #f59e0b;
  background-color: #fefbf3;
}

.network-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.network-header h3 {
  margin: 0;
  color: #1f2937;
  font-size: 1.25rem;
  font-weight: 600;
}

.status {
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.status.draft {
  background-color: #e5e7eb;
  color: #374151;
}

.status.training {
  background-color: #fef3c7;
  color: #d97706;
}

.status.completed {
  background-color: #d1fae5;
  color: #065f46;
}

.status.failed {
  background-color: #fee2e2;
  color: #dc2626;
}

.description {
  color: #6b7280;
  margin-bottom: 1rem;
  line-height: 1.5;
}

.network-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 0.5rem;
  margin-bottom: 1rem;
  padding: 1rem;
  background-color: #f9fafb;
  border-radius: 0.375rem;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item .label {
  font-size: 0.75rem;
  color: #6b7280;
  font-weight: 500;
  text-transform: uppercase;
}

.info-item .value {
  font-weight: 600;
  color: #1f2937;
}

/* Progress bar */
.progress-section {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.progress-bar {
  flex: 1;
  height: 0.5rem;
  background-color: #e5e7eb;
  border-radius: 9999px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background-color: #3b82f6;
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 0.75rem;
  font-weight: 600;
  color: #374151;
  min-width: 3rem;
  text-align: right;
}

/* Metrics */
.metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.5rem;
  margin-bottom: 1rem;
  padding: 0.75rem;
  background-color: #f0f9ff;
  border-radius: 0.375rem;
}

.metric {
  display: flex;
  flex-direction: column;
}

.metric-label {
  font-size: 0.75rem;
  color: #0369a1;
  font-weight: 500;
}

.metric-value {
  font-weight: 600;
  color: #1e40af;
  font-size: 0.875rem;
}

/* Network actions */
.network-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.network-actions button {
  flex: 1;
  min-width: 80px;
}

/* Modal styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal {
  background: white;
  border-radius: 0.5rem;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 800px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h2 {
  margin: 0;
  color: #1f2937;
  font-size: 1.5rem;
  font-weight: 600;
}

.close-btn {
  background: none;
  border: none;
  font-size: 2rem;
  color: #6b7280;
  cursor: pointer;
  padding: 0;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn:hover {
  color: #374151;
}

.modal-body {
  padding: 1.5rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid #e5e7eb;
}

/* Form styles */
.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #374151;
  font-weight: 500;
}

.form-control {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #d1d5db;
  border-radius: 0.375rem;
  font-size: 1rem;
}

.form-control:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

/* Layers configuration */
.layers-config {
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  padding: 1rem;
  background-color: #f9fafb;
}

.layer-item {
  background: white;
  border: 1px solid #d1d5db;
  border-radius: 0.375rem;
  padding: 1rem;
  margin-bottom: 1rem;
}

.layer-item:last-child {
  margin-bottom: 1rem;
}

.layer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #e5e7eb;
}

.layer-header span {
  font-weight: 600;
  color: #374151;
}

.layer-config-grid,
.hyperparameters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.config-item {
  display: flex;
  flex-direction: column;
}

.config-item label {
  margin-bottom: 0.25rem;
  font-size: 0.875rem;
  font-weight: 500;
  color: #4b5563;
}

.config-item .form-control {
  padding: 0.5rem;
  font-size: 0.875rem;
}

/* Responsive design */
@media (max-width: 768px) {
  .neural-network-page {
    padding: 1rem;
  }

  .page-header {
    flex-direction: column;
    align-items: stretch;
    gap: 1rem;
  }

  .networks-grid {
    grid-template-columns: 1fr;
  }

  .network-actions {
    flex-direction: column;
  }

  .network-actions button {
    flex: none;
  }

  .modal {
    margin: 0.5rem;
    max-width: none;
  }

  .modal-actions {
    flex-direction: column;
  }

  .layer-config-grid,
  .hyperparameters-grid {
    grid-template-columns: 1fr;
  }
}
</style>