import streamlit as st
from compresor_pdf import compresor_pdf

t1, t2, t3, t4, t5 = st.tabs([
    "Compresor de PDF",
    "Compresor de Imágenes",
    "Compresor de Audio",
    "Compresor de Video",
    "Compresor de Archivos [ZIP, RAR, 7Z]"
])

with t1:
    st.subheader("Compresor de PDF")
    compresor_pdf()

with t2:
    st.subheader("Compresor de Imágenes")

with t3:
    st.subheader("Compresor de Audio")

with t4:
    st.subheader("Compresor de Video")

with t5:
    st.subheader("Compresor de Archivos [ZIP, RAR, 7Z]")
    