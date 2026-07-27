"""
Script to generate a sample complaint PDF for testing.
Run this to create a test document.
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

# Install reportlab if needed: pip install reportlab


def create_sample_pdf(output_path: str = "sample_complaint.pdf"):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "CUSTOMER COMPLAINT REPORT")
    
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 70, "Ref: CC-2026-0847")
    c.drawString(50, height - 85, "Date: July 15, 2026")
    
    # Complaint details
    y = height - 120
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "1. ORIGIN & CUSTOMER DETAILS")
    
    c.setFont("Helvetica", 10)
    details = [
        "Complaint Source: Email from Distributor",
        "Customer Name: MedGlobal Distributors Pvt Ltd",
        "",
        "2. PRODUCT & BATCH IDENTIFICATION",
        "Product Name: Metformin Hydrochloride API",
        "Product Strength/Grade: IP/BP",
        "Batch/Lot Number: MFH260712A",
        "Manufacturing Date: 2026-03-15",
        "Expiry Date: 2028-03-14",
        "Quantity Affected: 50 kg (2 HDP drums)",
        "",
        "3. COMPLAINT DETAILS",
        "Complaint Type: Foreign particle contamination",
        "Complaint Date: 2026-07-14",
        "Detailed Description: During routine incoming QC inspection, black particulate matter was observed",
        "in two HDP drums of Metformin Hydrochloride API batch MFH260712A. The particles appear to be",
        "embedded in the crystalline powder. Total quantity affected: 50 kg. The material is currently",
        "quarantined in warehouse location W-42. Customer requests immediate replacement and CoA review.",
    ]
    
    for line in details:
        c.drawString(50, y, line)
        y -= 15
    
    c.save()
    print(f"✅ Sample PDF created: {os.path.abspath(output_path)}")


if __name__ == "__main__":
    create_sample_pdf()