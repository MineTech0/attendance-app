"""
Attendance List Service
Business logic for generating attendance PDFs
"""
import pandas as pd
from fpdf import FPDF
from datetime import datetime, timedelta
import os
from typing import List, Optional
import io
import base64


class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Läsnäololista', 0, 1, 'C')
        
    def footer(self):
        # Add generated date
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Tulostettu: {datetime.now().strftime("%d.%m.%Y %H:%M")}', 0, 0, 'C')


class AttendanceService:
    """Service class for attendance list operations"""
    
    @staticmethod
    def parse_participants_from_csv(csv_content: bytes) -> List[str]:
        """Parse participants from CSV content"""
        try:
            # Read CSV from bytes
            df = pd.read_csv(io.BytesIO(csv_content))
            if 'name' not in df.columns:
                raise ValueError("CSV must contain a 'name' column")
            return df['name'].dropna().tolist()
        except Exception as e:
            raise ValueError(f"Error parsing CSV: {str(e)}")
    
    @staticmethod
    def parse_participants_from_text(text: str) -> List[str]:
        """Parse participants from text (one name per line)"""
        if not text or not text.strip():
            return []
        return [name.strip() for name in text.split('\n') if name.strip()]
    
    @staticmethod
    def generate_course_dates(start_date: datetime, end_date: datetime) -> List[datetime]:
        """Generate weekly course dates between start and end date"""
        dates = []
        current_date = start_date
        while current_date <= end_date:
            dates.append(current_date)
            current_date += timedelta(weeks=1)
        return dates
    
    @staticmethod
    def create_attendance_pdf(course_name: str, start_date: datetime, end_date: datetime, 
                            participants: List[str], save_to_file: bool = True) -> str:
        """
        Create attendance list PDF
        
        Args:
            course_name: Name of the course
            start_date: Course start date
            end_date: Course end date
            participants: List of participant names
            save_to_file: Whether to save to file (True) or return base64 content (False)
            
        Returns:
            File path if save_to_file=True, base64 encoded PDF content if save_to_file=False
        """
        if not participants:
            raise ValueError("Participant list cannot be empty")
        
        if start_date > end_date:
            raise ValueError("Start date cannot be after end date")
        
        # Sort participants alphabetically
        participants = sorted(participants)
        
        pdf = PDF('P', 'mm', 'A4')  # Portrait orientation, millimeters, A4 size
        pdf.add_page()
        
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, f'{course_name}', 0, 1, 'C')
        pdf.ln(5)
        
        # Generate dates for the course
        course_dates = AttendanceService.generate_course_dates(start_date, end_date)
        
        # Calculate the width of each column
        col_width = (210 - 50) / (len(course_dates) + 1)  # A4 width is 210mm, leaving space for the participant column

        # Calculate the height of each row and font size
        row_height = 10
        max_rows = int((297 - 50 - 30) / row_height)  # A4 height is 297mm, leaving some space for margins and headers

        if len(participants) > max_rows:
            row_height = (297 - 50 - 30) / len(participants)  # Adjust row height to fit all participants
        
        # Adjust font size based on row height
        font_size = max(6, int(row_height - 2))  # Ensure font size is not too small
        
        # Table header
        pdf.set_font('Arial', 'B', font_size)
        name_width = max([pdf.get_string_width(name) for name in participants]) + 4
        
        pdf.cell(name_width, row_height, 'Osallistuja', 1)
        for date in course_dates:
            pdf.cell(col_width, row_height, date.strftime("%d.%m"), 1)
        pdf.ln()

        # Table body
        pdf.set_font('Arial', '', font_size)
        for participant in participants:
            pdf.cell(name_width, row_height, participant, 1)
            for _ in course_dates:
                pdf.cell(col_width, row_height, '', 1)  # Empty cell for checkmark
            pdf.ln()

        if save_to_file:
            # Save to file
            filename = f"{course_name}_läsnäololista.pdf"
            output_path = os.path.join('static', filename)
            os.makedirs('static', exist_ok=True)
            pdf.output(output_path)
            return output_path
        else:
            # Return base64 encoded content
            pdf_content = pdf.output(dest='S').encode('latin1')
            return base64.b64encode(pdf_content).decode('utf-8')
    
    @staticmethod
    def validate_course_data(course_name: str, start_date: str, end_date: str) -> tuple:
        """
        Validate and parse course data
        
        Returns:
            tuple: (parsed_start_date, parsed_end_date)
        """
        if not course_name or not course_name.strip():
            raise ValueError("Course name is required")
        
        try:
            parsed_start_date = datetime.strptime(start_date, "%Y-%m-%d")
            parsed_end_date = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Invalid date format. Use YYYY-MM-DD")
        
        if parsed_start_date > parsed_end_date:
            raise ValueError("Start date cannot be after end date")
        
        return parsed_start_date, parsed_end_date
