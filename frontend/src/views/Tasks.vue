<template>
  <div class="container">
    <h1>Tasks</h1>
    
    <!-- Add Task Form -->
    <form @submit.prevent="addTask" class="task-form">
      <h2>Add New Task</h2>
      <input 
        v-model="newTask.title" 
        placeholder="Task title" 
        required 
      />
      <textarea 
        v-model="newTask.description" 
        placeholder="Task description"
        rows="3"
      ></textarea>
      <label>
        <input 
          type="checkbox" 
          v-model="newTask.completed"
        />
        Completed
      </label>
      <button type="submit">Add Task</button>
    </form>

    <!-- Tasks List -->
    <div class="task-list">
      <div 
        v-for="task in tasks" 
        :key="task.id" 
        :class="['task-item', { completed: task.completed }]"
      >
        <div>
          <h3>{{ task.title }}</h3>
          <p v-if="task.description">{{ task.description }}</p>
          <small>Created: {{ formatDate(task.created_at) }}</small>
        </div>
        <div class="task-actions">
          <button @click="toggleTask(task)">
            {{ task.completed ? 'Mark Incomplete' : 'Mark Complete' }}
          </button>
          <button @click="deleteTask(task.id)" class="delete-btn">
            Delete
          </button>
        </div>
      </div>
    </div>

    <div v-if="loading">Loading tasks...</div>
    <div v-if="error" class="error">{{ error }}</div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useTaskStore } from '../stores/tasks'

export default {
  name: 'Tasks',
  setup() {
    const taskStore = useTaskStore()
    const loading = ref(false)
    const error = ref('')
    
    const newTask = ref({
      title: '',
      description: '',
      completed: false
    })

    const tasks = ref([])

    const loadTasks = async () => {
      loading.value = true
      error.value = ''
      try {
        tasks.value = await taskStore.fetchTasks()
      } catch (err) {
        error.value = 'Failed to load tasks'
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    const addTask = async () => {
      if (!newTask.value.title.trim()) return
      
      try {
        await taskStore.createTask(newTask.value)
        newTask.value = { title: '', description: '', completed: false }
        await loadTasks()
      } catch (err) {
        error.value = 'Failed to create task'
        console.error(err)
      }
    }

    const toggleTask = async (task) => {
      try {
        await taskStore.updateTask(task.id, { completed: !task.completed })
        await loadTasks()
      } catch (err) {
        error.value = 'Failed to update task'
        console.error(err)
      }
    }

    const deleteTask = async (taskId) => {
      if (!confirm('Are you sure you want to delete this task?')) return
      
      try {
        await taskStore.deleteTask(taskId)
        await loadTasks()
      } catch (err) {
        error.value = 'Failed to delete task'
        console.error(err)
      }
    }

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString()
    }

    onMounted(loadTasks)

    return {
      tasks,
      newTask,
      loading,
      error,
      addTask,
      toggleTask,
      deleteTask,
      formatDate
    }
  }
}
</script>

<style scoped>
.task-actions {
  display: flex;
  gap: 0.5rem;
}

.delete-btn {
  background-color: #dc3545;
}

.delete-btn:hover {
  background-color: #c82333;
}

.error {
  color: #dc3545;
  padding: 1rem;
  background-color: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 4px;
  margin-top: 1rem;
}
</style>