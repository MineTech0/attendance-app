#!/bin/bash

# Local Docker test script
set -e

echo "🐳 Starting Docker build and test..."

# Build the image
echo "📦 Building Docker image..."
docker build -t attendance-app-api:test .

# Stop any existing test container
echo "🧹 Cleaning up existing containers..."
docker stop attendance-test 2>/dev/null || true
docker rm attendance-test 2>/dev/null || true

# Run the container
echo "🚀 Starting container..."
docker run -d --name attendance-test -p 5001:5000 attendance-app-api:test

# Wait for container to start
echo "⏳ Waiting for container to start..."
sleep 10

# Test health endpoint
echo "🏥 Testing health endpoint..."
if curl -f http://localhost:5001/api/health; then
    echo "✅ Health check passed"
else
    echo "❌ Health check failed"
    docker logs attendance-test
    exit 1
fi

echo

# Test API endpoint
echo "📋 Testing attendance creation..."
if curl -f -X POST http://localhost:5001/api/attendance \
    -H "Content-Type: application/json" \
    -d '{
        "course_name": "Docker Test Course",
        "start_date": "2025-01-06",
        "end_date": "2025-01-13",
        "participants": ["John Doe", "Jane Smith"]
    }' > /dev/null; then
    echo "✅ Attendance creation test passed"
else
    echo "❌ Attendance creation test failed"
    docker logs attendance-test
    exit 1
fi

# Test file download
echo "📄 Testing file download..."
if curl -f -X POST http://localhost:5001/api/attendance/file \
    -H "Content-Type: application/json" \
    -d '{
        "course_name": "Docker Test Course",
        "start_date": "2025-01-06",
        "end_date": "2025-01-13",
        "participants": ["John Doe", "Jane Smith"]
    }' \
    --output docker-test.pdf > /dev/null; then
    echo "✅ File download test passed"
    echo "📄 PDF saved as docker-test.pdf"
else
    echo "❌ File download test failed"
    docker logs attendance-test
    exit 1
fi

# Show container info
echo
echo "📊 Container information:"
docker ps --filter name=attendance-test --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo
echo "🎉 All tests passed! Container is running on http://localhost:5001"
echo
echo "🔧 Useful commands:"
echo "  View logs:    docker logs attendance-test"
echo "  Stop:         docker stop attendance-test"
echo "  Remove:       docker rm attendance-test"
echo "  Shell:        docker exec -it attendance-test /bin/bash"
