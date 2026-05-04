"""
Test script to create a sample certificate for testing
"""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
import os

def create_test_certificate():
    """Create a sample certificate for testing"""
    c = canvas.Canvas("test_certificate.pdf", pagesize=letter)
    
    # Certificate border
    c.rect(50, 650, 500, 150, outline=1)
    
    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString("CERTIFICATE OF COMPLETION", 400, 750)
    
    # Recipient name
    c.setFont("Helvetica", 18)
    c.drawCentredString("This is to certify that", 400, 700)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString("GUTHI VIGNESHBABU", 400, 670)
    
    # Course details
    c.setFont("Helvetica", 14)
    c.drawCentredString("has successfully completed the", 400, 630)
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString("AI Career Guidance Program", 400, 600)
    
    # Date
    c.setFont("Helvetica", 12)
    c.drawCentredString("on this 15th day of February, 2025", 400, 550)
    
    # Signature line
    c.line(200, 480, 400, 480)
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(420, 460, "Authorized Signature")
    
    # Fake seal/stamp
    c.circle(400, 400, 30, outline=1, fill=0)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString("OFFICIAL SEAL", 400, 400)
    
    c.save()
    print("Test certificate created: test_certificate.pdf")
    return os.path.abspath("test_certificate.pdf")

if __name__ == "__main__":
    create_test_certificate()
