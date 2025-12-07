from ninja import ModelSchema, Schema
from pydantic import Field

from .models import Task, Category


# Task Schemas
class TaskIn(Schema):
    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    completed: bool = False


class TaskOut(ModelSchema):
    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "completed",
            "created_at",
            "updated_at",
        ]


class TaskUpdate(Schema):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    completed: bool | None = None


# Category Schemas
class CategoryIn(Schema):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None


class CategoryOut(ModelSchema):
    class Meta:
        model = Category
        fields = ["id", "name", "description", "created_at"]


class CategoryUpdate(Schema):
    name: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = None


# Response Schemas
class MessageOut(Schema):
    message: str


class ErrorOut(Schema):
    error: str
    details: dict | None = None
