import pdfplumber
import fitz  # PyMuPDF
import os
import glob
import re
import numpy as np
try:
    import easyocr
except ImportError:
    easyocr = None

# Initialize easyocr reader lazily so we only load it when a scanned PDF is encountered
reader = None

def extract_transactions_from_pdf(pdf_path):
    global reader
    txt_path = os.path.splitext(pdf_path)[0] + '.txt'
    
    # Regex to match dates like 12/31, 31 Jan, etc. at the start of a line
    date_pattern = re.compile(r'^\s*(?:\d{1,2}/\d{1,2}(?:/\d{2,4})?|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)\b', re.IGNORECASE)
    
    transactions_found = 0
    with open(txt_path, 'w', encoding='utf-8') as f:
        # First pass: try pdfplumber text extraction
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text(layout=True)
                lines_extracted_on_page = 0
                if text:
                    for line in text.split('\n'):
                        if date_pattern.search(line):
                            f.write(line.rstrip() + '\n')
                            transactions_found += 1
                            lines_extracted_on_page += 1
                
                # Second pass: If no textual transactions found on page, attempt OCR
                if lines_extracted_on_page == 0:
                    if easyocr is None:
                        f.write(f"# Skipping OCR on page {page_num + 1} because easyocr is not installed.\n")
                        continue
                        
                    if reader is None:
                        print("Initializing OCR model for scanned pages... (This may take a moment)")
                        reader = easyocr.Reader(['en'], gpu=False)
                    
                    try:
                        doc = fitz.open(pdf_path)
                        fitz_page = doc[page_num]
                        pix = fitz_page.get_pixmap(dpi=150) # render to image
                        
                        img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                        # Remove alpha channel if present
                        if pix.n == 4:
                            img_np = img_np[:, :, :3]
                            
                        # readtext with paragraph=True groups text on the same line
                        ocr_result = reader.readtext(img_np, paragraph=True)
                        for bbox, text_block in ocr_result:
                            for line in text_block.split('\n'):
                                if date_pattern.search(line):
                                    f.write(line.rstrip() + ' (Extracted via OCR)\n')
                                    transactions_found += 1
                        doc.close()
                    except Exception as e:
                        f.write(f"# Error doing OCR on page {page_num + 1}: {e}\n")

        if transactions_found == 0:
            f.write("No transactions found in this PDF (Even after OCR attempt).\n")

if __name__ == '__main__':
    pdf_files = glob.glob('*.pdf')
    for pdf_file in pdf_files:
        print(f"Processing {pdf_file}...")
        try:
            extract_transactions_from_pdf(pdf_file)
            print(f"Saved transactions to {os.path.splitext(pdf_file)[0]}.txt")
        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")
