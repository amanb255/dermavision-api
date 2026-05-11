"""
PDF Report Generation Service.
"""
import base64
import io
from datetime import datetime

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage
)


class PDFService:
    """Service for generating PDF reports."""

    def __init__(self):
        """Initialize the PDF service with styles."""
        self.styles = self._create_styles()

    def _create_styles(self):
        """
        Create and return paragraph styles for the PDF.

        Returns:
            dict: Dictionary of ParagraphStyle objects.
        """
        styles = {
            'title': ParagraphStyle(
                'title',
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=20,
                alignment=1,  # Center alignment
                fontName='Helvetica-Bold'
            ),
            'heading': ParagraphStyle(
                'heading',
                fontSize=16,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=10,
                spaceBefore=10,
                fontName='Helvetica-Bold'
            ),
            'normal': ParagraphStyle(
                'normal',
                fontSize=11,
                textColor=colors.HexColor('#333333'),
                spaceAfter=8,
                fontName='Helvetica'
            ),
            'disclaimer': ParagraphStyle(
                'disclaimer',
                fontSize=9,
                textColor=colors.HexColor('#666666'),
                spaceAfter=8,
                spaceBefore=20,
                fontName='Helvetica-Oblique',
                leftIndent=20,
                rightIndent=20
            )
        }
        return styles

    def _decode_base64_image(self, base64_data):
        """
        Decode base64 image data to PIL Image.

        Args:
            base64_data (str): Base64 encoded image string.

        Returns:
            PIL.Image.Image: Decoded PIL Image object.
        """
        # Remove data URL prefix if present
        if ',' in base64_data:
            base64_data = base64_data.split(',')[1]

        # Decode base64 to bytes
        img_bytes = base64.b64decode(base64_data)

        # Convert to PIL Image
        img = Image.open(io.BytesIO(img_bytes))

        return img

    def generate_report(self, report_data):
        """
        Generate a PDF report from report data.

        Args:
            report_data (dict): Dictionary containing report information.

        Returns:
            bytes: PDF document as bytes.
        """
        # Create a BytesIO buffer to hold the PDF
        buffer = io.BytesIO()

        # Create the PDF document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )

        # Container for the 'Flowable' objects
        elements = []

        # Title
        title = Paragraph(
            "Skin Lesion Analysis Report",
            self.styles['title']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))

        # Report ID and timestamp
        report_id = report_data.get('report_id', 'N/A')
        timestamp = report_data.get('timestamp', datetime.now().isoformat())

        # Parse timestamp if it's ISO format
        if isinstance(timestamp, str):
            try:
                timestamp_dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                timestamp_str = timestamp_dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp_str = timestamp
        else:
            timestamp_str = str(timestamp)

        report_info = Paragraph(
            f"<b>Report ID:</b> {report_id}<br/><b>Generated:</b> {timestamp_str}",
            self.styles['normal']
        )
        elements.append(report_info)
        elements.append(Spacer(1, 0.2 * inch))

        # Patient Information
        patient_heading = Paragraph("Patient Information", self.styles['heading'])
        elements.append(patient_heading)

        patient_name = report_data.get('patient_name', 'N/A')
        patient_age = report_data.get('patient_age', 'N/A')

        patient_info = Paragraph(
            f"<b>Name:</b> {patient_name}<br/><b>Age:</b> {patient_age}",
            self.styles['normal']
        )
        elements.append(patient_info)
        elements.append(Spacer(1, 0.2 * inch))

        # Image Section
        image_heading = Paragraph("Lesion Image", self.styles['heading'])
        elements.append(image_heading)

        # Decode and add image thumbnail
        if 'image' in report_data and report_data['image']:
            try:
                pil_img = self._decode_base64_image(report_data['image'])

                # Convert PIL Image to ReportLab Image
                img_buffer = io.BytesIO()
                pil_img.save(img_buffer, format='PNG')
                img_buffer.seek(0)

                # Create ReportLab image with max width of 4 inches
                img = RLImage(img_buffer, width=4*inch, height=4*inch)
                elements.append(img)
            except Exception as e:
                error_text = Paragraph(
                    f"Error loading image: {str(e)}",
                    self.styles['normal']
                )
                elements.append(error_text)

        elements.append(Spacer(1, 0.2 * inch))

        # Analysis Results
        prediction = report_data.get('prediction', {})

        results_heading = Paragraph("Analysis Results", self.styles['heading'])
        elements.append(results_heading)

        display_name = prediction.get('display_name', 'N/A')
        confidence = prediction.get('confidence', 0)
        severity = prediction.get('severity', 'N/A')

        confidence_pct = f"{confidence * 100:.1f}%"

        results_text = Paragraph(
            f"<b>Detected Condition:</b> {display_name}<br/>"
            f"<b>Confidence:</b> {confidence_pct}<br/>"
            f"<b>Severity:</b> {severity.capitalize()}",
            self.styles['normal']
        )
        elements.append(results_text)
        elements.append(Spacer(1, 0.2 * inch))

        # Confidence Breakdown Table
        confidence_heading = Paragraph("Confidence Breakdown", self.styles['heading'])
        elements.append(confidence_heading)

        all_probabilities = prediction.get('all_probabilities', [])
        class_names = prediction.get('class_names', [])

        if all_probabilities and class_names:
            # Create table data
            table_data = [['Condition', 'Confidence']]
            for class_name, prob in zip(class_names, all_probabilities):
                prob_pct = f"{prob * 100:.1f}%"
                table_data.append([class_name.capitalize(), prob_pct])

            # Create table
            table = Table(table_data, colWidths=[4*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            elements.append(table)
            elements.append(Spacer(1, 0.2 * inch))

        # Description
        description = prediction.get('description', '')
        if description:
            description_heading = Paragraph("Description", self.styles['heading'])
            elements.append(description_heading)

            description_text = Paragraph(description, self.styles['normal'])
            elements.append(description_text)
            elements.append(Spacer(1, 0.2 * inch))

        # Notes (if any)
        notes = report_data.get('notes')
        if notes:
            notes_heading = Paragraph("Clinical Notes", self.styles['heading'])
            elements.append(notes_heading)

            notes_text = Paragraph(notes, self.styles['normal'])
            elements.append(notes_text)
            elements.append(Spacer(1, 0.2 * inch))

        # Disclaimer
        disclaimer_text = (
            "<b>DISCLAIMER:</b> This report is generated by an AI-powered system "
            "and should not be used as the sole basis for medical diagnosis. "
            "Please consult with a qualified healthcare professional for proper "
            "diagnosis and treatment recommendations."
        )
        disclaimer = Paragraph(disclaimer_text, self.styles['disclaimer'])
        elements.append(disclaimer)

        # Build the PDF
        doc.build(elements)

        # Get the PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()

        return pdf_bytes
