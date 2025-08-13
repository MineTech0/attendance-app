# Attendance App API Documentation

This application provides both a web interface and REST API endpoints for generating attendance lists.

## Web Interface
- **URL**: `/`
- **Method**: GET (form) / POST (submit)
- **Description**: Traditional web form interface for creating attendance PDFs

## API Endpoints

### Health Check
- **URL**: `/api/health`
- **Method**: GET
- **Description**: Check if the service is running
- **Response**:
```json
{
  "status": "healthy",
  "service": "attendance-app", 
  "timestamp": "2025-08-04T12:00:00"
}
```

### Create Attendance List (JSON Response)
- **URL**: `/api/attendance`
- **Method**: POST
- **Content-Type**: application/json
- **Description**: Generate attendance list and return as base64 encoded PDF

**Request Body Option 1 - Direct participants list:**
```json
{
  "course_name": "Alkeiskurssi Kevät 2025",
  "start_date": "2025-01-06",
  "end_date": "2025-03-17",
  "participants": ["Matti Meikäläinen", "Liisa Liisamäki", "Pekka Pekkanen"]
}
```

**Request Body Option 2 - CSV data (base64 encoded):**
```json
{
  "course_name": "Alkeiskurssi Kevät 2025", 
  "start_date": "2025-01-06",
  "end_date": "2025-03-17",
  "csv_data": "bmFtZQpNYXR0aSBNZWlrw6RsYWluZW4KTGlpc2EgTGlpc2Ftw6RraQpQZWtrYSBQZWtrYW5lbg=="
}
```

**Request Body Option 3 - Text participants:**
```json
{
  "course_name": "Alkeiskurssi Kevät 2025",
  "start_date": "2025-01-06", 
  "end_date": "2025-03-17",
  "participants_text": "Matti Meikäläinen\nLiisa Liisamäki\nPekka Pekkanen"
}
```

**Response:**
```json
{
  "success": true,
  "pdf_base64": "JVBERi0xLjMKMSAwIG9iago8PAovVHlwZSAvQ2F0YWxvZw...",
  "filename": "Alkeiskurssi Kevät 2025_läsnäololista.pdf",
  "participant_count": 3,
  "course_dates": ["2025-01-06", "2025-01-13", "2025-01-20", ...]
}
```

### Create Attendance List (File Download)
- **URL**: `/api/attendance/file`
- **Method**: POST  
- **Content-Type**: application/json
- **Description**: Generate attendance list and return as file download
- **Request Body**: Same as `/api/attendance`
- **Response**: PDF file download

## Error Responses

All API endpoints return error responses in the following format:

```json
{
  "error": "Error message description"
}
```

Common HTTP status codes:
- `400 Bad Request`: Invalid input data or missing required fields
- `500 Internal Server Error`: Server-side processing error

## Date Format

All dates should be provided in ISO format: `YYYY-MM-DD` (e.g., "2025-01-06")

## CSV Format

When using CSV data, the file must contain a column named "name" with participant names:

```csv
name
Matti Meikäläinen  
Liisa Liisamäki
Pekka Pekkanen
```

## Example Usage

### Using curl to create attendance list:

```bash
curl -X POST http://localhost:5000/api/attendance \
  -H "Content-Type: application/json" \
  -d '{
    "course_name": "Test Course",
    "start_date": "2025-01-06", 
    "end_date": "2025-02-10",
    "participants": ["John Doe", "Jane Smith"]
  }'
```

### Using Python requests:

```python
import requests
import base64

# Create attendance list
response = requests.post('http://localhost:5000/api/attendance', json={
    'course_name': 'Python Course',
    'start_date': '2025-01-06',
    'end_date': '2025-03-17', 
    'participants': ['Alice Johnson', 'Bob Wilson']
})

data = response.json()
if data['success']:
    # Decode base64 PDF
    pdf_content = base64.b64decode(data['pdf_base64'])
    with open(data['filename'], 'wb') as f:
        f.write(pdf_content)
    print(f"PDF saved as {data['filename']}")
```

## Running as Microservice

The application can be run as a standalone microservice:

```bash
# Install dependencies
pip install flask pandas fpdf2

# Run the service
python app.py
```

The service will start on `http://localhost:5000` by default.

For production deployment, consider using a WSGI server like gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```
