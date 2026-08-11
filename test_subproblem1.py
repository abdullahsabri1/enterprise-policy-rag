import sys
import os
from app.core.pdf_parser import PolicyPDFParser

def test_pdf_parser():
    # Grab target pdf from command line or default to sample.pdf in root
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: Could not find '{pdf_path}' in the current directory.")
        print("Tip: Drop a sample PDF here or pass the path as an argument: python test_subproblem1.py your_file.pdf")
        return

    print(f"\nRunning Subproblem 1 validation on: {pdf_path}")
    
    parser = PolicyPDFParser(pdf_path)
    try:
        pages = parser.parse_pdf()
    except Exception as e:
        print(f"Error: Parser failed with exception: {e}")
        return

    print(f"Success! Processed {len(pages)} pages total.\n")
    
    # Quick tally of table-dense pages
    table_pages = [p for p in pages if p['has_tables']]
    print(f"Table Extraction Report:")
    print(f"   - Total pages parsed: {len(pages)}")
    print(f"   - Pages with structured tables: {len(table_pages)}\n")

    # Show a preview of the first page to verify normalization and Markdown table layout
    if pages:
        first_page = pages[0]
        print(f"--- Page {first_page['page_number']} Preview (Has Tables: {first_page['has_tables']}) ---")
        print(first_page['content'][:500])
        print("\n" + "~" * 60 + "\n")

    print("Subproblem 1 check finished cleanly. Ready for Subproblem 2!")

if __name__ == "__main__":
    test_pdf_parser()