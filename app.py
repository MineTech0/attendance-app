from flask import Flask, render_template, request, send_file, jsonify
from datetime import datetime
import io
from attendance_service import AttendanceService

app = Flask(__name__)

# Web interface routes
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            course_name = request.form['course_name']
            start_date_str = request.form['start_date']
            end_date_str = request.form['end_date']
            
            # Validate course data
            start_date, end_date = AttendanceService.validate_course_data(
                course_name, start_date_str, end_date_str
            )
            
            # Get participants
            participants = []
            participants_file = request.files.get('participants_file')
            if participants_file and participants_file.filename != '':
                # Parse from CSV file
                csv_content = participants_file.read()
                participants = AttendanceService.parse_participants_from_csv(csv_content)
            else:
                # Parse from text input
                participants_text = request.form.get('participants_text', '')
                participants = AttendanceService.parse_participants_from_text(participants_text)
            
            if not participants:
                return render_template('index.html', error="Osallistujia ei löytynyt")
            
            # Generate PDF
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
            return render_template('index.html', error=str(e))
        except Exception as e:
            return render_template('index.html', error=f"Virhe PDF:n luomisessa: {str(e)}")
    
    return render_template('index.html')

if __name__ == '__main__':
    app.run()
