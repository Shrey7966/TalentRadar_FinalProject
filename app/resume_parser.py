from PyPDF2 import PdfReader

def extract_resume_text(file_path):
    """Extract text from PDF resume"""
    try:
        with open(file_path, 'rb') as f:
            pdf = PdfReader(f)
            text = ""
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        return text.strip()
    except Exception as e:
        print(f"Error: {e}")
        return ""