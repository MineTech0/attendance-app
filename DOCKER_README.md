# Attendance App API

A microservice for generating PDF attendance lists with Flask REST API.

## Quick Start

```bash
# Run the container
docker run -p 5000:5000 minetech0/attendance-app-api:latest

# Test the API
curl http://localhost:5000/api/health
```

## API Endpoints

### Health Check
```bash
GET /api/health
```

### Create Attendance List
```bash
POST /api/attendance
Content-Type: application/json

{
  "course_name": "My Course",
  "start_date": "2025-01-06",
  "end_date": "2025-02-10",
  "participants": ["John Doe", "Jane Smith"]
}
```

### Download Attendance List as File
```bash
POST /api/attendance/file
Content-Type: application/json

# Same payload as /api/attendance
# Returns PDF file for download
```

## Environment Variables

- `PORT`: Server port (default: 5000)
- `FLASK_ENV`: Environment mode (production/development)

## Docker Compose Example

```yaml
version: '3.8'
services:
  attendance-api:
    image: minetech0/attendance-app-api:latest
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
    restart: unless-stopped
```

## API Response Format

### Success Response
```json
{
  "success": true,
  "pdf_base64": "JVBERi0xLjMK...",
  "filename": "My Course_läsnäololista.pdf",
  "participant_count": 2,
  "course_dates": ["2025-01-06", "2025-01-13", ...]
}
```

### Error Response
```json
{
  "error": "Error message description"
}
```

## Data Formats

### Dates
Use ISO format: `YYYY-MM-DD` (e.g., "2025-01-06")

### CSV Input
For CSV data, encode as base64:
```csv
name
John Doe
Jane Smith
Bob Wilson
```

### Weekly Schedule
The service generates weekly attendance dates between start and end dates.

## Health Check

The container includes a health check that tests the `/api/health` endpoint every 30 seconds.

## Multi-Architecture Support

This image supports both `linux/amd64` and `linux/arm64` architectures.

## Security

- Runs as non-root user
- No web UI exposed (API only)
- Input validation on all endpoints

## Source Code

GitHub: https://github.com/MineTech0/attendance-app

## License

This project is open source. See the repository for license details.
