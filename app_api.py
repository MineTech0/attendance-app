from flask import Flask, jsonify
from datetime import datetime
import base64
import io
import os
from attendance_service import AttendanceService

app = Flask(__name__)

# Disable web UI routes - API only
@app.route('/', methods=['GET'])
def index():
    """Root endpoint - API info only"""
    return jsonify({
        "service": "attendance-app-api",
        "version": "1.0.0",
        "description": "Attendance list generation microservice",
        "endpoints": {
            "health": "/api/health",
            "create_attendance": "/api/attendance",
            "create_attendance_file": "/api/attendance/file"
        },
        "documentation": "See API_DOCUMENTATION.md for detailed usage"
    })

# API Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "attendance-app-api",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/attendance', methods=['POST'])
def create_attendance_api():
    """
    Create attendance list via API
    
    Expected JSON payload:
    {
        "course_name": "Course Name",
        "start_date": "2025-01-01",
        "end_date": "2025-03-01",
        "participants": ["Name 1", "Name 2", ...]
    }
    
    Or with CSV data:
    {
        "course_name": "Course Name", 
        "start_date": "2025-01-01",
        "end_date": "2025-03-01",
        "csv_data": "base64 encoded CSV content"
    }
    
    Returns:
    {
        "success": true,
        "pdf_base64": "base64 encoded PDF content",
        "filename": "course_name_läsnäololista.pdf"
    }
    """
    from flask import request
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "JSON data required"}), 400
        
        course_name = data.get('course_name')
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        
        # Validate course data
        start_date, end_date = AttendanceService.validate_course_data(
            course_name, start_date_str, end_date_str
        )
        
        # Get participants
        participants = []
        if 'participants' in data:
            participants = data['participants']
            if not isinstance(participants, list):
                return jsonify({"error": "Participants must be a list"}), 400
        elif 'csv_data' in data:
            # Decode base64 CSV data
            try:
                csv_content = base64.b64decode(data['csv_data'])
                participants = AttendanceService.parse_participants_from_csv(csv_content)
            except Exception as e:
                return jsonify({"error": f"Invalid CSV data: {str(e)}"}), 400
        elif 'participants_text' in data:
            participants = AttendanceService.parse_participants_from_text(data['participants_text'])
        else:
            return jsonify({"error": "Either 'participants', 'csv_data', or 'participants_text' is required"}), 400
        
        if not participants:
            return jsonify({"error": "No participants found"}), 400
        
        # Generate PDF as base64
        pdf_content = AttendanceService.create_attendance_pdf(
            course_name, start_date, end_date, participants
        )
        
        return jsonify({
            "success": True,
            "pdf_base64": base64.b64encode(pdf_content).decode('ascii'),
            "filename": f"{course_name}_läsnäololista.pdf",
            "participant_count": len(participants),
            "course_dates": [date.strftime("%Y-%m-%d") for date in AttendanceService.generate_course_dates(start_date, end_date)]
        })
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@app.route('/api/attendance/file', methods=['POST'])
def create_attendance_file_api():
    """
    Create attendance list and return file download via API
    
    Same payload as /api/attendance but returns PDF file for download
    """
    from flask import request, send_file
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "JSON data required"}), 400
        
        course_name = data.get('course_name')
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        
        # Validate course data
        start_date, end_date = AttendanceService.validate_course_data(
            course_name, start_date_str, end_date_str
        )
        
        # Get participants (same logic as above)
        participants = []
        if 'participants' in data:
            participants = data['participants']
            if not isinstance(participants, list):
                return jsonify({"error": "Participants must be a list"}), 400
        elif 'csv_data' in data:
            try:
                csv_content = base64.b64decode(data['csv_data'])
                participants = AttendanceService.parse_participants_from_csv(csv_content)
            except Exception as e:
                return jsonify({"error": f"Invalid CSV data: {str(e)}"}), 400
        elif 'participants_text' in data:
            participants = AttendanceService.parse_participants_from_text(data['participants_text'])
        else:
            return jsonify({"error": "Either 'participants', 'csv_data', or 'participants_text' is required"}), 400
        
        if not participants:
            return jsonify({"error": "No participants found"}), 400
        
        # Generate PDF file
        pdf_content = AttendanceService.create_attendance_pdf(
            course_name, start_date, end_date, participants
        )
        
        return send_file(
            io.BytesIO(pdf_content),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{course_name}_läsnäololista.pdf",
        )
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

# Disable any non-API routes
@app.errorhandler(404)
def not_found(error):
    """Custom 404 handler for API-only access"""
    return jsonify({
        "error": "Endpoint not found",
        "message": "This is an API-only service. Available endpoints: /api/health, /api/attendance, /api/attendance/file"
    }), 404

if __name__ == '__main__':
    # For development only - production uses gunicorn
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
