"""
Attendance List Service
Business logic for generating attendance PDFs
"""
import csv
import io
from datetime import datetime, timedelta
from typing import List

from fpdf import FPDF
from fpdf.enums import XPos, YPos

# Arial-compatible font with Latin Extended, Greek and Cyrillic glyphs (Debian: fonts-liberation)
FONT = 'Liberation'
FONT_DIR = '/usr/share/fonts/truetype/liberation'


class PDF(FPDF):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.add_font(FONT, '', f'{FONT_DIR}/LiberationSans-Regular.ttf')
        self.add_font(FONT, 'B', f'{FONT_DIR}/LiberationSans-Bold.ttf')
        self.add_font(FONT, 'I', f'{FONT_DIR}/LiberationSans-Italic.ttf')

    def header(self):
        self.set_font(FONT, 'B', 12)
        self.cell(0, 10, 'Läsnäololista', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
        
    def footer(self):
        # Add generated date
        self.set_y(-15)
        self.set_font(FONT, 'I', 8)
        self.cell(0, 10, f'Tulostettu: {datetime.now().strftime("%d.%m.%Y %H:%M")}', align='C')


class AttendanceService:
    """Service class for attendance list operations"""
    
    @staticmethod
    def parse_participants_from_csv(csv_content: bytes) -> List[str]:
        """Parse participants from CSV content"""
        try:
            reader = csv.DictReader(io.StringIO(csv_content.decode('utf-8-sig')))
            if 'name' not in (reader.fieldnames or []):
                raise ValueError("CSV must contain a 'name' column")
            return [row['name'] for row in reader if row['name'] and row['name'].strip()]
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
                            participants: List[str]) -> bytes:
        """
        Create attendance list PDF
        
        Args:
            course_name: Name of the course
            start_date: Course start date
            end_date: Course end date
            participants: List of participant names
            
        Returns:
            PDF content. Nothing is written to disk, as the list contains personal data.
        """
        if not participants:
            raise ValueError("Participant list cannot be empty")
        
        if start_date > end_date:
            raise ValueError("Start date cannot be after end date")
        
        # Sort participants alphabetically
        participants = sorted(participants)
        
        pdf = PDF('P', 'mm', 'A4')  # Portrait orientation, millimeters, A4 size
        pdf.add_page()
        
        pdf.set_font(FONT, 'B', 16)
        pdf.cell(0, 10, course_name, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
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
        pdf.set_font(FONT, 'B', font_size)
        name_width = max([pdf.get_string_width(name) for name in participants]) + 4
        
        pdf.cell(name_width, row_height, 'Osallistuja', 1)
        for date in course_dates:
            pdf.cell(col_width, row_height, date.strftime("%d.%m"), 1)
        pdf.ln()

        # Table body
        pdf.set_font(FONT, '', font_size)
        for participant in participants:
            pdf.cell(name_width, row_height, participant, 1)
            for _ in course_dates:
                pdf.cell(col_width, row_height, '', 1)  # Empty cell for checkmark
            pdf.ln()

        return bytes(pdf.output())
    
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
