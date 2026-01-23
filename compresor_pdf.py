import streamlit as st
import fitz  # PyMuPDF
import io
from PIL import Image
import os

# ============================================
# 1. COMPRESIÓN LEVE (mantiene TODO)
# ============================================
def compresion_leve(input_pdf_bytes):
    """
    Compresión LEVE: Mantiene texto seleccionable, enlaces, calidad
    Reducción: 20-40% para PDFs con imágenes
    """
    try:
        doc = fitz.open(stream=input_pdf_bytes, filetype="pdf")
        
        # Configuración para máxima compatibilidad
        output_buffer = io.BytesIO()
        doc.save(
            output_buffer,
            garbage=4,           # Elimina objetos no usados
            deflate=True,        # Comprime streams
            deflate_images=True, # Comprime imágenes (ligeramente)
            deflate_fonts=True,  # Comprime fuentes
            clean=True,          # Limpia estructura
            pretty=False,        # Sin formato bonito
            # linear=True,       # ⚠️ REMOVIDO - ya no soportado
            expand=False         # No expande
        )
        
        pdf_comprimido = output_buffer.getvalue()
        doc.close()
        
        return pdf_comprimido
        
    except Exception as e:
        st.error(f"Error en compresión leve: {str(e)[:100]}")
        return input_pdf_bytes

# ============================================
# 2. COMPRESIÓN MEDIA (texto seleccionable, imágenes comprimidas)
# ============================================
def compresion_media(input_pdf_bytes, calidad_imagenes=40):
    """
    Compresión MEDIA: Texto seleccionable, imágenes muy comprimidas
    Reducción: 40-60% para PDFs con imágenes
    ENLACES: Pueden perderse
    """
    try:
        # Abrir PDF original
        doc = fitz.open(stream=input_pdf_bytes, filetype="pdf")
        
        # Crear nuevo PDF para reconstruir
        doc_nuevo = fitz.open()
        
        # Procesar cada página
        for page_num in range(len(doc)):
            pagina_original = doc[page_num]
            
            # Obtener texto y posición para intentar preservarlo
            texto_dict = pagina_original.get_text("dict")
            
            # Crear nueva página con mismas dimensiones
            nueva_pagina = doc_nuevo.new_page(
                width=pagina_original.rect.width,
                height=pagina_original.rect.height
            )
            
            # Procesar imágenes de esta página
            imagenes = pagina_original.get_images(full=True)
            
            if imagenes:
                # Si hay imágenes, convertirlas a baja calidad
                for img_info in imagenes:
                    xref = img_info[0]
                    base_image = doc.extract_image(xref)
                    
                    if base_image:
                        # Comprimir imagen
                        img_pil = Image.open(io.BytesIO(base_image["image"]))
                        
                        # Guardar con baja calidad
                        img_buffer = io.BytesIO()
                        img_pil.save(img_buffer, format='JPEG', 
                                   quality=calidad_imagenes, optimize=True)
                        
                        # Insertar en posición aproximada
                        # (En producción necesitarías extraer posición exacta)
                        nueva_pagina.insert_image(
                            fitz.Rect(0, 0, img_pil.width, img_pil.height),
                            stream=img_buffer.getvalue()
                        )
            
            # Intentar preservar texto (simplificado)
            for block in texto_dict.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            try:
                                nueva_pagina.insert_text(
                                    fitz.Point(span["origin"][0], span["origin"][1]),
                                    span["text"],
                                    fontsize=span["size"],
                                    fontname=span["font"]
                                )
                            except:
                                pass  # Si falla, continuamos
        
        # Compresión final
        output_buffer = io.BytesIO()
        doc_nuevo.save(
            output_buffer,
            garbage=4,
            deflate=True,
            clean=True
        )
        
        pdf_comprimido = output_buffer.getvalue()
        
        doc.close()
        doc_nuevo.close()
        
        return pdf_comprimido
        
    except Exception as e:
        st.error(f"Error en compresión media: {str(e)[:100]}")
        return input_pdf_bytes

# ============================================
# 3. COMPRESIÓN EXTREMA (solo imágenes)
# ============================================
def compresion_extrema(input_pdf_bytes, dpi=100, calidad_jpeg=20):
    """
    Compresión EXTREMA: Convierte todo a imágenes JPEG de baja calidad
    Reducción: 70-90% para PDFs con imágenes
    Texto: NO seleccionable
    Enlaces: NO funcionan
    """
    try:
        doc = fitz.open(stream=input_pdf_bytes, filetype="pdf")
        doc_nuevo = fitz.open()
        
        for page_num in range(len(doc)):
            pagina = doc[page_num]
            
            # Convertir página a imagen con BAJA resolución
            escala = dpi / 72  # Convertir DPI a escala
            matriz = fitz.Matrix(escala, escala)
            
            pix = pagina.get_pixmap(matrix=matriz, alpha=False)
            
            # Comprimir al MÁXIMO
            img_bytes = pix.tobytes("jpeg", calidad_jpeg)
            
            # Crear nueva página con la imagen
            nueva_pagina = doc_nuevo.new_page(width=pix.width, height=pix.height)
            nueva_pagina.insert_image(nueva_pagina.rect, stream=img_bytes)
        
        # Guardar
        output_buffer = io.BytesIO()
        doc_nuevo.save(output_buffer, garbage=4, deflate=True)
        pdf_comprimido = output_buffer.getvalue()
        
        doc.close()
        doc_nuevo.close()
        
        return pdf_comprimido
        
    except Exception as e:
        st.error(f"Error en compresión extrema: {str(e)[:100]}")
        return input_pdf_bytes

# ============================================
# INTERFAZ COMPLETA Y SENCILLA
# ============================================
def compresor_pdf():
    """
    Interfaz COMPLETA y SENCILLA para comprimir PDFs
    """
    
    st.title("📦 Compresor de PDF")
    
    # Explicación rápida
    with st.expander("ℹ️ ¿Cómo elegir?", expanded=True):
        st.markdown("""
        **🎯 ELIGE SEGÚN TUS NECESIDADES:**
        
        | Opción | Mantiene | Reducción | Para... |
        |--------|----------|-----------|---------|
        | **✅ Calidad Completa** | Texto, enlaces, calidad | 20-40% | Documentos importantes |
        | **⚡ Compresión Media** | Texto seleccionable | 40-60% | Archivar, compartir |
        | **🔥 Máxima Compresión** | Solo visualización | 70-90% | Email, WhatsApp, móvil |
        """)
    
    # Paso 1: Subir PDF
    st.subheader("1. Sube tu PDF")
    uploaded_file = st.file_uploader(
        "Haz clic aquí o arrastra el archivo",
        type=["pdf"],
        help="Tamaño máximo recomendado: 200MB"
    )
    
    if uploaded_file:
        # Información del archivo
        input_bytes = uploaded_file.getvalue()
        tamaño_mb = len(input_bytes) / (1024 * 1024)
        
        st.success(f"✅ **Archivo cargado:** {uploaded_file.name}")
        st.info(f"**Tamaño original:** {tamaño_mb:.1f} MB")
        
        # Paso 2: Seleccionar tipo de compresión
        st.subheader("2. Elige tipo de compresión")
        
        opcion = st.radio(
            "Selecciona una opción:",
            [
                "✅ **Calidad Completa** - Mantiene texto, enlaces, buena calidad (20-40% reducción)",
                "⚡ **Compresión Media** - Texto seleccionable, imágenes comprimidas (40-60% reducción)", 
                "🔥 **Máxima Compresión** - Solo para ver/compartir (70-90% reducción)"
            ],
            index=0
        )
        
        # Mostrar advertencia según opción
        if "Calidad Completa" in opcion:
            st.info("""
            **Esta opción mantendrá:**
            • ✅ Texto seleccionable y copiable
            • ✅ Enlaces funcionales (Ctrl+clic)
            • ✅ Buena calidad de imágenes
            • 📉 **Reducción esperada:** 20-40%
            """)
        elif "Compresión Media" in opcion:
            st.warning("""
            **Esta opción mantendrá:**
            • ✅ Texto seleccionable (puede haber errores)
            • ❌ Enlaces probablemente NO funcionarán
            • ⚠️ Calidad de imágenes reducida
            • 📉 **Reducción esperada:** 40-60%
            """)
        else:  # Máxima Compresión
            st.error("""
            **⚠️ ADVERTENCIA - Esta opción:**
            • ❌ Texto NO seleccionable (es imagen)
            • ❌ Enlaces NO funcionan
            • ⚠️ Baja calidad (solo para ver en pantalla)
            • 📉 **Reducción esperada:** 70-90%
            """)
        
        # Paso 3: Botón de compresión
        st.subheader("3. Comprimir PDF")
        
        if st.button("🚀 EJECUTAR COMPRESIÓN", type="primary", use_container_width=True):
            with st.spinner("Comprimiendo PDF..."):
                # Aplicar compresión según opción
                if "Calidad Completa" in opcion:
                    output_bytes = compresion_leve(input_bytes)
                    tipo = "calidad_completa"
                elif "Compresión Media" in opcion:
                    output_bytes = compresion_media(input_bytes)
                    tipo = "compresion_media"
                else:
                    output_bytes = compresion_extrema(input_bytes)
                    tipo = "maxima_compresion"
                
                # Calcular resultados
                tamaño_final_mb = len(output_bytes) / (1024 * 1024)
                reduccion = 100 * (1 - len(output_bytes) / len(input_bytes))
                
                # Mostrar resultados
                st.success(f"✅ **¡PDF comprimido!** Reducción del {reduccion:.1f}%")
                
                # Métricas
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Tamaño original", f"{tamaño_mb:.1f} MB")
                with col2:
                    st.metric("Tamaño final", f"{tamaño_final_mb:.1f} MB")
                with col3:
                    color = "inverse" if reduccion > 0 else "normal"
                    st.metric("Reducción", f"{reduccion:.1f}%", delta_color=color)
                
                # Barra visual
                if reduccion > 0:
                    progreso = min(reduccion / 100, 1.0)
                    st.progress(progreso)
                    st.caption(f"Reducción del {reduccion:.1f}% lograda")
                
                # Interpretación
                if "Máxima" in opcion and reduccion > 70:
                    st.balloons()
                    st.success(f"🎉 **¡Excelente!** Reducción del {reduccion:.1f}%")
                elif reduccion < 10:
                    st.warning("""
                    ⚠️ **Reducción mínima.** Esto puede deberse a:
                    • El PDF ya estaba optimizado
                    • Es principalmente texto (no imágenes)
                    • Prueba con otra opción de compresión
                    """)
                
                # Paso 4: Descargar
                st.subheader("4. Descargar resultado")
                
                # Nombre del archivo
                nombre_base = os.path.splitext(uploaded_file.name)[0]
                if "Calidad Completa" in opcion:
                    sufijo = "_calidad_completa.pdf"
                elif "Compresión Media" in opcion:
                    sufijo = "_comprimido_medio.pdf"
                else:
                    sufijo = "_maxima_compresion.pdf"
                
                nombre_descarga = nombre_base + sufijo
                
                st.download_button(
                    f"📥 DESCARGAR '{nombre_descarga}' ({tamaño_final_mb:.1f} MB)",
                    output_bytes,
                    nombre_descarga,
                    "application/pdf",
                    use_container_width=True,
                    type="secondary"
                )
                
                # Advertencias finales
                if "Máxima" in opcion:
                    st.warning("""
                    **⚠️ RECUERDA:** Este PDF ahora es una IMAGEN.
                    • El texto NO es seleccionable/copiable
                    • NO se puede buscar dentro del documento
                    • Los enlaces NO funcionan
                    • Ideal solo para ver en pantalla o compartir
                    """)
    
    else:
        # Instrucciones iniciales
        st.info("""
        **📝 Para comenzar:**
        1. Sube tu archivo PDF usando el área de arriba
        2. Elige el tipo de compresión según tus necesidades
        3. Haz clic en "EJECUTAR COMPRESIÓN"
        4. Descarga el resultado
        
        **💡 Consejo:** Para PDFs grandes (>10MB) con muchas imágenes, 
        la "Máxima Compresión" puede reducir el tamaño en un 70-90%.
        """)

# ============================================
# PARA USAR DIRECTAMENTE
# ============================================
if __name__ == "__main__":
    compresor_pdf()