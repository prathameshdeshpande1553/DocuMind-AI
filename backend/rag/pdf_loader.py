import fitz

def extract_text(pdf_path):

    doc = fitz.open(pdf_path)

    pages = []

    for page_number, page in enumerate(doc):

        text = page.get_text()

        pages.append({
            "text": text,
            "page": page_number + 1
        })

    return pages

