import streamlit as st 
from ironpdf import PdfDocument

def compresor_pdf():
    uploaded_file = st.file_uploader("Elige un archivo PDF", type="pdf")

    if uploaded_file is not None:
        #with open("temp.pdf", "wb") as f:
            #f.write(uploaded_file.getbuffer())

        pdf = PdfDocument(uploaded_file)
        pdf.CompressImages(60)  # Adjust quality as needed
        compressed_file_path = "compressed.pdf"
        pdf.SaveAs(compressed_file_path)

        with open(compressed_file_path, "rb") as f:
            st.download_button(
                label="Descargar PDF Comprimido",
                data=f,
                file_name="compressed.pdf",
                mime="application/pdf"
            )


    # 2. Load your PDF
    #pdf = PdfDocument("your-file.pdf")
    # 3. Compress images (quality: 1-100)
    #pdf.CompressImages(60)
    # 4. Save compressed PDF
    #pdf.SaveAs("compressed.pdf")
    # 5. Adjust quality parameter to balance size vs quality