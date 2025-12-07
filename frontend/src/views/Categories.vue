<template>
  <div class="container">
    <h1>Categories</h1>
    
    <!-- Add Category Form -->
    <form @submit.prevent="addCategory" class="task-form">
      <h2>Add New Category</h2>
      <input 
        v-model="newCategory.name" 
        placeholder="Category name" 
        required 
      />
      <textarea 
        v-model="newCategory.description" 
        placeholder="Category description"
        rows="3"
      ></textarea>
      <button type="submit">Add Category</button>
    </form>

    <!-- Categories List -->
    <div class="task-list">
      <div 
        v-for="category in categories" 
        :key="category.id" 
        class="task-item"
      >
        <div>
          <h3>{{ category.name }}</h3>
          <p v-if="category.description">{{ category.description }}</p>
          <small>Created: {{ formatDate(category.created_at) }}</small>
        </div>
        <div class="task-actions">
          <button @click="deleteCategory(category.id)" class="delete-btn">
            Delete
          </button>
        </div>
      </div>
    </div>

    <div v-if="loading">Loading categories...</div>
    <div v-if="error" class="error">{{ error }}</div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useCategoryStore } from '../stores/categories'

export default {
  name: 'Categories',
  setup() {
    const categoryStore = useCategoryStore()
    const loading = ref(false)
    const error = ref('')
    
    const newCategory = ref({
      name: '',
      description: ''
    })

    const categories = ref([])

    const loadCategories = async () => {
      loading.value = true
      error.value = ''
      try {
        categories.value = await categoryStore.fetchCategories()
      } catch (err) {
        error.value = 'Failed to load categories'
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    const addCategory = async () => {
      if (!newCategory.value.name.trim()) return
      
      try {
        await categoryStore.createCategory(newCategory.value)
        newCategory.value = { name: '', description: '' }
        await loadCategories()
      } catch (err) {
        error.value = 'Failed to create category'
        console.error(err)
      }
    }

    const deleteCategory = async (categoryId) => {
      if (!confirm('Are you sure you want to delete this category?')) return
      
      try {
        await categoryStore.deleteCategory(categoryId)
        await loadCategories()
      } catch (err) {
        error.value = 'Failed to delete category'
        console.error(err)
      }
    }

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString()
    }

    onMounted(loadCategories)

    return {
      categories,
      newCategory,
      loading,
      error,
      addCategory,
      deleteCategory,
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