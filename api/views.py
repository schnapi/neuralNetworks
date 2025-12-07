from ninja import Router
from ninja.pagination import paginate
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from .models import Task, Category
from .schemas import (
    TaskIn,
    TaskOut,
    TaskUpdate,
    CategoryIn,
    CategoryOut,
    CategoryUpdate,
    MessageOut,
)

# Create API router
api_router = Router()


# Task endpoints
@api_router.get("/tasks", response=list[TaskOut], tags=["Tasks"])
@paginate
def list_tasks(request):
    """Get all tasks"""
    return Task.objects.all()


@api_router.post("/tasks", response=TaskOut, tags=["Tasks"])
def create_task(request, task_in: TaskIn):
    """Create a new task"""
    # For now, we'll use the first user or create one
    user, _ = User.objects.get_or_create(username="default_user")

    task = Task.objects.create(
        title=task_in.title,
        description=task_in.description,
        completed=task_in.completed,
        created_by=user,
    )
    return task


@api_router.get("/tasks/{task_id}", response=TaskOut, tags=["Tasks"])
def get_task(request, task_id: int):
    """Get a specific task"""
    task = get_object_or_404(Task, id=task_id)
    return task


@api_router.put("/tasks/{task_id}", response=TaskOut, tags=["Tasks"])
def update_task(request, task_id: int, task_update: TaskUpdate):
    """Update a specific task"""
    task = get_object_or_404(Task, id=task_id)

    for attr, value in task_update.dict(exclude_unset=True).items():
        setattr(task, attr, value)

    task.save()
    return task


@api_router.delete("/tasks/{task_id}", response=MessageOut, tags=["Tasks"])
def delete_task(request, task_id: int):
    """Delete a specific task"""
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    return {"message": f"Task {task_id} deleted successfully"}


# Category endpoints
@api_router.get("/categories", response=list[CategoryOut], tags=["Categories"])
def list_categories(request):
    """Get all categories"""
    return Category.objects.all()


@api_router.post("/categories", response=CategoryOut, tags=["Categories"])
def create_category(request, category_in: CategoryIn):
    """Create a new category"""
    category = Category.objects.create(
        name=category_in.name, description=category_in.description
    )
    return category


@api_router.get("/categories/{category_id}", response=CategoryOut, tags=["Categories"])
def get_category(request, category_id: int):
    """Get a specific category"""
    category = get_object_or_404(Category, id=category_id)
    return category


@api_router.put("/categories/{category_id}", response=CategoryOut, tags=["Categories"])
def update_category(request, category_id: int, category_update: CategoryUpdate):
    """Update a specific category"""
    category = get_object_or_404(Category, id=category_id)

    for attr, value in category_update.dict(exclude_unset=True).items():
        setattr(category, attr, value)

    category.save()
    return category


@api_router.delete(
    "/categories/{category_id}", response=MessageOut, tags=["Categories"]
)
def delete_category(request, category_id: int):
    """Delete a specific category"""
    category = get_object_or_404(Category, id=category_id)
    category.delete()
    return {"message": f"Category {category_id} deleted successfully"}


# Health check endpoint
@api_router.get("/health", response=MessageOut, tags=["System"])
def health_check(request):
    """Health check endpoint"""
    return {"message": "API is running successfully"}
