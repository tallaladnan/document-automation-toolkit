import argparse
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableStructureV2Options
from docling.datamodel.base_models import InputFormat

def process_pdfs_for_tables(input_dir: str, output_dir: str):
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.is_dir():
        print(f"Error: Input directory '{input_dir}' does not exist.")
        return
        
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Configure pipeline options for table extraction
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_table_structure = True
    pipeline_options.table_structure_options = TableStructureV2Options(do_cell_matching=True)

    # Note: For scanned images, you can uncomment the next line to enable OCR
    # pipeline_options.do_ocr = True

    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)}
    )
    
    # Find all PDF files in the input directory
    pdf_files = list(input_path.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in '{input_dir}'.")
        return
        
    print(f"Found {len(pdf_files)} PDF(s) to process for tables.")
    
    for pdf_file in pdf_files:
        print(f"Converting: {pdf_file.name}...")
        try:
            # Perform conversion
            result = converter.convert(str(pdf_file))
            
            # Export each table to Excel
            tables = result.document.tables
            if not tables:
                print(f"  -> No tables found in {pdf_file.name}")
                continue
                
            for i, table in enumerate(tables):
                df = table.export_to_dataframe(doc=result.document)
                
                # Define the output excel file path
                output_file = output_path / f"{pdf_file.stem}_table_{i}.xlsx"
                
                df.to_excel(str(output_file), index=False)
                print(f"  -> Successfully saved table {i} to {output_file.name}")
                
        except Exception as e:
            print(f"  -> Error converting {pdf_file.name}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract tables from PDFs in a folder to Excel files using Docling.")
    parser.add_argument("input_dir", help="Path to the folder containing input PDFs")
    parser.add_argument("output_dir", help="Path to the folder to save Excel files")
    
    args = parser.parse_args()
    process_pdfs_for_tables(args.input_dir, args.output_dir)
