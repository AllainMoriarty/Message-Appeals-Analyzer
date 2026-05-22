import streamlit as st
import requests

st.set_page_config(page_title="Message Appeals Analyzer", layout="centered")

st.title("Message Appeals Analyzer")
st.markdown("Unggah file transcript (`.srt` atau `.json`) untuk dianalisis dan diklasifikasikan berdasar kategori Message Appeals.")

with st.form("analyzer_form"):
    creator_name = st.text_input("Nama Kreator / Channel", placeholder="e.g., Leon Hartono")
    video_title = st.text_input("Judul Video", placeholder="e.g., Belajar Investasi 2024")
    uploaded_file = st.file_uploader("Upload Transkrip", type=["srt", "json"])
    
    submitted = st.form_submit_button("Analyze")

if submitted:
    if not creator_name or not video_title or not uploaded_file:
        st.error("Semua field (Nama, Judul, File) wajib diisi!")
    else:
        with st.spinner("Sedang memproses... Harap tunggu, ini mungkin memakan waktu beberapa menit."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/octet-stream")}
                data = {
                    "creator_name": creator_name,
                    "video_title": video_title
                }
                
                # FastAPI Backend URL
                backend_url = "http://localhost:8000/analyze"
                
                response = requests.post(backend_url, files=files, data=data)
                
                if response.status_code == 200:
                    st.success("Analisis selesai!")
                    st.download_button(
                        label="⬇️ Download Hasil Analisis (.xlsx)",
                        data=response.content,
                        file_name=f"Analysis_{creator_name}_{video_title}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                else:
                    st.error(f"Terjadi kesalahan di server: {response.text}")
                    
            except requests.exceptions.ConnectionError:
                st.error("Gagal terhubung ke backend server. Pastikan FastAPI sudah berjalan di `http://localhost:8000`.")
            except Exception as e:
                st.error(f"Terjadi kesalahan yang tidak terduga: {str(e)}")
