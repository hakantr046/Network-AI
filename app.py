import streamlit as st
import pandas as pd
import re
import os
import json
import base64
import io
import uuid
import time
from datetime import datetime

import db
import solutions

# Sayfa Ayarları
st.set_page_config(
    page_title="Network AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ===== GLOBAL ===== */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(135deg, #0f0c29 0%, #1a1a2e 40%, #16213e 100%); }

/* ===== LOGIN BOX ===== */
.login-box {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 3rem;
    max-width: 450px;
    margin: 5rem auto;
    text-align: center;
    backdrop-filter: blur(15px);
    box-shadow: 0 10px 40px rgba(0,0,0,0.5);
}
.login-header {
    background: linear-gradient(135deg, #00d2ff, #7b2ff7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.2rem;
    font-weight: 700;
    margin-bottom: 2rem;
}

/* ===== SIDEBAR ===== */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
    min-width: 250px;
    overflow-x: hidden;
}
section[data-testid="stSidebar"] > div { overflow-x: hidden; word-wrap: break-word; }
section[data-testid="stSidebar"] .stMarkdown h1 {
    background: linear-gradient(135deg, #00d2ff, #7b2ff7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
    font-size: 1.3rem;
    letter-spacing: -0.5px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    color: #c9d1d9;
    border-radius: 10px;
    padding: 0.4rem 0.6rem;
    font-size: 0.8rem;
    transition: all 0.25s ease;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    min-height: 36px;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(0,210,255,0.1);
    border-color: rgba(0,210,255,0.3);
    color: #ffffff;
    transform: translateX(2px);
}

/* ===== HEADER ===== */
.app-header {
    background: linear-gradient(135deg, rgba(0,210,255,0.08), rgba(123,47,247,0.08));
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1rem 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(10px);
}
.app-header h1 {
    background: linear-gradient(135deg, #00d2ff, #7b2ff7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 1.5rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: -1px;
}
.app-header p { color: #8b949e; font-size: 0.85rem; margin: 0.2rem 0 0 0; }

/* ===== GLASSMORPHISM CARDS ===== */
.glass-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1.5rem;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}
.glass-card:hover { border-color: rgba(0,210,255,0.2); box-shadow: 0 8px 32px rgba(0,210,255,0.06); }

/* ===== RISK GAUGE ===== */
.risk-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
    backdrop-filter: blur(10px);
}
.risk-value { font-size: 2.2rem; font-weight: 700; line-height: 1; margin: 0.4rem 0; }
.risk-low { color: #3fb950; }
.risk-mid { color: #d29922; }
.risk-high { color: #f85149; }
.risk-label { color: #8b949e; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600; }
.risk-bar-bg { width: 100%; height: 5px; background: rgba(255,255,255,0.06); border-radius: 3px; margin-top: 0.6rem; overflow: hidden; }
.risk-bar-fill { height: 100%; border-radius: 3px; transition: width 1s ease; }

/* ===== STATS GRID ===== */
.stats-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.4rem; margin-top: 0.5rem; }

/* ===== UPLOAD AREA ===== */
.upload-zone {
    background: rgba(255,255,255,0.02);
    border: 2px dashed rgba(0,210,255,0.2);
    border-radius: 16px;
    padding: 3rem 2rem;
    text-align: center;
    transition: all 0.3s ease;
}
.upload-zone:hover { border-color: rgba(0,210,255,0.5); background: rgba(0,210,255,0.03); }
.upload-icon { font-size: 3rem; margin-bottom: 0.5rem; }
.upload-text { color: #c9d1d9; font-size: 1.1rem; font-weight: 500; }
.upload-hint { color: #8b949e; font-size: 0.85rem; margin-top: 0.3rem; }

/* ===== CHAT MESSAGES ===== */
.stChatMessage {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    margin-bottom: 0.5rem !important;
}

/* ===== STAT CARDS ===== */
.stat-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    padding: 0.6rem 0.8rem;
    text-align: center;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}
.stat-card:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.3); }
.stat-card .stat-value { font-size: 1.2rem; font-weight: 700; color: #e6edf3; }
.stat-card .stat-label { color: #8b949e; font-size: 0.65rem; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 0.1rem; }
.stat-card.down-up { border-left: 3px solid #f97583; }
.stat-card.ospf { border-left: 3px solid #d29922; }
.stat-card.security { border-left: 3px solid #79c0ff; }
.stat-card.memory { border-left: 3px solid #a5d6ff; }

/* ===== TEXT INPUT ===== */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    color: #e6edf3;
    font-family: 'Inter', sans-serif;
}
.stTextInput > div > div > input:focus { border-color: rgba(0,210,255,0.4); box-shadow: 0 0 0 2px rgba(0,210,255,0.1); }

/* ===== FILE UPLOADER ===== */
.stFileUploader { background: transparent; }
.stFileUploader > div {
    background: rgba(255,255,255,0.02);
    border: 2px dashed rgba(0,210,255,0.15);
    border-radius: 14px;
    padding: 1rem;
}

/* ===== DIVIDERS ===== */
hr { border-color: rgba(255,255,255,0.06) !important; margin: 1rem 0 !important; }

/* ===== CHAT INPUT ===== */
.stChatInput > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
}

/* ===== PLOTLY ===== */
.stPlotlyChart { background: transparent !important; border-radius: 12px; }

/* ===== BUTTONS ===== */
.new-analysis-btn button {
    background: linear-gradient(135deg, #00d2ff, #7b2ff7) !important;
    color: white !important;
    border: none !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    padding: 0.5rem 0.8rem !important;
    font-size: 0.85rem !important;
    transition: all 0.3s ease !important;
}
.new-analysis-btn button:hover { transform: translateY(-1px) !important; box-shadow: 0 6px 20px rgba(0,210,255,0.3) !important; }

.pdf-btn button {
    background: linear-gradient(135deg, #f97583, #d29922) !important;
    color: white !important;
    border: none !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    font-size: 0.85rem !important;
}
.pdf-btn button:hover { box-shadow: 0 4px 16px rgba(249,117,131,0.3) !important; }

/* ===== SOLUTIONS AREA ===== */
.solution-card {
    background: rgba(63, 185, 80, 0.05);
    border-left: 4px solid #3fb950;
    padding: 1rem;
    border-radius: 0 10px 10px 0;
    margin-bottom: 1rem;
}
.solution-title { font-weight: 700; color: #e6edf3; font-size: 1.1rem; margin-bottom: 0.4rem; }
.solution-desc { color: #8b949e; font-size: 0.9rem; margin-bottom: 0.8rem; }
.solution-cmd {
    background: rgba(0,0,0,0.3);
    padding: 0.8rem;
    border-radius: 6px;
    font-family: monospace;
    color: #a5d6ff;
    font-size: 0.85rem;
    margin-bottom: 0.8rem;
    white-space: pre-wrap;
}
.solution-tip { font-size: 0.85rem; color: #d29922; }

/* ===== ANIMATIONS ===== */
@keyframes fadeInUp { from { opacity: 0; transform: translateY(15px); } to { opacity: 1; transform: translateY(0); } }
.glass-card, .risk-card, .stat-card { animation: fadeInUp 0.5s ease forwards; }

</style>
""", unsafe_allow_html=True)

# --- 1. USER SESSION ---
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None

# --- LOGIN / REGISTER UI ---
if st.session_state.user_id is None:
    # Sayfayı ortalamak için sütunlar kullanıyoruz
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown('<div style="text-align: center;"><div class="login-header">🛡️ Network AI </div></div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔒 Giriş Yap", "📝 Kayıt Ol"])
        
        with tab1:
            l_user = st.text_input("Kullanıcı Adı", key="l_user")
            l_pass = st.text_input("Şifre", type="password", key="l_pass")
            if st.button("Giriş", width="stretch"):
                user_id = db.login_user(l_user, l_pass)
                if user_id:
                    st.session_state.user_id = user_id
                    st.session_state.username = l_user
                    st.rerun()
                else:
                    st.error("Hatalı kullanıcı adı veya şifre!")
                    
        with tab2:
            r_user = st.text_input("Yeni Kullanıcı Adı", key="r_user")
            r_pass = st.text_input("Yeni Şifre", type="password", key="r_pass")
            if st.button("Kayıt Ol", width="stretch"):
                if len(r_user) < 3 or len(r_pass) < 3:
                    st.warning("Kullanıcı adı ve şifre en az 3 karakter olmalı.")
                else:
                    success = db.register_user(r_user, r_pass)
                    if success:
                        st.success("Kayıt başarılı! Şimdi giriş yapabilirsiniz.")
                    else:
                        st.error("Bu kullanıcı adı zaten mevcut.")
    st.stop()


# --- 2. SESSIONS (LOADED FROM SQLITE DB) ---
if "sessions" not in st.session_state:
    st.session_state.sessions = db.load_user_analyses(st.session_state.user_id)
if "current_sid" not in st.session_state:
    keys = list(st.session_state.sessions.keys())
    st.session_state.current_sid = keys[0] if keys else "Yeni Analiz"
if "live_monitor" not in st.session_state:
    st.session_state.live_monitor = False

def save_current_session_to_db():
    curr = st.session_state.sessions[st.session_state.current_sid]
    # Save Analysis definition
    db.save_analysis(st.session_state.user_id, curr["id"], st.session_state.current_sid, curr["stats"].to_dict() if curr["stats"] is not None else None, curr["risk"])
    # Save Messages
    db.save_messages(curr["id"], curr["messages"])


# --- 3. LAZY LOADING ---
@st.cache_resource
def get_embeddings():
    from langchain_community.embeddings import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-miniLM-L6-v2")

# get_client() fonksiyonu Gemini için dinamik hale getirildiği için kaldırıldı.

# --- 4. YARDIMCI FONKSIYONLAR ---
def tr_to_en(text):
    m = {"ş":"s","Ş":"S","ı":"i","İ":"I","ğ":"g","Ğ":"G","ü":"u","Ü":"U","ö":"o","Ö":"O","ç":"c","Ç":"C"}
    for k, v in m.items(): text = text.replace(k, v)
    return text

def analyze_logs(text):
    from langchain_community.vectorstores import Chroma
    from langchain_text_splitters import CharacterTextSplitter
    splitter = CharacterTextSplitter(chunk_size=300, chunk_overlap=30)
    docs = splitter.create_documents([text])
    Chroma.from_documents(docs, get_embeddings(), persist_directory="./db_dynamic")

    patterns = {"Down/Up": r"UPDOWN", "OSPF": r"OSPF", "Security": r"auth|failed", "Memory": r"MALLOC"}
    stats = [{"Hata Türü": k, "Adet": len(re.findall(p, text, re.IGNORECASE))} for k, p in patterns.items()]

    crit = len(re.findall(r"MALLOC|SYS-2", text, re.IGNORECASE))
    sec = len(re.findall(r"failed|denied", text, re.IGNORECASE))
    score = min((crit * 25) + (sec * 15), 100)
    return pd.DataFrame(stats), score, text

def clean_text_for_pdf(text):
    text = tr_to_en(str(text))
    cleaned = ""
    for ch in text:
        try:
            ch.encode("latin-1")
            cleaned += ch
        except UnicodeEncodeError:
            cleaned += " "
    return cleaned

def generate_pdf(session_name, messages, stats_df, risk):
    from fpdf import FPDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 15, "Network AI  - Analiz Raporu", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 8, f"Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M')}", ln=True, align="C")
    pdf.cell(0, 6, f"Oturum: {clean_text_for_pdf(session_name)}", ln=True, align="C")
    pdf.ln(8)
    
    if risk is not None:
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Risk Degerlendirmesi", ln=True)
        pdf.set_draw_color(0, 210, 255)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 24)
        if risk < 40: pdf.set_text_color(63, 185, 80)
        elif risk < 70: pdf.set_text_color(210, 153, 34)
        else: pdf.set_text_color(248, 81, 73)
        pdf.cell(0, 15, f"%{risk}", ln=True, align="C")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(2)

    if stats_df is not None:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Hata Istatistikleri", ln=True)
        pdf.set_draw_color(0, 210, 255)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(230, 237, 243)
        pdf.cell(95, 8, "Hata Turu", border=1, fill=True, align="C")
        pdf.cell(95, 8, "Adet", border=1, fill=True, align="C")
        pdf.ln()
        pdf.set_font("Helvetica", "", 10)
        for _, row in stats_df.iterrows():
            pdf.cell(95, 7, clean_text_for_pdf(str(row["Hata Türü"])), border=1, align="C")
            pdf.cell(95, 7, str(row["Adet"]), border=1, align="C")
            pdf.ln()
        pdf.ln(6)

    if messages:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, "Sohbet Gecmisi", ln=True)
        pdf.set_draw_color(0, 210, 255)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)
        for msg in messages:
            role = msg["role"]
            content = msg.get("content", "")
            if role == "user":
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(0, 150, 255)
                pdf.cell(0, 7, "Kullanici:", ln=True)
            else:
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(63, 185, 80)
                pdf.cell(0, 7, "AI Asistan:", ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(40, 40, 40)
            pdf.multi_cell(0, 5, clean_text_for_pdf(content))
            if msg.get("attachment_name"):
                pdf.set_font("Helvetica", "I", 8)
                pdf.set_text_color(120, 120, 120)
                pdf.cell(0, 5, f"[Ek: {clean_text_for_pdf(msg['attachment_name'])}]", ln=True)
            pdf.ln(3)

    import tempfile
    tmp_path = os.path.join(tempfile.gettempdir(), "network_ai_report.pdf")
    pdf.output(tmp_path)
    with open(tmp_path, "rb") as f: pdf_data = f.read()
    try: os.remove(tmp_path)
    except: pass
    return pdf_data

def get_risk_class(risk):
    if risk < 40: return "risk-low"
    elif risk < 70: return "risk-mid"
    return "risk-high"

def get_risk_color(risk):
    if risk < 40: return "#3fb950"
    elif risk < 70: return "#d29922"
    return "#f85149"

# --- 5. SIDEBAR ---
with st.sidebar:
    st.markdown("# 🛡️ Network AI")
    st.caption(f"Hoş geldin, {st.session_state.username}")
    
    if st.button("🚪 Çıkış Yap"):
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.sessions = None
        st.rerun()

    st.markdown("---")

    # Canlı İzleme Modu
    st.session_state.live_monitor = st.checkbox("📡 Canlı Log İzleme Modu", value=st.session_state.live_monitor)

    st.markdown('<div class="new-analysis-btn">', unsafe_allow_html=True)
    if st.button("➕  Yeni Analiz Başlat", width="stretch"):
        new_name = f"Analiz {len(st.session_state.sessions) + 1}"
        new_id = str(uuid.uuid4())
        st.session_state.sessions[new_name] = {"messages": [], "stats": None, "risk": None, "id": new_id}
        st.session_state.current_sid = new_name
        save_current_session_to_db()
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("")
    st.markdown("##### 📂 Sohbet Geçmişi")

    for sid in list(st.session_state.sessions.keys()):
        col1, col2 = st.columns([0.82, 0.18])
        is_active = sid == st.session_state.current_sid
        icon = "🔵" if is_active else "📄"
        if col1.button(f"{icon} {sid}", key=f"btn_{sid}", width="stretch"):
            st.session_state.current_sid = sid
            st.rerun()
        if col2.button("🗑️", key=f"del_{sid}"):
            db.delete_analysis(st.session_state.sessions[sid]["id"])
            del st.session_state.sessions[sid]
            if not st.session_state.sessions:
                first_id = str(uuid.uuid4())
                st.session_state.sessions["Yeni Analiz"] = {"messages": [], "stats": None, "risk": None, "id": first_id}
                st.session_state.current_sid = "Yeni Analiz"
            elif st.session_state.current_sid == sid:
                st.session_state.current_sid = list(st.session_state.sessions.keys())[0]
            st.rerun()


# --- 6. CANLI İZLEME EKRANI ---
if st.session_state.live_monitor:
    st.markdown("""
    <div class="app-header">
        <h1>📡 Canlı Log İzleme</h1>
        <p>Belirtilen log dosyasındaki yeni satırları ve anlık uyarıları izleyin.</p>
    </div>
    """, unsafe_allow_html=True)
    
    log_path = st.text_input("Gözlemlenecek Log Dosyasının Tam Yolu (örn: /var/log/syslog veya .\\network_logs.txt)")
    
    if log_path and os.path.exists(log_path):
        st.success(f"İzleniyor: {log_path}")
        
        # Basit polling sistemi
        log_view = st.empty()
        risk_alert = st.empty()
        
        # Dosya okuma yardımcısı (Farklı encodingleri dene)
        def read_log_file(file_path):
            # Windows PowerShell 'echo' komutu genelde utf-16 (BOM ile) yazar.
            for enc in ['utf-8', 'utf-16', 'cp1254', 'iso-8859-9']:
                try:
                    with open(file_path, "r", encoding=enc) as f:
                        lines = f.readlines()
                        # Eğer ilk satırda BOM işareti kalmışsa temizle
                        if lines and lines[0].startswith('\ufeff'):
                            lines[0] = lines[0].replace('\ufeff', '')
                        return lines
                except (UnicodeDecodeError, UnicodeError):
                    pass
            # Hiçbiri olmazsa replace ile zorla
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                return f.readlines()

        # Son boyut
        if "log_size" not in st.session_state or st.session_state.get("log_path") != log_path:
            st.session_state.log_path = log_path
            
            # İlk açılışta dosyanın son 50 satırını oku
            lines = read_log_file(log_path)
            st.session_state.recent_logs = [line.strip() for line in lines[-50:] if line.strip()]
            
            st.session_state.log_size = os.path.getsize(log_path)
            
        current_size = os.path.getsize(log_path)
        
        # Eğer dosya silinip baştan oluşturulduysa (boyut küçülmüşse) sıfırla
        if current_size < st.session_state.log_size:
            st.session_state.recent_logs = []
            st.session_state.log_size = 0
            
        if current_size > st.session_state.log_size:
            lines = read_log_file(log_path)
            
            # Sadece yeni eklenen satırları bul
            new_lines_count = len(lines) - len(st.session_state.recent_logs)
            if new_lines_count > 0:
                new_lines = [line.strip() for line in lines[-new_lines_count:]]
                
                st.session_state.recent_logs.extend(new_lines)
                st.session_state.recent_logs = st.session_state.recent_logs[-50:] # Son 50 satırı tut
                
                # Sadece yeni gelen satırları analiz et
                new_data = "\n".join(new_lines)
                if new_data.strip():
                    _, risk, _ = analyze_logs(new_data)
                    if risk > 40:
                        risk_alert.error(f"⚠️ YENİ KRİTİK HATA TESPİT EDİLDİ! Anlık Risk Skoru: %{risk}")
            
            st.session_state.log_size = current_size
            
        log_text = "\n".join(st.session_state.recent_logs)
        log_view.code(log_text if log_text else "Dosya boş...", language="bash")
        
        # Otomatik yenileme bileşeni (HTTP meta refresh session'ı kopardığı için st.rerun kullanıyoruz)
        import time
        time.sleep(2)
        st.rerun()
        
    elif log_path:
        st.error("Dosya bulunamadı! Yolu kontrol edin.")
        
    st.stop()


# --- 7. ANA EKRAN (Normal Mod) ---
curr = st.session_state.sessions[st.session_state.current_sid]

# Header
st.markdown(f"""
<div class="app-header">
    <h1>🛡️ Network AI</h1>
    <p>Yapay zeka destekli ağ log analizi ve güvenlik değerlendirmesi</p>
</div>
""", unsafe_allow_html=True)

# Sohbet Adı Değiştirme
new_name = st.text_input("📝 Sohbet Adı", value=st.session_state.current_sid, label_visibility="collapsed", placeholder="Sohbet adını değiştir...")
if new_name != st.session_state.current_sid and new_name.strip():
    st.session_state.sessions[new_name] = st.session_state.sessions.pop(st.session_state.current_sid)
    st.session_state.current_sid = new_name
    save_current_session_to_db()
    st.rerun()

# --- VERİ YOKSA: Upload Ekranı ---
if curr["stats"] is None:
    st.markdown("")
    st.markdown("""
    <div class="upload-zone">
        <div class="upload-icon">📁</div>
        <div class="upload-text">Log dosyanızı yükleyerek analize başlayın</div>
        <div class="upload-hint">Desteklenen format: .txt</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("")

    file = st.file_uploader("Log Dosyası Yükle", type="txt", label_visibility="collapsed")
    if file:
        with st.spinner("🔍 Log dosyası analiz ediliyor..."):
            raw_bytes = file.read()
            text = ""
            for enc in ['utf-8', 'utf-16', 'cp1254', 'iso-8859-9']:
                try:
                    text = raw_bytes.decode(enc)
                    break
                except UnicodeDecodeError:
                    pass
            if not text:
                text = raw_bytes.decode("utf-8", errors="replace")
                
            stats, risk, raw = analyze_logs(text)
            curr["stats"] = pd.DataFrame(stats)
            curr["risk"] = risk
            curr["raw_log"] = raw # Çiğ logu kaydet (Network graph için lazım)
            save_current_session_to_db()
            st.rerun()

# --- VERİ VARSA: Dashboard ---
if curr["stats"] is not None:
    col_risk, col_chart = st.columns([0.25, 0.75], gap="small")

    with col_risk:
        risk = curr["risk"]
        risk_class = get_risk_class(risk)
        risk_color = get_risk_color(risk)
        risk_text = "Düşük" if risk < 40 else ("Orta" if risk < 70 else "Kritik")

        st.markdown(f"""
        <div class="risk-card">
            <div class="risk-label">Risk Skoru</div>
            <div class="risk-value {risk_class}">%{risk}</div>
            <div style="color: {risk_color}; font-weight: 600; font-size: 0.8rem;">⚡ {risk_text} Risk</div>
            <div class="risk-bar-bg">
                <div class="risk-bar-fill" style="width: {risk}%; background: {risk_color};"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        stats_df = curr["stats"]
        card_classes = ["down-up", "ospf", "security", "memory"]
        card_icons = ["🔴", "🟡", "🔵", "🟣"]

        cards_html = '<div class="stats-grid">'
        for idx, (_, row) in enumerate(stats_df.iterrows()):
            cls = card_classes[idx] if idx < len(card_classes) else ""
            icon = card_icons[idx] if idx < len(card_icons) else "📊"
            cards_html += f"""
            <div class="stat-card {cls}">
                <div class="stat-value">{icon} {row['Adet']}</div>
                <div class="stat-label">{row['Hata Türü']}</div>
            </div>"""
        cards_html += '</div>'
        st.markdown(cards_html, unsafe_allow_html=True)

    # --- YENİ EKLENEN: İNTERAKTİF AĞ HARİTASI VE ÇÖZÜMLER (TABS) ---
    tab_ozet, tab_cozum, tab_harita = st.tabs(["📊 Analiz Özeti", "💡 Çözüm Önerileri", "🗺️ Ağ Topolojisi"])
    
    with tab_ozet:
        with col_chart:
            import plotly.express as px
            fig = px.bar(
                curr["stats"], x="Hata Türü", y="Adet", color="Hata Türü",
                color_discrete_sequence=["#f97583", "#d29922", "#79c0ff", "#a5d6ff"],
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#c9d1d9", size=11),
                title=dict(text="🔍 Hata Dağılımı", font=dict(size=14, color="#e6edf3")),
                showlegend=False, xaxis=dict(gridcolor="rgba(255,255,255,0.04)", title=None),
                yaxis=dict(gridcolor="rgba(255,255,255,0.04)", title=None),
                height=260, margin=dict(t=40, b=25, l=25, r=15), bargap=0.3,
            )
            fig.update_traces(marker=dict(line=dict(width=0), cornerradius=6), hovertemplate="<b>%{x}</b><br>Adet: %{y}<extra></extra>")
            st.plotly_chart(fig, use_container_width=True)

    with tab_cozum:
        suggested_solutions = solutions.get_solutions_for_stats(curr["stats"])
        if suggested_solutions:
            for sol in suggested_solutions:
                cmds = "\n".join(sol["commands"])
                tips = "<ul>" + "".join([f"<li>{t}</li>" for t in sol["tips"]]) + "</ul>"
                st.markdown(f"""
                <div class="solution-card">
                    <div class="solution-title">🔧 {sol['title']}</div>
                    <div class="solution-desc">{sol['description']}</div>
                    <div class="solution-cmd">{cmds}</div>
                    <div class="solution-tip"><b>İpuçları:</b> {tips}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Bu log dosyasında bilinen spesifik bir ağ hatası (OSPF, BGP vb.) tespit edilmedi.")

    with tab_harita:
        st.markdown("**Bu loglarda tespit edilen cihaz ve IP etkileşimleri:**")
        
        def generate_network_graph(log_text):
            try:
                import networkx as nx
                from pyvis.network import Network
                import tempfile
                import re
                
                # IP adreslerini bul
                ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
                # Her satırdaki IP'leri bulup birbiriyle ilişkilendir
                edges = []
                nodes = set()
                
                for line in log_text.split('\n'):
                    ips = re.findall(ip_pattern, line)
                    if len(ips) >= 2:
                        nodes.add(ips[0])
                        nodes.add(ips[1])
                        edges.append((ips[0], ips[1]))
                    elif len(ips) == 1:
                        nodes.add(ips[0])
                        nodes.add("Network") # Tekil IP'leri ortak bir ağ noktasına bağla
                        edges.append((ips[0], "Network"))
                        
                if not nodes:
                    return None
                    
                net = Network(height='400px', width='100%', bgcolor='#0d1117', font_color='white')
                
                # Düğümleri ekle
                for node in nodes:
                    color = "#f85149" if risk > 50 and node != "Network" else "#3fb950" 
                    if node == "Network": color = "#58a6ff"
                    net.add_node(node, label=node, title=f"Risk: %{risk}", color=color)
                    
                # Kenarları ekle
                for edge in edges:
                    net.add_edge(edge[0], edge[1], color="#30363d")
                    
                # Fizik kurallarını ayarla (güzel görünmesi için)
                net.repulsion(node_distance=100, spring_length=200)
                net.set_options("""
                var options = {
                  "physics": {
                    "minVelocity": 0.75
                  },
                  "interaction": {
                    "zoomView": true,
                    "dragView": true
                  }
                }
                """)
                
                # Geçiçi dosyaya kaydet ve oku
                tmp_dir = tempfile.gettempdir()
                html_path = os.path.join(tmp_dir, f"graph_{curr['id']}.html")
                net.save_graph(html_path)
                
                with open(html_path, 'r', encoding='utf-8') as f:
                    html_data = f.read()
                return html_data
            except Exception as e:
                return f"<div style='color:red'>Harita oluşturulamadı: {str(e)}</div>"

        # Ham veriyi messages'dan, ilk state üzerinden veya yeni eklediğimiz raw_log üzerinden bulmalıyız
        raw_text_for_graph = curr.get("raw_log", "")
        
        if not raw_text_for_graph:
            for msg in curr["messages"]:
                if msg["role"] == "user" and "attachment_b64" in msg and msg.get("attachment_type", "").startswith("text"):
                    try: # Ekli dosyalardan log çıkarma şansı
                        import base64
                        raw_text_for_graph += base64.b64decode(msg["attachment_b64"]).decode('utf-8') + "\n"
                    except: pass
                
        # Basitçe ilk mesaj içeriğini de tarayalım
        if not raw_text_for_graph and len(curr["messages"]) > 0:
            raw_text_for_graph = curr["messages"][0]["content"]

        html_map = generate_network_graph(raw_text_for_graph)
        if html_map:
            import streamlit.components.v1 as components
            components.html(html_map, height=360)
        else:
            st.info("Bu analiz verisinde anlamlı bir IP adresi/Topoloji bağlantısı bulunamadı.")


# --- SOHBET GEÇMİŞİ ---
for msg in curr["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("attachment_b64") and msg.get("attachment_type", "").startswith("image"):
            img_bytes = base64.b64decode(msg["attachment_b64"])
            st.image(img_bytes, caption=msg.get("attachment_name", "Ek"), width=250)
        elif msg.get("attachment_name"):
            st.caption(f"📎 {msg['attachment_name']}")

# --- DOSYA EKLEME ALANI ---
with st.expander("📎 Dosya / Resim Ekle", expanded=False):
    attached_file = st.file_uploader("Dosya seçin", type=["png", "jpg", "jpeg", "gif", "txt", "pdf", "csv", "log"], label_visibility="collapsed", key="chat_attachment")
    if attached_file:
        if attached_file.type and attached_file.type.startswith("image"):
            st.image(attached_file, caption=attached_file.name, width=200)
        else:
            st.caption(f"📄 {attached_file.name}")

# --- SOHBET GİRİŞİ ---
if prompt := st.chat_input("💬 Ağ hakkında bir soru sorun..."):
    attachment_data = {}
    if attached_file is not None:
        file_bytes = attached_file.getvalue()
        attachment_data = {
            "attachment_name": attached_file.name,
            "attachment_type": attached_file.type or "",
            "attachment_b64": base64.b64encode(file_bytes).decode("utf-8")
        }

    user_msg = {"role": "user", "content": prompt, **attachment_data}
    curr["messages"].append(user_msg)
    save_current_session_to_db()

    with st.chat_message("user"):
        st.markdown(prompt)
        if attachment_data.get("attachment_b64") and attachment_data.get("attachment_type", "").startswith("image"):
            st.image(base64.b64decode(attachment_data["attachment_b64"]), caption=attachment_data["attachment_name"], width=250)
        elif attachment_data.get("attachment_name"):
            st.caption(f"📎 {attachment_data['attachment_name']}")

    if os.path.exists("./db_dynamic"):
        from langchain_community.vectorstores import Chroma
        db_chroma = Chroma(persist_directory="./db_dynamic", embedding_function=get_embeddings())
        docs = db_chroma.similarity_search(prompt, k=3)
        context = "\n".join([d.page_content for d in docs])

        with st.chat_message("assistant"):
            with st.spinner("🤔 Düşünüyor..."):
                # Çözüm veritabanımızı da modele verelim (AI destekli çözüm)
                sols_text = json.dumps(solutions.SOLUTIONS, ensure_ascii=False)
                
                full_p = f"Aşağıdaki log verilerini ve ağ hata çözümlerini inceleyerek kullanıcının sorusunu ağ uzmanı kimliğiyle cevapla. Logların tespit edilen hataları ve çözüm yolları zaten çözümler listesinde sunulmuştur.\n\nLog Verisi:\n{context}\n\nBilinen Çözümler (Network DB):\n{sols_text}\n\nKullanıcının Sorusu: {prompt}"
                try:
                    from openai import OpenAI
                    
                    # LM Studio Local Server varsayılan adresi: localhost:1234
                    client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
                    
                    messages = [
                        {"role": "system", "content": "Sen kıdemli bir sistem ve ağ güvenlik uzmanısın."},
                        {"role": "user", "content": full_p}
                    ]
                    
                    completion = client.chat.completions.create(
                        model="local-model", # LM Studio bunu yoksayar, yuklu olan modeli kullanir
                        messages=messages,
                        temperature=0.7,
                    )
                    ans = completion.choices[0].message.content
                except Exception as e:
                    if "Connection" in str(e) or "connect" in str(e).lower() or "max retries" in str(e).lower():
                        ans = "⚠️ **Bağlantı Hatası:** İşlem başarısız. Lütfen **LM Studio**'nun acik oldugundan ve **Local Server ↔ Start** düğmesine bastığınızdan emin olun (`http://localhost:1234/v1`)."
                    else:
                        ans = f"⚠️ **Yapay Zeka Hatası:** LM Studio servisine ulaşılamadı veya model cevap veremedi.\n\n*Hata Detayı: {str(e)}*"
            st.markdown(ans)
            curr["messages"].append({"role": "assistant", "content": ans})
            save_current_session_to_db()
    else:
        with st.chat_message("assistant"):
            st.markdown("⚠️ Henüz bir log dosyası yüklenmemiş.")
            curr["messages"].append({"role": "assistant", "content": "⚠️ Henüz bir log dosyası yüklenmemiş."})
            save_current_session_to_db()

# --- PDF RAPOR İNDİRME ---
if curr["messages"]:
    st.markdown("")
    st.markdown('<div class="pdf-btn">', unsafe_allow_html=True)
    pdf_bytes = generate_pdf(st.session_state.current_sid, curr["messages"], curr["stats"], curr["risk"])
    st.download_button("📄 PDF Rapor İndir", data=pdf_bytes, file_name=f"network_ai_rapor_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf", mime="application/pdf", width="stretch")
    st.markdown('</div>', unsafe_allow_html=True)