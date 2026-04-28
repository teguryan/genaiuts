import streamlit as st
from groq import Groq
import requests
from dotenv import load_dotenv
import os
import urllib.parse
import base64
import time

# --- 1. KONFIGURASI & KEAMANAN ---
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# --- 2. FUNGSI BACKEND (LOGIKA) ---

def generate_story_and_prompt(user_topic):
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", 
            messages=[
                {
                    "role": "system", 
                    "content": "Anda adalah asisten penulis cerita. Buatlah cerita pendek maksimal 2 paragraf. Di akhir cerita, wajib sertakan tag [PROMPT] lalu deskripsi visual gambar dalam bahasa Inggris tanpa karakter aneh."
                },
                {"role": "user", "content": f"Buat cerita tentang: {user_topic}"}
            ],
            temperature=0.7,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error di Groq: {str(e)}"

def get_image_url(image_description):
    # Mengambil 20 kata pertama agar URL tidak kepanjangan
    short_prompt = " ".join(image_description.split()[:20])
    clean_prompt = urllib.parse.quote(short_prompt.strip())
    return f"https://image.pollinations.ai/prompt/{clean_prompt}?nologo=true"

def get_base64_image(url):
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            return base64.b64encode(response.content).decode()
    except Exception:
        return None
    return None

# --- 3. PENGEMBANGAN UI/UX (STREAMLIT) ---

st.set_page_config(page_title="ChronicleAI", page_icon="📖", layout="wide")

st.title("📖 ChronicleAI: Story & Visualizer")
st.markdown("---")

# --- DISINI TEMPATNYA (INPUT FORM) ---
with st.form("my_form"):
    topic = st.text_input(
        "Masukkan tema cerita:", 
        placeholder="Contoh: Petualangan penyihir di kota tua Jakarta tahun 2077"
    )
    submit_button = st.form_submit_button("Generate Cerita & Ilustrasi")

# --- LOGIKA EKSEKUSI ---
if submit_button:
    if topic:
        with st.spinner("Sedang merangkai cerita dan melukis adegan..."):
            # 1. Generate Teks
            full_response = generate_story_and_prompt(topic)
            
            # 2. Parsing: Memisahkan Cerita dan Prompt Gambar
            if "[PROMPT]" in full_response:
                story_text, img_prompt = full_response.split("[PROMPT]", 1)
            else:
                story_text, img_prompt = full_response, topic
            
            # 3. Tampilkan Hasil dalam Kolom
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.subheader("📝 Narasi Cerita")
                st.write(story_text.strip())
            
            with col2:
                st.subheader("🎨 Visualisasi AI")
                img_url = get_image_url(img_prompt)
                
                # Gunakan teknik Base64 agar gambar pasti muncul
                img_base64 = get_base64_image(img_url)
                
                if img_base64:
                    st.markdown(
                        f'<img src="data:image/png;base64,{img_base64}" style="width:100%; border-radius:10px; border: 1px solid #ddd;">',
                        unsafe_allow_html=True
                    )
                else:
                    st.error("Gagal mendownload gambar. Coba generate lagi.")
                    st.markdown(f"[Klik link ini untuk buka manual]({img_url})")
    else:
        st.warning("Isi temanya terlebih dahulu!")

st.markdown("---")
st.caption("Tugas Praktikum Generative AI - Kelompok Mahasiswa Semester 6")