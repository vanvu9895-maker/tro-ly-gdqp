import streamlit as st
import google.generativeai as genai
from gtts import gTTS
from docx import Document
from pypdf import PdfReader
from PIL import Image
import io
import os
# Cấu hình giao diện
st.set_page_config(page_title="Giáo viên GDQP&AN", page_icon="🎖️")

# --- CẤU HÌNH API ---
genai.configure(api_key="AIzaSyAx61Y01Y4T9ZBPVt1cWIyyQN5wOMkYcoM")

st.title("🎖️ Giáo viên GDQP&AN - Thầy Lê Văn Vũ")
st.info("Hệ thống có thể đọc văn bản (Word, PDF) và xem hình ảnh (Sơ đồ, ảnh chụp).")


# --- CẤU HÌNH AVATAR CỦA BẠN ---
# Đảm bảo bạn có file ảnh tên là 'giao_vien_cua_toi.jpg' trong cùng thư mục với file code này
MY_AVATAR_PATH = "giao_vien_cua_toi.jpg" 

# Nếu không tìm thấy ảnh của bạn, dùng ảnh mặc định
if not os.path.exists(MY_AVATAR_PATH):
    MY_AVATAR_IMAGE = "https://cdn-icons-png.flaticon.com/512/206/206897.png"
    st.sidebar.warning(f"⚠️ Không tìm thấy file '{MY_AVATAR_PATH}'. Hãy đặt ảnh của bạn vào thư mục code.")
else:
    MY_AVATAR_IMAGE = Image.open(MY_AVATAR_PATH)

# --- GIAO DIỆN THANH BÊN (SIDEBAR) ---
st.sidebar.header("🤵 Giáo viên của tôi")
st.sidebar.image(MY_AVATAR_IMAGE, caption="Giáo viên GDQP&AN", use_container_width=True)

language_option = st.sidebar.selectbox("Ngôn ngữ giao tiếp:", ["Tiếng Việt", "English", "Français", "日本語"])
lang_map = {"Tiếng Việt": "vi-VN", "English": "en-US", "Français": "fr-FR", "日本語": "ja-JP"}
tts_lang_map = {"Tiếng Việt": "vi", "English": "en", "Français": "fr", "日本語": "ja"}



# Hàm xử lý tài liệu đa định dạng
def process_upload(uploaded_file):
    name = uploaded_file.name.lower()
    try:
        if name.endswith(('png', 'jpg', 'jpeg')):
            return Image.open(uploaded_file), "image"
        elif name.endswith('pdf'):
            reader = PdfReader(uploaded_file)
            text = "".join([page.extract_text() for page in reader.pages])
            return text, "text"
        elif name.endswith(('docx', 'doc')):
            doc = Document(io.BytesIO(uploaded_file.read()))
            text = "".join([para.text + "\n" for para in doc.paragraphs])
            return text, "text"
        return None, None
    except Exception as e:
        return f"Lỗi: {e}", "error"

# --- SIDEBAR: TẢI TÀI LIỆU ---
st.sidebar.header("📂 Nguồn dữ liệu (Ảnh/Chữ)")
files = st.sidebar.file_uploader("Tải tài liệu hoặc hình ảnh", 
                                 type=["pdf", "docx", "doc", "png", "jpg", "jpeg"], 
                                 accept_multiple_files=True)

context_text = ""
images_to_send = []

if files:
    for f in files:
        data, d_type = process_upload(f)
        if d_type == "text":
            context_text += f"\n[Nguồn {f.name}]:\n{data}"
            st.sidebar.success(f"✔️ Đã đọc văn bản: {f.name}")
        elif d_type == "image":
            images_to_send.append(data)
            st.sidebar.image(data, caption=f"Ảnh: {f.name}", use_container_width=True)

# --- GIAO DIỆN CHAT ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Hỏi về tài liệu hoặc nội dung trong ảnh..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # Chuẩn bị nội dung gửi đi (Gồm Chữ + Ảnh)
        content_payload = []
        full_instruction = f"Bạn là giáo viên GDQP&AN. Dựa trên dữ liệu văn bản này:\n{context_text}\n\nHãy trả lời: {prompt}"
        content_payload.append(full_instruction)
        content_payload.extend(images_to_send)

        # Sử dụng Gemini 2.5 Flash để có khả năng nhìn ảnh tốt nhất
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        try:
            response = model.generate_content(content_payload)
            st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.error(f"Lỗi: {e}")