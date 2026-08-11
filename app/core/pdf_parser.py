import pymupdf
import unicodedata
import re
from typing import List, Dict, Any

class TextNormalizer:
    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Applies Unicode normalization (NFKC) and cleans excess whitespace
        while preserving line breaks and structural punctuation.
        """
        if not text:
            return ""
        # Harmonize Unicode characters (e.g., ligatures "ﬁ" -> "fi")
        text = unicodedata.normalize("NFKC", text)
        # Normalize carriage returns and tabs
        text = re.sub(r'[\r\t\f]+', ' ', text)
        # Collapse multiple spaces into a single space
        text = re.sub(r' +', ' ', text)
        return text.strip()

class PolicyPDFParser:
    """
    Extracts text and tabular data from dense PDF policy manuals,
    preserving page numbers and converting embedded tables into Markdown format.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path

    def parse_pdf(self) -> List[Dict[str, Any]]:
        """
        Parses the PDF document page-by-page.
        Returns a list of page dictionaries containing page numbers, full content,
        and table metadata flags.
        """
        doc = pymupdf.open(self.file_path)
        parsed_pages = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # 1. Extract raw text safely (handle None or empty strings)
            raw_text = page.get_text("text") or ""
            clean_text = TextNormalizer.normalize_text(raw_text)

            # 2. Find and extract tables on this page
            tables_md = []
            try:
                tabs = page.find_tables()
                if tabs and tabs.tables:
                    for table in tabs.tables:
                        md_table = table.to_markdown()
                        if md_table:
                            tables_md.append(md_table)
            except Exception:
                # Fallback if table detection encounters weird layout graphics
                pass

            # 3. Safely assemble the page payload
            full_page_content = clean_text
            if tables_md:
                tables_combined = "\n\n".join(tables_md)
                if full_page_content:
                    full_page_content += "\n\n### Extracted Policy Tables:\n" + tables_combined
                else:
                    full_page_content = "### Extracted Policy Tables:\n" + tables_combined

            parsed_pages.append({
                "page_number": page_num + 1,
                "content": full_page_content,
                "has_tables": len(tables_md) > 0
            })

        doc.close()
        return parsed_pages