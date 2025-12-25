# Asana Tracker

A FastAPI application.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) - Python package manager

## Setup

```bash
# Install dependencies
make install-dev

# Run the development server
make run
```

The API will be available at http://localhost:8000

## Development

```bash
# Run tests
make test

# Format code
make format

# Lint code
make lint

# Type check
make type-check

# Run all checks
make all
```

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /docs` - OpenAPI documentation (Swagger UI)
- `GET /redoc` - ReDoc documentation
