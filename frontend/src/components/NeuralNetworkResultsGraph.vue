<template>
  <div class="neural-network-results">
    <div class="results-header">
      <h3>Neural Network Results</h3>
      <div class="metrics-summary" v-if="metrics">
        <div class="metric-item">
          <span class="metric-label">MSE:</span>
          <span class="metric-value">{{ metrics.mse.toFixed(2) }}</span>
        </div>
        <div class="metric-item">
          <span class="metric-label">MAE:</span>
          <span class="metric-value">{{ metrics.mae.toFixed(2) }}</span>
        </div>
        <div class="metric-item">
          <span class="metric-label">RMSE:</span>
          <span class="metric-value">{{ metrics.rmse.toFixed(2) }}</span>
        </div>
      </div>
    </div>

    <div v-if="isLoading" class="loading">
      Loading results...
    </div>

    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <div v-else-if="!hasData" class="empty-state">
      <p>No prediction results available. Train a neural network to see results here.</p>
    </div>

    <div v-else class="charts-grid">
      <!-- Chart 1: Overall Predictions vs Actual Data -->
      <div class="chart-container">
        <h4>{{ modelName }} Predictions vs Actual Data</h4>
        <Line 
          :data="overallChartData" 
          :options="overallChartOptions" 
          :height="300"
        />
      </div>

      <!-- Chart 2: Test Set Detailed View -->
      <div class="chart-container">
        <h4>Test Set: Predictions vs Actual</h4>
        <Line 
          :data="testChartData" 
          :options="testChartOptions" 
          :height="300"
        />
      </div>

      <!-- Chart 3: Residuals Plot -->
      <div class="chart-container">
        <h4>Test Prediction Residuals</h4>
        <Line 
          :data="residualsChartData" 
          :options="residualsChartOptions" 
          :height="300"
        />
      </div>

      <!-- Chart 4: Scatter Plot - Predicted vs Actual -->
      <div class="chart-container">
        <h4>Predicted vs Actual (Test Set)</h4>
        <Scatter 
          :data="scatterChartData" 
          :options="scatterChartOptions" 
          :height="300"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  TimeScale
} from 'chart.js';
import { Line, Scatter } from 'vue-chartjs';
import annotationPlugin from 'chartjs-plugin-annotation';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  TimeScale,
  annotationPlugin
);

// Types
interface PredictionData {
  originalData: number[];
  trainPredictions: number[];
  testPredictions: number[];
  testActual: number[];
  trainSize?: number;
  sequenceLength?: number;
  modelName?: string;
}

interface Metrics {
  mse: number;
  mae: number;
  rmse: number;
}

// Props
interface Props {
  data?: PredictionData;
  height?: number;
}

const props = withDefaults(defineProps<Props>(), {
  height: 300
});

// Reactive state
const isLoading = ref(false);
const error = ref<string | null>(null);
const metrics = ref<Metrics | null>(null);

// Computed properties
const modelName = computed(() => props.data?.modelName || 'Neural Network');

const hasData = computed(() => {
  return !!(props.data && 
         props.data.originalData && 
         props.data.originalData.length > 0 &&
         props.data.testPredictions &&
         props.data.testPredictions.length > 0 &&
         props.data.testActual &&
         props.data.testActual.length > 0);
});

// Calculate metrics
const calculateMetrics = (actual: number[], predicted: number[]): Metrics => {
  const n = Math.min(actual.length, predicted.length);
  let mse = 0;
  let mae = 0;

  for (let i = 0; i < n; i++) {
    const error = actual[i] - predicted[i];
    mse += error * error;
    mae += Math.abs(error);
  }

  mse /= n;
  mae /= n;
  const rmse = Math.sqrt(mse);

  return { mse, mae, rmse };
};

// Chart 1: Overall view with train/test split
const overallChartData = computed(() => {
  if (!hasData.value) return { datasets: [] };

  const data = props.data!;
  const { originalData, trainPredictions, testPredictions } = data;
  
  // Use defaults if not provided
  const actualTrainSize = data.trainSize || Math.floor(originalData.length * 0.7);
  const actualSeqLength = data.sequenceLength || 1;
  
  return {
    datasets: [
      {
        label: 'Original Data',
        data: originalData.map((y, i) => ({ x: i, y })),
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        borderWidth: 2,
        pointRadius: 1,
        fill: false,
        tension: 0.2
      },
      {
        label: 'Training Predictions',
        data: trainPredictions.map((y, i) => ({ x: i + actualSeqLength, y })),
        borderColor: '#ef4444',
        backgroundColor: 'rgba(239, 68, 68, 0.1)',
        borderWidth: 2,
        pointRadius: 2,
        fill: false,
        tension: 0.2
      },
      {
        label: 'Test Predictions',
        data: testPredictions.map((y, i) => ({ x: i + actualTrainSize + actualSeqLength, y })),
        borderColor: '#10b981',
        backgroundColor: 'rgba(16, 185, 129, 0.1)',
        borderWidth: 2,
        pointRadius: 3,
        fill: false,
        tension: 0.2
      }
    ]
  };
});

const overallChartOptions = computed(() => {
  if (!hasData.value) return {};
  
  const data = props.data!;
  const actualTrainSize = data.trainSize || Math.floor(data.originalData.length * 0.7);
  const actualSeqLength = data.sequenceLength || 1;

  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      intersect: false,
      mode: 'index' as const
    },
    plugins: {
      title: {
        display: false
      },
      legend: {
        display: true,
        position: 'top' as const
      },
      annotation: {
        annotations: {
          splitLine: {
            type: 'line' as const,
            xMin: actualTrainSize + actualSeqLength,
            xMax: actualTrainSize + actualSeqLength,
            borderColor: '#000000',
            borderWidth: 2,
            borderDash: [5, 5],
            label: {
              display: true,
              content: 'Train/Test Split',
              position: 'start' as const,
              backgroundColor: 'rgba(0, 0, 0, 0.8)',
              color: '#ffffff'
            }
          }
        }
      }
    },
    scales: {
      x: {
        type: 'linear' as const,
        title: {
          display: true,
          text: 'Time Steps'
        },
        grid: {
          display: true,
          color: 'rgba(0, 0, 0, 0.1)'
        }
      },
      y: {
        title: {
          display: true,
          text: 'Sales'
        },
        grid: {
          display: true,
          color: 'rgba(0, 0, 0, 0.1)'
        }
      }
    }
  };
});

// Chart 2: Test set detailed view
const testChartData = computed(() => {
  if (!hasData.value) return { datasets: [] };

  const { testPredictions, testActual } = props.data!;

  return {
    datasets: [
      {
        label: 'Actual Test Data',
        data: testActual.map((y, i) => ({ x: i, y })),
        borderColor: '#3b82f6',
        backgroundColor: '#3b82f6',
        borderWidth: 2,
        pointRadius: 4,
        pointStyle: 'circle' as const,
        fill: false,
        showLine: true
      },
      {
        label: `${modelName.value} Test Predictions`,
        data: testPredictions.map((y, i) => ({ x: i, y })),
        borderColor: '#ef4444',
        backgroundColor: '#ef4444',
        borderWidth: 2,
        pointRadius: 4,
        pointStyle: 'rect' as const,
        fill: false,
        showLine: true
      }
    ]
  };
});

const testChartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    intersect: false,
    mode: 'index' as const
  },
  plugins: {
    title: {
      display: false
    },
    legend: {
      display: true,
      position: 'top' as const
    }
  },
  scales: {
    x: {
      type: 'linear' as const,
      title: {
        display: true,
        text: 'Test Sample'
      },
      grid: {
        display: true,
        color: 'rgba(0, 0, 0, 0.1)'
      }
    },
    y: {
      title: {
        display: true,
        text: 'Sales'
      },
      grid: {
        display: true,
        color: 'rgba(0, 0, 0, 0.1)'
      }
    }
  }
}));

// Chart 3: Residuals
const residualsChartData = computed(() => {
  if (!hasData.value) return { datasets: [] };

  const { testPredictions, testActual } = props.data!;
  const residuals = testActual.map((actual, i) => actual - testPredictions[i]);

  return {
    datasets: [
      {
        label: 'Residuals',
        data: residuals.map((y, i) => ({ x: i, y })),
        borderColor: '#ef4444',
        backgroundColor: '#ef4444',
        borderWidth: 2,
        pointRadius: 4,
        fill: false,
        showLine: true
      }
    ]
  };
});

const residualsChartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    intersect: false,
    mode: 'index' as const
  },
  plugins: {
    title: {
      display: false
    },
    legend: {
      display: true,
      position: 'top' as const
    },
    annotation: {
      annotations: {
        zeroLine: {
          type: 'line' as const,
          yMin: 0,
          yMax: 0,
          borderColor: '#000000',
          borderWidth: 2,
          borderDash: [5, 5]
        }
      }
    }
  },
  scales: {
    x: {
      type: 'linear' as const,
      title: {
        display: true,
        text: 'Test Sample'
      },
      grid: {
        display: true,
        color: 'rgba(0, 0, 0, 0.1)'
      }
    },
    y: {
      title: {
        display: true,
        text: 'Prediction Error'
      },
      grid: {
        display: true,
        color: 'rgba(0, 0, 0, 0.1)'
      }
    }
  }
}));

// Chart 4: Scatter plot
const scatterChartData = computed(() => {
  if (!hasData.value) return { datasets: [] };

  const { testPredictions, testActual } = props.data!;
  const minVal = Math.min(...testActual);
  const maxVal = Math.max(...testActual);

  return {
    datasets: [
      {
        label: 'Predictions',
        data: testActual.map((actual, i) => ({ x: actual, y: testPredictions[i] })),
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59, 130, 246, 0.6)',
        pointRadius: 5,
        showLine: false
      },
      {
        label: 'Perfect Prediction',
        data: [
          { x: minVal, y: minVal },
          { x: maxVal, y: maxVal }
        ],
        borderColor: '#ef4444',
        backgroundColor: '#ef4444',
        borderWidth: 2,
        borderDash: [5, 5],
        pointRadius: 0,
        showLine: true,
        fill: false
      }
    ]
  };
});

const scatterChartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    intersect: false,
    mode: 'point' as const
  },
  plugins: {
    title: {
      display: false
    },
    legend: {
      display: true,
      position: 'top' as const
    }
  },
  scales: {
    x: {
      type: 'linear' as const,
      title: {
        display: true,
        text: 'Actual Sales'
      },
      grid: {
        display: true,
        color: 'rgba(0, 0, 0, 0.1)'
      }
    },
    y: {
      type: 'linear' as const,
      title: {
        display: true,
        text: 'Predicted Sales'
      },
      grid: {
        display: true,
        color: 'rgba(0, 0, 0, 0.1)'
      }
    }
  }
}));

// Watch for data changes and calculate metrics
watch(
  () => props.data,
  (newData) => {
    if (newData?.testPredictions && newData?.testActual) {
      metrics.value = calculateMetrics(newData.testActual, newData.testPredictions);
    } else {
      metrics.value = null;
    }
  },
  { immediate: true, deep: true }
);

// Expose methods for parent components
defineExpose({
  metrics
});
</script>

<style scoped>
.neural-network-results {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.results-header h3 {
  margin: 0;
  color: #1f2937;
  font-size: 1.25rem;
  font-weight: 600;
}

.metrics-summary {
  display: flex;
  gap: 1.5rem;
  background-color: #f9fafb;
  padding: 1rem;
  border-radius: 0.375rem;
  border: 1px solid #e5e7eb;
}

.metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
}

.metric-label {
  font-size: 0.75rem;
  color: #6b7280;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.metric-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #1f2937;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 400px;
  color: #6b7280;
  font-size: 1.1rem;
}

.error-message {
  background-color: #fee2e2;
  border: 1px solid #fecaca;
  color: #dc2626;
  padding: 1rem;
  border-radius: 0.375rem;
  text-align: center;
  margin-bottom: 1rem;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 1.5rem;
}

.chart-container {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  padding: 1rem;
  position: relative;
  height: 350px;
}

.chart-container h4 {
  margin: 0 0 1rem 0;
  color: #1f2937;
  font-size: 1rem;
  font-weight: 600;
  text-align: center;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #e5e7eb;
}

/* Responsive design */
@media (max-width: 1200px) {
  .charts-grid {
    grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  }
}

@media (max-width: 768px) {
  .neural-network-results {
    padding: 1rem;
  }

  .results-header {
    flex-direction: column;
    align-items: stretch;
  }

  .metrics-summary {
    justify-content: space-around;
    flex-wrap: wrap;
  }

  .charts-grid {
    grid-template-columns: 1fr;
  }

  .chart-container {
    min-height: 300px;
  }
}

@media (max-width: 480px) {
  .metrics-summary {
    gap: 1rem;
  }

  .metric-item {
    flex: 1;
  }

  .chart-container {
    height: 280px;
  }
}
</style>