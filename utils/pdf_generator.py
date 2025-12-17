"""
PDF Generator for Sanction Letters
Generates professional loan sanction letters
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime, timedelta
from typing import Dict
import os


class SanctionLetterGenerator:
    """
    Generates professional PDF sanction letters for approved loans
    """
    
    def __init__(self, output_dir: str = "sanction_letters"):
        """
        Initialize the PDF generator
        
        Args:
            output_dir: Directory to save generated PDFs
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_sanction_letter(
        self,
        customer_data: Dict,
        loan_data: Dict,
        offer_id: int
    ) -> str:
        """
        Generate a sanction letter PDF
        
        Args:
            customer_data: Customer information
            loan_data: Loan offer details
            offer_id: Offer ID
        
        Returns:
            File path of generated PDF
        """
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"sanction_letter_{offer_id}_{timestamp}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#283593'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=TA_LEFT
        )
        
        # Header
        story.append(Paragraph("TATA CAPITAL LIMITED", title_style))
        story.append(Paragraph("Personal Loan Sanction Letter", heading_style))
        story.append(Spacer(1, 0.3 * inch))
        
        # Letter details
        letter_date = datetime.now().strftime("%B %d, %Y")
        validity_date = (datetime.now() + timedelta(days=30)).strftime("%B %d, %Y")
        
        story.append(Paragraph(f"<b>Date:</b> {letter_date}", normal_style))
        story.append(Paragraph(f"<b>Sanction Letter No:</b> SL-{offer_id}-{datetime.now().year}", normal_style))
        story.append(Spacer(1, 0.2 * inch))
        
        # Customer details
        story.append(Paragraph("<b>To,</b>", normal_style))
        story.append(Paragraph(f"{customer_data.get('name', 'Customer')}", normal_style))
        story.append(Paragraph(f"{customer_data.get('address', 'Address')}", normal_style))
        story.append(Spacer(1, 0.3 * inch))
        
        # Greeting
        story.append(Paragraph(f"Dear {customer_data.get('name', 'Customer')},", normal_style))
        story.append(Spacer(1, 0.1 * inch))
        
        # Main content
        approval_text = f"""
        We are pleased to inform you that your application for a <b>Personal Loan</b> has been 
        <b>approved</b> subject to the terms and conditions mentioned below. This sanction is 
        valid until <b>{validity_date}</b>.
        """
        story.append(Paragraph(approval_text, normal_style))
        story.append(Spacer(1, 0.2 * inch))
        
        # Loan details table
        story.append(Paragraph("<b>Loan Details:</b>", heading_style))
        
        loan_details_data = [
            ["Loan Amount", f"₹{loan_data.get('offered_amount', 0):,}"],
            ["Interest Rate", f"{loan_data.get('interest_rate', 0)}% per annum"],
            ["Loan Tenure", f"{loan_data.get('tenure_months', 0)} months"],
            ["Monthly EMI", f"₹{loan_data.get('emi_amount', 0):,}"],
            ["Processing Fee", "₹1,000 + GST"],
            ["Sanction Validity", validity_date],
        ]
        
        loan_table = Table(loan_details_data, colWidths=[3 * inch, 3 * inch])
        loan_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        story.append(loan_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Terms and conditions
        story.append(Paragraph("<b>Terms & Conditions:</b>", heading_style))
        
        terms = [
            "This sanction is subject to verification of documents submitted.",
            "The loan will be disbursed only after completion of all documentation.",
            "Prepayment charges: 2% of outstanding principal (if prepaid before 12 months).",
            "Late payment charges: 2% per month on overdue EMI amount.",
            "The company reserves the right to cancel this sanction if any information is found to be incorrect.",
            "This is a system-generated letter and does not require a signature."
        ]
        
        for i, term in enumerate(terms, 1):
            story.append(Paragraph(f"{i}. {term}", normal_style))
        
        story.append(Spacer(1, 0.3 * inch))
        
        # Closing
        closing_text = """
        We look forward to serving you. For any queries, please contact our customer service 
        at 1800-123-4567 or email us at support@tatacapital.com.
        """
        story.append(Paragraph(closing_text, normal_style))
        story.append(Spacer(1, 0.2 * inch))
        
        story.append(Paragraph("<b>Yours sincerely,</b>", normal_style))
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph("<b>Tata Capital Limited</b>", normal_style))
        story.append(Paragraph("Loan Approval Team", normal_style))
        
        # Footer
        story.append(Spacer(1, 0.5 * inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        )
        story.append(Paragraph(
            "This is a computer-generated document. No signature is required.",
            footer_style
        ))
        
        # Build PDF
        doc.build(story)
        
        return filepath


if __name__ == "__main__":
    # Test the PDF generator
    generator = SanctionLetterGenerator()
    
    test_customer = {
        "name": "John Doe",
        "address": "123 Main Street, Andheri West, Mumbai, Maharashtra 400058"
    }
    
    test_loan = {
        "offered_amount": 200000,
        "interest_rate": 10.5,
        "tenure_months": 24,
        "emi_amount": 9247
    }
    
    filepath = generator.generate_sanction_letter(test_customer, test_loan, 1001)
    print(f"✅ Sanction letter generated: {filepath}")
