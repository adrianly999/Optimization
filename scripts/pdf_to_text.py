from pypdf import PdfReader

def pdf_to_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        txt = page.extract_text()
        if txt:
            pages.append(txt)
    return "\n".join(pages)

if __name__ == "__main__":
    text = pdf_to_text("data/monetary20260128a1.pdf")
    with open("data/fomc.txt", "w", encoding="utf-8") as f:
        f.write(text)
    print("Saved: data/fomc.txt")
