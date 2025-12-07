<template>
  <div class="container">
    <h1>Django Ninja + Vue 3 Application</h1>
    <p>Welcome to your full-stack application!</p>
    
    <div class="features">
      <h2>Features</h2>
      <ul>
        <li>Django Ninja API backend</li>
        <li>Vue 3 + Vite frontend</li>
        <li>Pinia state management</li>
        <li>Vue Router for navigation</li>
        <li>Axios for API communication</li>
        <li>CORS configured for development</li>
      </ul>
    </div>
    <div class="api-status">
      <h2>API Status</h2>
      <button @click="checkAPI">Check API Health</button>
      <p v-if="apiStatus">{{ apiStatus }}</p>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useApiStore } from '../stores/index'

export default {
  name: 'Home',
  setup() {
    const apiStore = useApiStore()
    const apiStatus = ref('')

    const checkAPI = async () => {
      try {
        const response = await apiStore.checkHealth()
        apiStatus.value = `✅ ${response.message}`
      } catch (error) {
        apiStatus.value = `❌ API Error: ${error.message}`
      }
    }

    return {
      apiStatus,
      checkAPI
    }
  }
}
</script>

<style scoped>
.features ul {
  text-align: left;
  display: inline-block;
}

.api-status {
  margin-top: 2rem;
  padding: 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
}
</style>