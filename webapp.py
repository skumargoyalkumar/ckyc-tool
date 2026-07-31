import streamlit as st
import fitz  # PyMuPDF
import io
import zipfile
from PIL import Image

# --- Website ka Design aur Layout ---
st.set_page_config(page_title="CKYC Pro Tool", layout="wide")
st.title("✂️ CKYC Smart Extractor - Pro Version")
st.write("Ek sath multiple PDFs upload karein, aur sab kuch ek ZIP file mein download karein!")

# --- 1. Multiple Files Upload Karna ---
uploaded_files = st.file_uploader("Apni CKYC PDFs yahan select karein (Aap ek sath 50-100 files select kar sakte hain)", type="pdf", accept_multiple_files=True)

if uploaded_files:
    st.success(f"✅ {len(uploaded_files)} PDFs successfully upload ho gayin!")
    st.markdown("---")
    
    # --- 2. Pehli File Se Setting Karna (Sliders) ---
    st.subheader("🛠️ Step 1: Pehli file par Photo aur Sign ki jagah set karein")
    st.write("Niche diye gaye Sliders (Buttons) ko khiskakar Photo aur Sign ke box ko set karein. (Yeh setting saari PDFs par apply hogi)")
    
    # Pehli PDF ko padhna
    first_file = uploaded_files[0]
    first_file.seek(0)
    doc = fitz.open(stream=first_file.read(), filetype="pdf")
    page1 = doc[0]
    pix1 = page1.get_pixmap(dpi=150)
    img1 = Image.frombytes("RGB", [pix1.width, pix1.height], pix1.samples)
    
    # Screen ko 3 hisson mein baatna
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.image(img1, caption="Aapka Form (Pehli File)", use_container_width=True)
        
    with col2:
        st.markdown("### 📸 Photo Crop Settings")
        p_x = st.slider("Photo: X (Left-Right)", 0, img1.width, int(img1.width * 0.72))
        p_y = st.slider("Photo: Y (Up-Down)", 0, img1.height, int(img1.height * 0.05))
        p_w = st.slider("Photo: Width (Chaudai)", 50, 600, 220)
        p_h = st.slider("Photo: Height (Lambaai)", 50, 600, 280)
        
        # Live Preview Photo
        photo_preview = img1.crop((p_x, p_y, p_x + p_w, p_y + p_h))
        st.image(photo_preview, caption="Live Photo Preview", use_container_width=True)

    with col3:
        st.markdown("### ✍️ Sign Crop Settings")
        s_x = st.slider("Sign: X (Left-Right)", 0, img1.width, int(img1.width * 0.65))
        s_y = st.slider("Sign: Y (Up-Down)", 0, img1.height, int(img1.height * 0.85))
        s_w = st.slider("Sign: Width (Chaudai)", 50, 800, 300)
        s_h = st.slider("Sign: Height (Lambaai)", 50, 600, 100)
        
        # Live Preview Sign
        sign_preview = img1.crop((s_x, s_y, s_x + s_w, s_y + s_h))
        st.image(sign_preview, caption="Live Sign Preview", use_container_width=True)

    st.markdown("---")
    
    # --- 3. Sabhi Files Process Karna aur ZIP Banana ---
    st.subheader("🚀 Step 2: Sabhi Files Process Karein")
    
    if st.button("Start Processing All PDFs"):
        with st.spinner('Sabhi files process ho rahi hain, kripya wait karein...'):
            # ZIP File Memory me banana
            zip_buffer = io.BytesIO()
            
            with zipfile.ZipFile(zip_buffer, "w") as zip_file:
                for file in uploaded_files:
                    file.seek(0)
                    pdf_doc = fitz.open(stream=file.read(), filetype="pdf")
                    cust_id = file.name.replace(".pdf", "").replace(".PDF", "")
                    
                    # 1. Aadhaar (Page 2) Extract Karna
                    if len(pdf_doc) >= 2:
                        page2 = pdf_doc[1]
                        pix2 = page2.get_pixmap(dpi=200) # High Quality Aadhaar
                        img2 = Image.frombytes("RGB", [pix2.width, pix2.height], pix2.samples)
                        
                        img2_byte = io.BytesIO()
                        img2.save(img2_byte, format='JPEG')
                        zip_file.writestr(f"{cust_id}_adhar.jpg", img2_byte.getvalue())
                    
                    # 2. Form (Page 1) se Photo aur Sign nikalna
                    page1_proc = pdf_doc[0]
                    pix1_proc = page1_proc.get_pixmap(dpi=150)
                    img1_proc = Image.frombytes("RGB", [pix1_proc.width, pix1_proc.height], pix1_proc.samples)
                    
                    # Photo Save
                    p_crop = img1_proc.crop((p_x, p_y, p_x + p_w, p_y + p_h))
                    p_byte = io.BytesIO()
                    p_crop.save(p_byte, format='JPEG')
                    zip_file.writestr(f"{cust_id}_photo.jpg", p_byte.getvalue())
                    
                    # Sign Save
                    s_crop = img1_proc.crop((s_x, s_y, s_x + s_w, s_y + s_h))
                    s_byte = io.BytesIO()
                    s_crop.save(s_byte, format='JPEG')
                    zip_file.writestr(f"{cust_id}_sign.jpg", s_byte.getvalue())
                    
            st.success("🎉 MUBARAK HO! Aapka saara data taiyar hai.")
            
            # --- 4. ZIP Download Button ---
            st.download_button(
                label="📥 DOWNLOAD ZIP FILE (Click Here)",
                data=zip_buffer.getvalue(),
                file_name="CKYC_All_Data.zip",
                mime="application/zip"
            )