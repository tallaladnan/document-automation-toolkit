import argparse
from pathlib import Path
from docling.document_converter import DocumentConverter

def process_pdfs(input_dir: str, output_dir: str):
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.is_dir():
        print(f"Error: Input directory '{input_dir}' does not exist.")
        return
        
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize the converter
    converter = DocumentConverter()
    
    # Find all PDF files in the input directory
    pdf_files = list(input_path.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in '{input_dir}'.")
        return
        
    print(f"Found {len(pdf_files)} PDF(s) to convert.")
    
    for pdf_file in pdf_files:
        print(f"Converting: {pdf_file.name}...")
        try:
            # Perform conversion
            conversion_result = converter.convert(str(pdf_file))
            doc = conversion_result.document
            
            # Define the output text file path (.txt extension)
            output_file = output_path / f"{pdf_file.stem}.txt"
            
            # Export the document content as text/markdown
            text_content = doc.export_to_markdown()
            
            # Save the text
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(text_content)
                
            print(f"  -> Successfully saved to {output_file}")
        except Exception as e:
            print(f"  -> Error converting {pdf_file.name}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert PDFs in a folder to text documents using Docling.")
    parser.add_argument("input_dir", help="Path to the folder containing input PDFs")
    parser.add_argument("output_dir", help="Path to the folder to save text files")
    
    args = parser.parse_args()
    process_pdfs(args.input_dir, args.output_dir)
