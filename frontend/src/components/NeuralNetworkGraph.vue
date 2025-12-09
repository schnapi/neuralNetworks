<template>
  <div class="homes-sales-chart">
    <div class="chart-header">
      <h3>Sales Data</h3>
      <div class="chart-controls">
        <div class="percentage-control">
          <label for="splitPercentage">Split at:</label>
          <input 
            id="splitPercentage"
            v-model.number="splitPercentage" 
            @input="updateVerticalLine"
            type="range"
            min="0"
            max="100"
            step="1"
            class="range-control"
          />
          <span class="percentage-display">{{ splitPercentage }}%</span>
        </div>
        <button 
          @click="toggleVerticalLine" 
          class="btn-secondary"
        >
          {{ showVerticalLine ? 'Hide Line' : 'Show Line' }}
        </button>
      </div>
    </div>

    <div class="chart-container">
      <div v-if="isLoading" class="loading">Loading chart data...</div>
      <div v-else-if="error" class="error-message">{{ error }}</div>
      <Line v-else :data="chartData" :options="chartOptions" :height="400" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, watch } from 'vue';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  TimeScale,
  Filler
} from 'chart.js';
import { Line } from 'vue-chartjs';
import 'chartjs-adapter-date-fns';
// Import the annotation plugin
import annotationPlugin from 'chartjs-plugin-annotation';
import homesSalesService from '../services/homesSalesService.ts';
import type { HomeSalesData, HomeSalesResponse } from '@/types/api.ts';

// Register Chart.js components including the annotation plugin
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  TimeScale,
  Filler,
  annotationPlugin
);

// Props
interface Props {
  height?: number;
  showControls?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  height: 400,
  showControls: true
});

// Reactive state
const salesData = ref<HomeSalesData[]>([]);
const isLoading = ref(false);
const error = ref<string | null>(null);
const showVerticalLine = ref(true);
const splitPercentage = ref<number>(70);

// Computed properties for percentage-based positioning
const calculatedVerticalLineDate = computed(() => {
  if (salesData.value.length === 0) return null;
  
  // Sort data by date to ensure proper ordering
  const sortedData = [...salesData.value].sort((a, b) => 
    new Date(a.x).getTime() - new Date(b.x).getTime()
  );
  
  // Calculate the index based on percentage
  const totalPoints = sortedData.length;
  const targetIndex = Math.floor((splitPercentage.value / 100) * (totalPoints - 1));
  
  // Return the date at the calculated index
  return sortedData[targetIndex]?.x || null;
});

const splitInfo = computed(() => {
  if (salesData.value.length === 0) return { trainCount: 0, testCount: 0 };
  
  const totalPoints = salesData.value.length;
  const trainCount = Math.floor((splitPercentage.value / 100) * totalPoints);
  const testCount = totalPoints - trainCount;
  
  return { trainCount, testCount, totalPoints };
});

// Computed chart data
const chartData = computed(() => {
  return {
    datasets: [
      {
        label: 'Product Sold',
        data: salesData.value,
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        borderWidth: 2,
        pointBackgroundColor: '#3b82f6',
        pointBorderColor: '#ffffff',
        pointBorderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6,
        tension: 0.4,
        fill: true
      }
    ]
  };
});

// Chart options with annotation
const chartOptions = computed(() => {
  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      intersect: false,
      mode: 'index' as const,
    },
    plugins: {
      title: {
        display: true,
        text: `Sales Over Time - Train/Test Split at ${splitPercentage.value}%`,
        font: {
          size: 16,
          weight: 'bold' as const
        }
      },
      legend: {
        display: true,
        position: 'top' as const,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        titleColor: '#ffffff',
        bodyColor: '#ffffff',
        borderColor: '#3b82f6',
        borderWidth: 1,
        callbacks: {
          title: (context: any) => {
            const date = new Date(context[0].parsed.x);
            return date.toLocaleDateString('en-US', {
              year: 'numeric',
              month: 'long',
              day: 'numeric'
            });
          },
          label: (context: any) => {
            return `Product Sold: ${context.parsed.y.toLocaleString()}`;
          }
        }
      },
      // Annotation plugin configuration
      annotation: {
        annotations: showVerticalLine.value && calculatedVerticalLineDate.value ? {
          verticalLine: {
            type: 'line',
            xMin: calculatedVerticalLineDate.value,
            xMax: calculatedVerticalLineDate.value,
            borderColor: '#dc2626',
            borderWidth: 2,
            borderDash: [5, 5], // This creates the dashed effect
            label: {
              display: true,
              content: `Train/Test Split (${splitPercentage.value}%)`,
              position: 'start',
              backgroundColor: 'rgba(220, 38, 38, 0.8)',
              color: '#ffffff',
              font: {
                size: 12,
                weight: 'bold'
              },
              padding: 4,
              borderRadius: 4
            }
          }
        } : {}
      }
    },
    scales: {
      x: {
        type: 'time' as const,
        time: {
          unit: "month",
          displayFormats: {
            day: 'MMM dd',
            week: 'MMM dd',
            month: 'MMM yyyy'
          }
        },
        title: {
          display: true,
          text: 'Date',
          font: {
            weight: 'bold' as const
          }
        },
        grid: {
          display: true,
          color: 'rgba(0, 0, 0, 0.1)'
        }
      },
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Number of Products Sold',
          font: {
            weight: 'bold' as const
          }
        },
        grid: {
          display: true,
          color: 'rgba(0, 0, 0, 0.1)'
        },
        ticks: {
          callback: function (value: any) {
            return typeof value === 'number' ? value.toLocaleString() : value;
          }
        }
      }
    },
    elements: {
      point: {
        hoverBackgroundColor: '#1e40af'
      }
    }
  };
});

// Methods for controlling the vertical line
const updateVerticalLine = (): void => {
  // Force reactivity update
  showVerticalLine.value = showVerticalLine.value;
};

const toggleVerticalLine = (): void => {
  showVerticalLine.value = !showVerticalLine.value;
};

// Fetch data function
const fetchData = async (): Promise<void> => {
  try {
    isLoading.value = true;
    error.value = null;

    // For testing, use this static data:
    // salesData.value = [ 
    //   { "x": "1949-01-01", "y": 112 }, 
    //   { "x": "1949-02-01", "y": 118 },
    //   { "x": "1949-03-01", "y": 125 },
    //   { "x": "1949-04-01", "y": 132 },
    //   { "x": "1949-05-01", "y": 140 },
    //   { "x": "1949-06-01", "y": 148 },
    //   { "x": "1949-07-01", "y": 155 },
    //   { "x": "1949-08-01", "y": 162 },
    //   { "x": "1949-09-01", "y": 170 },
    //   { "x": "1949-10-01", "y": 178 }
    // ];

    // When API is ready, use this instead:
    const response: HomeSalesResponse = await homesSalesService.getHomesSalesData();
    let data = response.data;
    salesData.value = (data.Month || []).map((monthValue: any, index: Number) => ({
      x: monthValue,
      y: data.Sales[index]
    }));
    
  } catch (err) {
    error.value = 'Failed to load data. Please try again.';
    console.error('Error fetching data:', err);
    salesData.value = [];
  } finally {
    isLoading.value = false;
  }
};

// Watch for data changes to update the line position
watch(salesData, () => {
  updateVerticalLine();
}, { deep: true });

// Lifecycle
onMounted(() => {
  fetchData();
});

// Expose methods for parent components
defineExpose({
  fetchData,
  refreshData: fetchData,
  toggleVerticalLine,
  updateVerticalLine,
  splitInfo
});
</script>

<style scoped>
.homes-sales-chart {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.chart-header h3 {
  margin: 0;
  color: #1f2937;
  font-size: 1.25rem;
  font-weight: 600;
}

.chart-controls {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  align-items: center;
}

.percentage-control {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background-color: #f9fafb;
  padding: 0.5rem 1rem;
  border: 1px solid #d1d5db;
  border-radius: 0.375rem;
}

.percentage-control label {
  font-size: 0.875rem;
  color: #374151;
  font-weight: 500;
  white-space: nowrap;
}

.range-control {
  width: 120px;
  height: 6px;
  border-radius: 3px;
  background: #d1d5db;
  outline: none;
  -webkit-appearance: none;
}

.range-control::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #3b82f6;
  cursor: pointer;
  border: 2px solid #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.range-control::-moz-range-thumb {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #3b82f6;
  cursor: pointer;
  border: 2px solid #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.percentage-display {
  font-size: 0.875rem;
  font-weight: 600;
  color: #1f2937;
  min-width: 2.5rem;
  text-align: center;
}

.btn-secondary {
  padding: 0.5rem 1rem;
  border: 1px solid #d1d5db;
  border-radius: 0.375rem;
  background-color: #f9fafb;
  color: #374151;
  cursor: pointer;
  font-size: 0.875rem;
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-secondary:hover {
  background-color: #f3f4f6;
  border-color: #9ca3af;
}

.chart-container {
  position: relative;
  height: 400px;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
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
}

@media (max-width: 768px) {
  .chart-header {
    flex-direction: column;
    align-items: stretch;
  }

  .chart-controls {
    justify-content: center;
    flex-wrap: wrap;
  }

  .percentage-control {
    flex: 1;
    justify-content: center;
  }
}
</style>