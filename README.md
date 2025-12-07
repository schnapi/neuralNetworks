# Django Ninja + Vue 3 Project

A full-stack application using Django Ninja for the backend API and Vue 3 with Vite for the frontend.

## Project Structure

```
.
├── api/                    # Django app for API endpoints
│   ├── models.py          # Database models
│   ├── schemas.py         # Pydantic schemas for API
│   ├── views.py           # API views and endpoints
│   └── admin.py           # Django admin configuration
├── core/                  # Django project settings
│   ├── settings.py        # Django settings
│   ├── urls.py           # URL configuration
│   ├── wsgi.py           # WSGI configuration
│   └── asgi.py           # ASGI configuration
├── frontend/              # Vue 3 frontend
│   ├── src/
│   │   ├── views/        # Vue components/pages
│   │   ├── stores/       # Pinia stores
│   │   ├── router/       # Vue Router configuration
│   │   └── App.vue       # Main Vue component
│   ├── package.json      # NPM dependencies
│   └── vite.config.js    # Vite configuration
└── requirements.txt       # Python dependencies
```

## Features

- **Backend (Django Ninja)**:
  - RESTful API with automatic OpenAPI documentation
  - Pydantic schemas for request/response validation
  - CORS configuration for frontend integration
  - Sample Task and Category models
  - Django admin interface

- **Frontend (Vue 3 + Vite)**:
  - Modern Vue 3 with Composition API
  - Pinia for state management
  - Vue Router for navigation
  - Axios for API communication
  - Responsive design

## Setup Instructions

### Backend Setup

1. Create and activate a virtual environment:
   ```cmd
   python -m venv venv
   venv\\Scripts\\activate
   ```

2. Install Python dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

3. Create environment file:
   ```cmd
   copy .env.example .env
   ```

4. Run migrations:
   ```cmd
   python manage.py makemigrations
   python manage.py migrate
   ```

5. Create superuser (optional):
   ```cmd
   python manage.py createsuperuser
   ```

6. Run Django development server:
   ```cmd
   python manage.py runserver
   ```

The API will be available at: http://localhost:8000/api/

### Frontend Setup

1. Navigate to frontend directory:
   ```cmd
   cd frontend
   ```

2. Install Node.js dependencies:
   ```cmd
   npm install
   ```

3. Run Vite development server:
   ```cmd
   npm run dev
   ```

The frontend will be available at: http://localhost:5173/

## API Endpoints

- **Health Check**: `GET /api/health`
- **Tasks**:
  - `GET /api/tasks` - List all tasks
  - `POST /api/tasks` - Create new task
  - `GET /api/tasks/{id}` - Get specific task
  - `PUT /api/tasks/{id}` - Update task
  - `DELETE /api/tasks/{id}` - Delete task
- **Categories**:
  - `GET /api/categories` - List all categories
  - `POST /api/categories` - Create new category
  - `GET /api/categories/{id}` - Get specific category
  - `PUT /api/categories/{id}` - Update category
  - `DELETE /api/categories/{id}` - Delete category

## API Documentation

Once the Django server is running, visit:
- Swagger UI: http://localhost:8000/api/docs
- OpenAPI JSON: http://localhost:8000/api/openapi.json

## Development

### Backend Development
- Models are in `api/models.py`
- API schemas are in `api/schemas.py`
- API endpoints are in `api/views.py`
- Django settings are in `core/settings.py`

### Frontend Development
- Vue components are in `frontend/src/views/`
- Pinia stores are in `frontend/src/stores/`
- Routing is configured in `frontend/src/router/`
- API service is in `frontend/src/stores/api.js`

## Production Deployment

1. Set `DEBUG=False` in your environment
2. Configure a production database (PostgreSQL recommended)
3. Set proper `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`
4. Build frontend: `npm run build`
5. Configure a web server (nginx, Apache) to serve static files
6. Use a WSGI server like Gunicorn for Django

## Access Points
- API: http://localhost:8000/api/
- API Docs: http://localhost:8000/api/docs
- Frontend: http://localhost:5173/
- Admin: http://localhost:8000/admin/ (after creating superuser)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

This project is licensed under the MIT License.