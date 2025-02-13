import os
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from PyPDF2 import PdfReader, PdfWriter
from io import BytesIO

def generate_certificate(user, quiz_attempt):
    """
    Generate a certificate for a user who completed the course.
    Uses the base certificate template and overlays the user's name.
    """
    # Get the base certificate template
    base_template = os.path.join(settings.MEDIA_ROOT, 'certificates/base_certificate.pdf')
    
    # Create a unique filename for the user's certificate
    filename = f"certificate_{user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    output_path = os.path.join(settings.MEDIA_ROOT, 'certificates', filename)
    
    # Create a new PDF with the user's name
    packet = BytesIO()
    can = canvas.Canvas(packet)
    
    # Add user's name - adjust coordinates as needed for your certificate template
    can.setFont("Helvetica-Bold", 24)
    # Position text in the middle of the page - adjust x,y coordinates as needed
    can.drawString(4*inch, 5*inch, user.get_full_name())
    can.save()
    
    # Move to the beginning of the BytesIO buffer
    packet.seek(0)
    
    # Create a new PDF with Reportlab
    new_pdf = PdfReader(packet)
    # Read the existing PDF
    existing_pdf = PdfReader(open(base_template, "rb"))
    output = PdfWriter()
    
    # Add the existing PDF's page
    page = existing_pdf.pages[0]
    # Merge the new pdf with the existing page
    page.merge_page(new_pdf.pages[0])
    output.add_page(page)
    
    # Write the merged PDF to a file
    with open(output_path, "wb") as output_file:
        output.write(output_file)
    
    # Return the relative path from MEDIA_ROOT
    return os.path.relpath(output_path, settings.MEDIA_ROOT)

def send_completion_email(user, certificate_url):
    """
    Send a congratulatory email to the user upon course completion.
    """
    subject = 'Congratulations on Completing Your Real Estate Course!'
    message = f"""
    Dear {user.get_full_name()},

    Congratulations on successfully completing the Real Estate Course from Blue Sky Online Real Estate School!

    You can download your certificate at: {certificate_url}

    Thank you for choosing Blue Sky Online Real Estate School for your education needs.

    Best regards,
    Blue Sky Online Real Estate School Team
    """
    
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
