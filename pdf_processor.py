import fitz  # PyMuPDF
import pdfplumber
import os

class PDFProcessor:
    def __init__(self):
        pass

    def extract_text(self, pdf_path: str, strategy: str = "fast") -> str:
        """
        Extracts text from a PDF.
        Strategy 'fast' uses PyMuPDF (fitz).
        Strategy 'layout' uses pdfplumber (slower, better for tables).
        """
        text = ""
        try:
            if strategy == "fast":
                doc = fitz.open(pdf_path)
                for page in doc:
                    text += page.get_text() + "\n"
                doc.close()
            elif strategy == "layout":
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        extracted = page.extract_text()
                        if extracted:
                           text += extracted + "\n"
        except Exception as e:
            return f"Error extracting PDF: {e}"
        
        return text

    def extract_images(self, pdf_path: str, output_dir: str) -> list[str]:
        """
        Extracts images from PDF and saves them to output_dir.
        Returns list of saved image paths.
        """
        saved_images = []
        try:
            doc = fitz.open(pdf_path)
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)

            for page_index, page in enumerate(doc):
                image_list = page.get_images()
                for image_index, img in enumerate(image_list):
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    image_filename = f"page{page_index+1}_img{image_index+1}.{image_ext}"
                    image_path = os.path.join(output_dir, image_filename)
                    
                    with open(image_path, "wb") as f:
                        f.write(image_bytes)
                    saved_images.append(image_path)
            doc.close()
        except Exception as e:
            print(f"Error extracting images: {e}")
            
        return saved_images

processor = PDFProcessor()
