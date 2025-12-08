// frontend/src/types/api.ts
/**
 * API response types that mirror the Django-Ninja Pydantic schemas
 */

export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface TaskInput {
  title: string;
  description?: string | null;
  completed?: boolean;
}

export interface TaskUpdate {
  title?: string | null;
  description?: string | null;
  completed?: boolean | null;
}

export interface Category {
  id: number;
  name: string;
  description: string | null;
  created_at: string;
}

export interface CategoryInput {
  name: string;
  description?: string | null;
}

export interface CategoryUpdate {
  name?: string | null;
  description?: string | null;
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