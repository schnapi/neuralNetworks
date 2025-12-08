from ninja import Router
from ninja.pagination import paginate
from django.shortcuts import aget_object_or_404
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


# region Task endpoints
# Task endpoints
@api_router.get("/tasks", response=list[TaskOut], tags=["Tasks"])
@paginate
async def list_tasks(request):
    """Get all tasks with pagination support.

    Returns a paginated list of all tasks in the system.
    """
    return Task.objects.all()


@api_router.post("/tasks", response=TaskOut, tags=["Tasks"])
async def create_task(request, task_in: TaskIn):
    """Create a new task in the system.

    Creates a task with the provided data and assigns it to a default user.
    If the default user doesn't exist, it will be created automatically.
    """
    # For now, we'll use the first user or create one
    user, _ = await User.objects.aget_or_create(username="default_user")

    task = await Task.objects.acreate(
        title=task_in.title,
        description=task_in.description,
        completed=task_in.completed,
        created_by=user,
    )
    return task


@api_router.get("/tasks/{task_id}", response=TaskOut, tags=["Tasks"])
async def get_task(request, task_id: int):
    """Get a specific task by its ID.

    Retrieves a single task or returns 404 if not found.
    """
    task = await aget_object_or_404(Task, id=task_id)
    return task


@api_router.put("/tasks/{task_id}", response=TaskOut, tags=["Tasks"])
async def update_task(request, task_id: int, task_update: TaskUpdate):
    """Update a specific task with provided data.

    Only updates fields that are provided in the request payload.
    Uses exclude_unset=True to ignore fields not present in the update.
    """
    task = await aget_object_or_404(Task, id=task_id)

    # Update only provided fields using model_dump for Pydantic v2 compatibility
    for attr, value in task_update.model_dump(exclude_unset=True).items():
        setattr(task, attr, value)

    await task.asave()
    return task


@api_router.delete("/tasks/{task_id}", response=MessageOut, tags=["Tasks"])
async def delete_task(request, task_id: int):
    """Delete a specific task from the system.

    Permanently removes the task and returns a confirmation message.
    """
    task = await aget_object_or_404(Task, id=task_id)
    await task.adelete()
    return {"message": f"Task {task_id} deleted successfully"}


# endregion


# region Category endpoints
# Category endpoints
@api_router.get("/categories", response=list[CategoryOut], tags=["Categories"])
@paginate
async def list_categories(request):
    """Get all categories with pagination support.

    Returns a paginated list of all categories in the system.
    """
    return Category.objects.all()


@api_router.post("/categories", response=CategoryOut, tags=["Categories"])
async def create_category(request, category_in: CategoryIn):
    """Create a new category in the system.

    Creates a category with the provided name and optional description.
    """
    category = await Category.objects.acreate(
        name=category_in.name, description=category_in.description
    )
    return category


@api_router.get("/categories/{category_id}", response=CategoryOut, tags=["Categories"])
async def get_category(request, category_id: int):
    """Get a specific category by its ID.

    Retrieves a single category or returns 404 if not found.
    """
    category = await aget_object_or_404(Category, id=category_id)
    return category


@api_router.put("/categories/{category_id}", response=CategoryOut, tags=["Categories"])
async def update_category(request, category_id: int, category_update: CategoryUpdate):
    """Update a specific category with provided data.

    Only updates fields that are provided in the request payload.
    Uses exclude_unset=True to ignore fields not present in the update.
    """
    category = await aget_object_or_404(Category, id=category_id)

    # Update only provided fields using model_dump for Pydantic v2 compatibility
    for attr, value in category_update.model_dump(exclude_unset=True).items():
        setattr(category, attr, value)

    await category.asave()
    return category


@api_router.delete("/categories/{category_id}", response=MessageOut, tags=["Categories"])
async def delete_category(request, category_id: int):
    """Delete a specific category from the system.

    Permanently removes the category and returns a confirmation message.
    """
    category = await aget_object_or_404(Category, id=category_id)
    await category.adelete()
    return {"message": f"Category {category_id} deleted successfully"}


# endregion


# Health check endpoint
@api_router.get("/health", response=MessageOut, tags=["System"])
async def health_check(request):
    """Health check endpoint for system monitoring.

    Returns a simple message confirming the API is running successfully.
    """
    return {"message": "API is running successfully"}
