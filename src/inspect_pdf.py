'''
1. Import pymupdf.
2. Open LegalDocAI_sample_mock_order.pdf.
3. Print the total number of pages.
4. Loop through every page.
5. Extract text using page.get_text().
6. Print the extracted character count.
7. Check how many embedded images are present using page.get_images().
'''
from numpy import dtype
from pathlib import Path
import pymupdf
#print(pymupdf.__version__)

pypdf=pymupdf.open("C://Users/sridh/Documents/phd/LegalDocAI/data/raw/LegalDocAI_sample_mock_order.pdf")

pages=pypdf.page_count
print("page count",pages)
pagedict={}
for i in range(pypdf.page_count):
    page=pypdf.load_page(i)
    text=page.get_text()
    print(type(text))
    print("character count",len(text))
    print("image count",len(page.get_images()))
    pagedict[i]={
        "pageno":i,
        "text":text,
        "charcount":len(text),
        "imagecount":len(page.get_images())
    }
for i in range(len(pagedict)):
    print(pagedict[i])



output_dir = Path("data/processed/rendered")
output_dir.mkdir(parents=True, exist_ok=True)

for i in range(pypdf.page_count):
    page = pypdf.load_page(i)

    img = page.get_pixmap(dpi=300)

    output_file = output_dir / f"page_{i+1:03d}.png"
    img.save(str(output_file))

    print("Image saved:", output_file)




