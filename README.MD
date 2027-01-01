# Attendance App - PDF Generator for Course Attendance Lists

A Flask application that generates PDF attendance lists for courses. Available as both web interface and REST API microservice.

## Features

- Generate weekly attendance lists in PDF format
- Support for CSV file upload or manual text input
- Web interface for easy form-based usage
- REST API for microservice integration
- Docker support for containerized deployment
- Multi-architecture Docker images (amd64/arm64)

## Quick Start with Docker

### Run the API microservice:
```bash
docker run -p 5000:5000 minetech0/attendance-app-api:latest
```

### Test the API:
```bash
# Health check
curl http://localhost:5000/api/health

# Create attendance list
curl -X POST http://localhost:5000/api/attendance \
  -H "Content-Type: application/json" \
  -d '{
    "course_name": "Test Course",
    "start_date": "2025-01-06",
    "end_date": "2025-02-10",
    "participants": ["John Doe", "Jane Smith"]
  }'
```

## Local Development

### Prerequisites
- Python 3.14+
- Liberation fonts in `/usr/share/fonts/truetype/liberation` (Debian/Ubuntu: `fonts-liberation`)
- Poetry (for dependency management)

### Setup
1. Clone the repository
2. Run `poetry install` to install dependencies
3. Choose your mode:

#### Web Interface Mode:
```bash
poetry run python app.py
```
Visit `http://localhost:5000/` for the web form.

#### API-Only Mode:
```bash
poetry run python app_api.py
```
API endpoints available at `http://localhost:5000/api/`

## Docker Development

### Build and run locally:
```bash
make build
make run
```

### Using docker-compose:
```bash
docker-compose up -d
```

### Available make commands:
```bash
make help          # Show all available commands
make build         # Build Docker image
make run           # Run container locally
make test          # Test API endpoints
make stop          # Stop local container
make clean         # Remove images and containers
```

## API Documentation

See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) for detailed API usage.

### Quick API Examples:

#### Create attendance list (JSON response):
```bash
POST /api/attendance
Content-Type: application/json

{
  "course_name": "Python Course",
  "start_date": "2025-01-06",
  "end_date": "2025-03-17",
  "participants": ["Alice Johnson", "Bob Wilson"]
}
```

#### Download attendance list as PDF file:
```bash
POST /api/attendance/file
# Same JSON payload, returns PDF file
```

## Web Interface Usage

1. Go to `http://localhost:5000/`
2. Fill in the course details:
   - Course name
   - Start date
   - End date
3. Add participants either by:
   - Uploading a CSV file with a `name` column
   - Typing names manually (one per line)
4. Click "Generate PDF"

## CSV Format

When using CSV files, ensure they have a `name` column:

```csv
name
Matti Meikäläinen
Liisa Liisamäki
Pekka Pekkanen
```

## Deployment

### GitHub Actions

The repository includes GitHub Actions workflow that:
- Builds multi-architecture Docker images
- Pushes to Docker Hub automatically
- Runs integration tests
- Updates Docker Hub description

### Required Secrets for GitHub Actions:
- `DOCKERHUB_USERNAME`: Your Docker Hub username
- `DOCKERHUB_TOKEN`: Your Docker Hub access token

### Production Deployment:
```bash
# Using the published image
docker run -d \
  --name attendance-api \
  -p 5000:5000 \
  --restart unless-stopped \
  minetech0/attendance-app-api:latest
```

## Environment Variables

- `PORT`: Server port (default: 5000)
- `FLASK_ENV`: Environment mode (production/development)
- `PYTHONUNBUFFERED`: Set to 1 for proper logging in containers

## Health Checks

The Docker container includes built-in health checks:
```bash
# Manual health check
curl http://localhost:5000/api/health
```

## Architecture

- **app.py**: Web interface version with forms
- **app_api.py**: API-only microservice version  
- **attendance_service.py**: Business logic and PDF generation
- **Dockerfile**: Multi-stage build for production
- **GitHub Actions**: Automated CI/CD pipeline

## Testing

### API Testing:
```bash
# Run the provided test script
python test_api.py

# Or use make command
make dev-test
```

### Manual Testing:
```bash
# Start the service
make run

# Test endpoints
make test
make test-file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with both web and API modes
5. Submit a pull request

## License

This project is open source. See repository for license details.