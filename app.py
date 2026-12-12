import os
import streamlit as st
import numpy as np
import pandas as pd
import joblib

from icons import icon

# ---------------------------------------------------------------------------
# Design Read (antislop, mode: during)
# Reading this as: dashboard skrining kesehatan untuk mahasiswa, bahasa visual
# SaaS modern-energik sesuai arahan pengguna.
# Dial: ENERGY 2 / RHYTHM 2 / MOTION 2
# Palet: indigo (aksi/fokus) + teal (identitas "tidur sehat" yang sudah ada)
#   + netral slate, dibatasi 2 warna inti + 1 aksen (R-29) agar "energik"
#   dicapai lewat kontras hierarki & micro-interaction, bukan banyak warna.
# Tipografi: Plus Jakarta Sans untuk judul/angka (karakter geometris, percaya
#   diri, cocok dashboard modern) + system-ui untuk teks isi (keterbacaan &
#   performa, tidak memuat font berat untuk paragraf panjang).
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title='Skrining Gangguan Tidur UHO',
    page_icon='🌙',
    layout='wide',
    initial_sidebar_state='expanded'
)

st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap" rel="stylesheet">
<style>
    :root {
        --bg: #F6F7FB;
        --surface: #FFFFFF;
        --surface-muted: #F1F2F8;
        --border: #E4E6F1;
        --text: #15172B;
        --text-muted: #5B5F79;
        --text-faint: #696C85;

        --primary: #4F46E5;
        --primary-dark: #3730A3;
        --primary-soft: #EEF0FD;
        --accent: #0D9488;
        --accent-text: #0B6B64;
        --accent-soft: #E3F6F3;

        --success: #0F9D63;
        --success-text: #0A6E46;
        --success-bg: #E7F8EF;
        --warning: #B9790A;
        --warning-text: #8A4408;
        --warning-bg: #FDF3DF;
        --danger: #D6324A;
        --danger-bg: #FCE9EC;

        --radius-sm: 8px;
        --radius-md: 14px;
        --radius-lg: 22px;
        --shadow-card: 0 1px 2px rgba(21,23,43,0.04), 0 6px 20px -8px rgba(21,23,43,0.10);
        --shadow-raised: 0 10px 30px -10px rgba(79,70,229,0.28);
        --ease: cubic-bezier(.2,.7,.3,1);
    }

    html, body, [class*="css"] { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif; }
    h1, h2, h3, .jakarta { font-family: "Plus Jakarta Sans", -apple-system, sans-serif; }

    .stApp { background: var(--bg); }
    .block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1180px; }

    /* Fokus keyboard tetap terlihat di semua kontrol (R-32) */
    *:focus-visible {
        outline: 2.5px solid var(--primary) !important;
        outline-offset: 2px !important;
        border-radius: 6px;
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation-duration: 0.001ms !important; transition-duration: 0.001ms !important; }
    }

    /* ---------- Hero ---------- */
    .hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(155deg, #171A3D 0%, #221E5C 48%, var(--primary-dark) 100%);
        padding: 2.1rem 2.4rem;
        border-radius: var(--radius-lg);
        color: #FFFFFF;
        margin-bottom: 1.6rem;
        box-shadow: var(--shadow-raised);
    }
    /* satu aksen glow tunggal di hero sebagai focal point halaman (R-13: dibatasi 1 elemen) */
    .hero::after {
        content: "";
        position: absolute;
        top: -60px; right: -40px;
        width: 260px; height: 260px;
        background: radial-gradient(circle, rgba(13,148,136,0.55), transparent 70%);
        filter: blur(10px);
        pointer-events: none;
    }
    .hero-eyebrow {
        position: relative;
        display: inline-flex; align-items: center; gap: .45rem;
        font-size: 0.78rem; font-weight: 700; letter-spacing: .02em;
        color: #B7F0E8; margin-bottom: .6rem;
    }
    .hero-title {
        position: relative;
        font-size: 1.9rem; font-weight: 800; letter-spacing: -0.02em;
        margin-bottom: 0.4rem; line-height: 1.25; max-width: 640px;
    }
    .hero-subtitle {
        position: relative;
        font-size: 0.98rem; color: #D7D9F2; max-width: 620px; margin: 0;
    }

    /* ---------- Section card (kontainer input) ---------- */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"] .section-tag) {
        border-radius: var(--radius-md) !important;
        border: 1px solid var(--border) !important;
        box-shadow: var(--shadow-card);
        transition: box-shadow .2s var(--ease), transform .2s var(--ease);
        background: var(--surface) !important;
    }
    .section-tag {
        display: inline-flex; align-items: center; gap: .55rem;
        margin-bottom: .15rem;
    }
    .section-tag .num {
        width: 26px; height: 26px; border-radius: 50%;
        background: var(--primary-soft); color: var(--primary);
        display: inline-flex; align-items: center; justify-content: center;
        font-weight: 800; font-size: .82rem; flex-shrink: 0;
    }
    .section-tag .ic { color: var(--accent); display: inline-flex; }

    /* ---------- Status banner ---------- */
    .status-banner {
        display: flex; gap: 1rem; align-items: flex-start;
        padding: 1.25rem 1.5rem;
        border-radius: var(--radius-md);
        margin-bottom: 1.1rem;
        border: 1px solid transparent;
    }
    .status-banner .ic {
        flex-shrink: 0; width: 42px; height: 42px; border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
    }
    .status-rendah { background: var(--success-bg); border-color: rgba(15,157,99,.25); }
    .status-rendah .ic { background: rgba(15,157,99,.16); color: var(--success-text); }
    .status-rendah .status-eyebrow, .status-rendah .status-title { color: #0B6B45; }
    .status-sedang { background: var(--warning-bg); border-color: rgba(185,121,10,.25); }
    .status-sedang .ic { background: rgba(185,121,10,.16); color: var(--warning-text); }
    .status-sedang .status-eyebrow, .status-sedang .status-title { color: #7C520A; }
    .status-tinggi { background: var(--danger-bg); border-color: rgba(214,50,74,.25); }
    .status-tinggi .ic { background: rgba(214,50,74,.16); color: var(--danger); }
    .status-tinggi .status-eyebrow, .status-tinggi .status-title { color: #9E2439; }
    .status-eyebrow { font-size: .78rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; }
    .status-title { font-size: 1.4rem; font-weight: 800; margin: .15rem 0; }
    .status-desc { font-size: .93rem; color: var(--text-muted); }

    /* ---------- Stat cards ---------- */
    .stat-card {
        background: var(--surface); border: 1px solid var(--border);
        border-radius: var(--radius-md); padding: 1.1rem 1.2rem;
        box-shadow: var(--shadow-card);
        transition: transform .18s var(--ease), box-shadow .18s var(--ease);
        height: 100%;
    }
    .stat-card:hover { transform: translateY(-3px); box-shadow: 0 16px 34px -14px rgba(21,23,43,0.22); }
    .stat-card .ic {
        width: 36px; height: 36px; border-radius: 10px;
        background: var(--primary-soft); color: var(--primary);
        display: flex; align-items: center; justify-content: center;
        margin-bottom: .6rem;
    }
    .stat-card .label { font-size: .78rem; color: var(--text-faint); font-weight: 600; text-transform: uppercase; letter-spacing: .03em; }
    .stat-card .value { font-family: "Plus Jakarta Sans", sans-serif; font-size: 1.35rem; font-weight: 800; color: var(--text); margin: .2rem 0; }
    .stat-card .sub { font-size: .82rem; color: var(--text-muted); }

    /* ---------- Probability bars ---------- */
    .prob-row { margin-bottom: .85rem; }
    .prob-row:last-child { margin-bottom: 0; }
    .prob-head { display: flex; justify-content: space-between; font-size: .88rem; margin-bottom: .35rem; }
    .prob-head .name { color: var(--text); font-weight: 600; }
    .prob-head .val { color: var(--text); font-weight: 800; font-family: "Plus Jakarta Sans", sans-serif; }
    .prob-track { height: 10px; border-radius: 999px; background: var(--surface-muted); overflow: hidden; }
    .prob-fill { height: 100%; border-radius: 999px; transition: width .5s var(--ease); }

    /* ---------- Recommendation cards ---------- */
    .rec-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 4px solid var(--rec-color, var(--accent));
        padding: 1rem 1.2rem;
        border-radius: var(--radius-sm);
        margin-bottom: .75rem;
        display: flex; gap: .85rem; align-items: flex-start;
        transition: box-shadow .18s var(--ease), transform .18s var(--ease);
    }
    .rec-card:hover { box-shadow: var(--shadow-card); transform: translateX(2px); }
    .rec-card .ic {
        flex-shrink: 0; width: 34px; height: 34px; border-radius: 9px;
        background: color-mix(in srgb, var(--rec-color, var(--accent)) 14%, white);
        color: var(--rec-color, var(--accent));
        display: flex; align-items: center; justify-content: center;
    }
    .rec-label { font-size: 0.78rem; font-weight: 700; color: var(--rec-color, var(--accent)); margin-bottom: 0.2rem; text-transform: uppercase; letter-spacing: .03em; }
    .rec-text { font-size: 0.97rem; color: var(--text); line-height: 1.5; }

    /* ---------- Buttons ---------- */
    .stButton > button {
        border-radius: var(--radius-sm) !important;
        font-weight: 700 !important;
        transition: transform .15s var(--ease), box-shadow .15s var(--ease) !important;
    }
    .stButton > button[kind="primary"] {
        background: var(--primary) !important; border: none !important;
        box-shadow: 0 10px 24px -10px rgba(79,70,229,0.55) !important;
    }
    .stButton > button[kind="primary"]:hover { transform: translateY(-1px); box-shadow: 0 14px 28px -10px rgba(79,70,229,0.6) !important; }
    .stButton > button:not([kind="primary"]):hover { border-color: var(--primary) !important; color: var(--primary) !important; }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }
    .sidebar-head { display: flex; align-items: center; gap: .5rem; margin-bottom: .1rem; }
    .sidebar-head .ic { color: var(--primary); display: flex; }
    .sidebar-note {
        display: flex; gap: .6rem; align-items: flex-start;
        background: var(--primary-soft); border-radius: var(--radius-sm);
        padding: .8rem .9rem; font-size: .84rem; color: var(--primary-dark);
    }
    .sidebar-note .ic { color: var(--primary); flex-shrink: 0; }

    /* Segmented selector utk profil cepat: bentuk pill di sini memang fungsi
       sebagai toggle-group (bukan dekorasi), jadi radius penuh dibenarkan (R-11) */
    div[role="radiogroup"] label {
        border: 1px solid var(--border) !important;
        border-radius: 999px !important;
        padding: .35rem .95rem !important;
        background: var(--surface) !important;
        transition: all .15s var(--ease);
    }
    div[role="radiogroup"] label:has(input:checked) {
        border-color: var(--primary) !important;
        background: var(--primary-soft) !important;
    }

    .hint-box {
        display: flex; gap: .6rem; align-items: center;
        color: var(--text-faint); font-size: .85rem;
        padding: .7rem .9rem; border: 1px dashed var(--border); border-radius: var(--radius-sm);
        margin-top: .6rem;
    }

    @media (max-width: 640px) {
        .hero { padding: 1.5rem 1.4rem; }
        .hero-title { font-size: 1.45rem; }
        .status-banner { flex-direction: column; }
    }
</style>
""", unsafe_allow_html=True)

model = joblib.load('model_tidur.pkl')
scaler = joblib.load('scaler.pkl')

opsi_cf = {
    'Tidak Pernah': 0.0,
    'Jarang (1-2x/minggu)': 0.4,
    'Sering (3-4x/minggu)': 0.7,
    'Selalu (Hampir tiap hari)': 1.0
}
list_opsi_cf = list(opsi_cf.keys())

# kategori rekomendasi -> (ikon, warna) agar garis aksen di rec-card punya arti
# nyata (tingkat urgensi), bukan sekadar dekorasi (R-01, R-31)
KATEGORI_META = {
    'K1: Pertahankan Pola Sehat': ('check-shield', 'var(--success-text)'),
    'K2: Pencegahan Dini': ('shield', 'var(--accent-text)'),
    'K3: Restriksi Stimulan & Layar': ('filter', 'var(--primary)'),
    'K4: Pemulihan Ritme Sirkadian': ('cycle', 'var(--primary)'),
    'K5: Intervensi Jadwal Intensif': ('calendar-alert', 'var(--warning-text)'),
    'K6: Rujukan Konsultasi Medis': ('stethoscope', 'var(--danger)'),
}

defaults = {
    'durasi': 6.0,
    'kualitas': 3,
    'stres': 3,
    'aktivitas': 15,
    'screen': 2.0,
    'kafein': 1,
    'f04': 'Sering (3-4x/minggu)',
    'f05': 'Sering (3-4x/minggu)',
    'f06': 'Jarang (1-2x/minggu)',
    'f07': 'Jarang (1-2x/minggu)',
    'f08': 'Jarang (1-2x/minggu)'
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def terapkan_preset():
    pilihan = st.session_state.preset_kasus
    if pilihan == 'Begadang Tugas & Kuliah Pagi':
        st.session_state.durasi = 4.5
        st.session_state.kualitas = 2
        st.session_state.stres = 4
        st.session_state.aktivitas = 0
        st.session_state.screen = 3.0
        st.session_state.kafein = 2
        st.session_state.f04 = 'Selalu (Hampir tiap hari)'
        st.session_state.f05 = 'Selalu (Hampir tiap hari)'
        st.session_state.f06 = 'Sering (3-4x/minggu)'
        st.session_state.f07 = 'Jarang (1-2x/minggu)'
        st.session_state.f08 = 'Sering (3-4x/minggu)'
    elif pilihan == 'Insomnia & Ketergantungan Kafein':
        st.session_state.durasi = 5.0
        st.session_state.kualitas = 1
        st.session_state.stres = 5
        st.session_state.aktivitas = 0
        st.session_state.screen = 4.0
        st.session_state.kafein = 3
        st.session_state.f04 = 'Jarang (1-2x/minggu)'
        st.session_state.f05 = 'Sering (3-4x/minggu)'
        st.session_state.f06 = 'Selalu (Hampir tiap hari)'
        st.session_state.f07 = 'Selalu (Hampir tiap hari)'
        st.session_state.f08 = 'Selalu (Hampir tiap hari)'
    elif pilihan == 'Pola Tidur Sehat':
        st.session_state.durasi = 7.5
        st.session_state.kualitas = 5
        st.session_state.stres = 2
        st.session_state.aktivitas = 45
        st.session_state.screen = 0.5
        st.session_state.kafein = 0
        st.session_state.f04 = 'Jarang (1-2x/minggu)'
        st.session_state.f05 = 'Tidak Pernah'
        st.session_state.f06 = 'Tidak Pernah'
        st.session_state.f07 = 'Tidak Pernah'
        st.session_state.f08 = 'Tidak Pernah'

def reset_cf():
    st.session_state.cf_r1 = 0.90
    st.session_state.cf_r2 = 0.75
    st.session_state.cf_r3 = 0.80
    st.session_state.cf_r4 = 0.80
    st.session_state.cf_r5 = 0.85
    st.session_state.cf_r6 = 0.80
    st.session_state.cf_r7 = 0.90
    st.session_state.cf_r8 = 0.85
    st.session_state.cf_r9 = 0.85
    st.session_state.cf_r10 = 0.95

st.markdown(f"""
<div class="hero">
    <div class="hero-eyebrow">{icon('sparkle-node', 15)} SISTEM PENDUKUNG KEPUTUSAN KESEHATAN</div>
    <div class="hero-title">Skrining Dini Risiko Gangguan Tidur Mahasiswa UHO</div>
    <div class="hero-subtitle">Menggabungkan klasifikasi Machine Learning dengan penalaran pakar Forward Chaining &ndash; Certainty Factor untuk menilai pola tidur dan memberi rekomendasi intervensi yang sesuai.</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"""<div class="sidebar-head jakarta">{icon('filter', 18)}
        <span style="font-weight:800; font-size:1.02rem;">Kalibrasi Bobot CF Pakar</span></div>""", unsafe_allow_html=True)
    st.caption('Sesuaikan nilai keyakinan pakar untuk pengujian sensitivitas aturan.')

    with st.expander('Aturan Risiko Rendah (R1 - R2)', expanded=False):
        cf_r1 = st.slider('R1: Rendah + Tidak Begadang', 0.1, 1.0, 0.90, 0.05, key='cf_r1')
        cf_r2 = st.slider('R2: Rendah + Begadang Tugas', 0.1, 1.0, 0.75, 0.05, key='cf_r2')

    with st.expander('Aturan Risiko Sedang (R3 - R6)', expanded=False):
        cf_r3 = st.slider('R3: Sedang + Kafein Sore/Malam', 0.1, 1.0, 0.80, 0.05, key='cf_r3')
        cf_r4 = st.slider('R4: Sedang + Kuliah Pagi', 0.1, 1.0, 0.80, 0.05, key='cf_r4')
        cf_r5 = st.slider('R5: Sedang + Kantuk Berat', 0.1, 1.0, 0.85, 0.05, key='cf_r5')
        cf_r6 = st.slider('R6: Sedang + Sulit Tidur', 0.1, 1.0, 0.80, 0.05, key='cf_r6')

    with st.expander('Aturan Risiko Tinggi (R7 - R10)', expanded=True):
        cf_r7 = st.slider('R7: Tinggi + Begadang + Kuliah Pagi', 0.1, 1.0, 0.90, 0.05, key='cf_r7')
        cf_r8 = st.slider('R8: Tinggi + Sulit Tidur', 0.1, 1.0, 0.85, 0.05, key='cf_r8')
        cf_r9 = st.slider('R9: Tinggi + Kantuk + Kafein', 0.1, 1.0, 0.85, 0.05, key='cf_r9')
        cf_r10 = st.slider('R10: Tinggi + Sulit Tidur + Kantuk', 0.1, 1.0, 0.95, 0.05, key='cf_r10')

    st.button('Reset Bobot CF Default', on_click=reset_cf, use_container_width=True)
    st.divider()
    st.markdown(f"""<div class="sidebar-note">{icon('check-shield', 18)}
        <span>Model produksi aktif: <b>Bagging Classifier</b> terintegrasi dengan 10 aturan produksi <code>IF-THEN</code>.</span></div>""", unsafe_allow_html=True)

st.radio(
    'Pilih Profil Simulasi Cepat atau Isi Manual:',
    ['Input Manual', 'Begadang Tugas & Kuliah Pagi', 'Insomnia & Ketergantungan Kafein', 'Pola Tidur Sehat'],
    horizontal=True,
    key='preset_kasus',
    on_change=terapkan_preset
)

col1, col2 = st.columns(2, gap='medium')

with col1:
    with st.container(border=True):
        st.markdown(f"""<div class="section-tag"><span class="num">1</span>
            <span class="ic">{icon('battery', 19)}</span>
            <span class="jakarta" style="font-weight:800; font-size:1.05rem;">Data Pola Tidur &amp; Gaya Hidup</span></div>""", unsafe_allow_html=True)
        st.caption('Parameter numerik untuk klasifikasi model Machine Learning.')
        durasi_tidur = st.number_input('Rata-rata durasi tidur per malam (jam)', min_value=2.0, max_value=14.0, step=0.5, key='durasi')
        kualitas_tidur = st.slider('Kualitas tidur subjektif (1 = Sangat Buruk, 5 = Sangat Baik)', 1, 5, key='kualitas')
        tingkat_stres = st.slider('Tingkat stres perkuliahan/tugas (1 = Rendah, 5 = Sangat Tinggi)', 1, 5, key='stres')
        aktivitas_fisik = st.selectbox('Durasi aktivitas fisik/olahraga per hari (menit)', [0, 15, 30, 45, 60], key='aktivitas')
        screen_time = st.selectbox('Durasi menatap layar HP/laptop sebelum tidur (jam)', [0.5, 1.0, 2.0, 3.0, 4.0], key='screen')
        kafein_harian = st.selectbox('Konsumsi minuman berkafein per hari (gelas)', [0, 1, 2, 3], key='kafein')

with col2:
    with st.container(border=True):
        st.markdown(f"""<div class="section-tag"><span class="num">2</span>
            <span class="ic">{icon('moon-dots', 19)}</span>
            <span class="jakarta" style="font-weight:800; font-size:1.05rem;">Kebiasaan Akademik &amp; Gejala</span></div>""", unsafe_allow_html=True)
        st.caption('Fakta kontekstual untuk mesin inferensi Forward Chaining - CF.')
        f04_label = st.selectbox('Jadwal kuliah pagi (<= 08.00 WITA) minimal 3x/minggu', list_opsi_cf, key='f04')
        f05_label = st.selectbox('Begadang mengerjakan tugas/proyek lewat pukul 00.00 WITA', list_opsi_cf, key='f05')
        f06_label = st.selectbox('Mengalami kantuk berat atau sulit fokus saat kuliah di kelas', list_opsi_cf, key='f06')
        f07_label = st.selectbox('Sulit memulai tidur (> 30 menit) atau sering terbangun tengah malam', list_opsi_cf, key='f07')
        f08_label = st.selectbox('Mengonsumsi kopi/minuman berkafein di atas pukul 16.00 WITA', list_opsi_cf, key='f08')

analisis_klik = st.button('Jalankan Analisis Risiko & Rekomendasi Intervensi', type='primary', use_container_width=True)

if not analisis_klik:
    st.markdown(f"""<div class="hint-box">{icon('chevron-right', 16)}
        Lengkapi data di atas, lalu klik tombol untuk melihat hasil klasifikasi dan rekomendasi.</div>""", unsafe_allow_html=True)

if analisis_klik:
    input_df = pd.DataFrame([{
        'durasi_tidur': durasi_tidur,
        'kualitas_tidur': kualitas_tidur,
        'tingkat_stres': tingkat_stres,
        'aktivitas_fisik': aktivitas_fisik,
        'screen_time': screen_time,
        'kafein_harian': kafein_harian
    }])

    input_scaled = scaler.transform(input_df)
    pred_kelas = model.predict(input_scaled)[0]
    proba = model.predict_proba(input_scaled)[0]
    kelas_list = list(model.classes_)
    prob_dict = dict(zip(kelas_list, proba))
    cf_ml = float(prob_dict[pred_kelas])

    f01 = cf_ml if pred_kelas == 'Risiko Rendah' else 0.0
    f02 = cf_ml if pred_kelas == 'Risiko Sedang' else 0.0
    f03 = cf_ml if pred_kelas == 'Risiko Tinggi' else 0.0

    f04 = opsi_cf[f04_label]
    f05 = opsi_cf[f05_label]
    f06 = opsi_cf[f06_label]
    f07 = opsi_cf[f07_label]
    f08 = opsi_cf[f08_label]
    not_f05 = round(1.0 - f05, 2)

    rules = [
        ('R1', f01 > 0 and not_f05 > 0, min(f01, not_f05), cf_r1, 'K1: Pertahankan Pola Sehat', 'Pertahankan jadwal tidur konsisten 7-8 jam per malam dan rutinitas aktivitas fisik harian.'),
        ('R2', f01 > 0 and f05 > 0, min(f01, f05), cf_r2, 'K2: Pencegahan Dini', 'Terapkan manajemen waktu tugas (time-blocking) agar begadang tidak menjadi pola permanen.'),
        ('R3', f02 > 0 and f08 > 0, min(f02, f08), cf_r3, 'K3: Restriksi Stimulan & Layar', 'Hentikan konsumsi kafein minimal 6 jam sebelum tidur dan aktifkan filter cahaya biru gawai.'),
        ('R4', f02 > 0 and f04 > 0, min(f02, f04), cf_r4, 'K3: Restriksi Stimulan & Layar', 'Majukan jam tidur secara bertahap 30 menit lebih awal untuk menyesuaikan jadwal kuliah 07.30/08.00 WITA.'),
        ('R5', f02 > 0 and f06 > 0, min(f02, f06), cf_r5, 'K4: Pemulihan Ritme Sirkadian', 'Lakukan power nap maksimal 20 menit di siang hari dan hindari tidur sore berkepanjangan.'),
        ('R6', f02 > 0 and f07 > 0, min(f02, f07), cf_r6, 'K4: Pemulihan Ritme Sirkadian', 'Terapkan teknik relaksasi pernapasan (4-7-8 breathing) dan hindari penggunaan gawai di tempat tidur.'),
        ('R7', f03 > 0 and f05 > 0 and f04 > 0, min(f03, f05, f04), cf_r7, 'K5: Intervensi Jadwal Intensif', 'Restrukturisasi beban kerja malam hari dan terapkan sleep hygiene ketat karena terjadi defisit tidur akut.'),
        ('R8', f03 > 0 and f07 > 0, min(f03, f07), cf_r8, 'K5: Intervensi Jadwal Intensif', 'Catat jurnal tidur selama 7 hari untuk mengidentifikasi pemicu insomnia dan kurangi aktivitas berat malam hari.'),
        ('R9', f03 > 0 and f06 > 0 and f08 > 0, min(f03, f06, f08), cf_r9, 'K5: Intervensi Jadwal Intensif', 'Hentikan siklus ketergantungan kafein malam untuk mengompensasi kantuk siang hari.'),
        ('R10', f03 > 0 and f07 > 0 and f06 > 0, min(f03, f07, f06), cf_r10, 'K6: Rujukan Konsultasi Medis', 'Disarankan berkonsultasi dengan tenaga medis atau layanan kesehatan kampus untuk evaluasi gangguan tidur lebih lanjut.')
    ]

    aturan_aktif = []
    kategori_cf = {}
    rekomendasi_list = []

    for kode, kondisi, cf_prem, cf_pak, kategori, saran in rules:
        nilai_cf = cf_prem * cf_pak
        if kondisi and nilai_cf > 0:
            aturan_aktif.append({
                'Aturan': kode,
                'Kategori Intervensi': kategori,
                'CF Premis': f'{cf_prem:.2f}',
                'CF Pakar': f'{cf_pak:.2f}',
                'CF Aturan': f'{nilai_cf*100:.2f}%',
                'Tindakan': saran
            })
            if kategori not in kategori_cf:
                kategori_cf[kategori] = nilai_cf
            else:
                kategori_cf[kategori] = kategori_cf[kategori] + nilai_cf * (1.0 - kategori_cf[kategori])
            if (kategori, saran) not in rekomendasi_list:
                rekomendasi_list.append((kategori, saran))

    st.divider()

    css_kelas = 'status-rendah' if pred_kelas == 'Risiko Rendah' else ('status-sedang' if pred_kelas == 'Risiko Sedang' else 'status-tinggi')
    status_icon = 'check-shield' if pred_kelas == 'Risiko Rendah' else ('eye-tired' if pred_kelas == 'Risiko Sedang' else 'alert')
    st.markdown(f"""
    <div class="status-banner {css_kelas}">
        <div class="ic">{icon(status_icon, 22)}</div>
        <div>
            <div class="status-eyebrow">Hasil Skrining Terintegrasi</div>
            <div class="status-title jakarta">{pred_kelas} &middot; Keyakinan Model {cf_ml*100:.2f}%</div>
            <div class="status-desc">Fakta utama diteruskan ke mesin inferensi Forward Chaining dan memicu <b>{len(aturan_aktif)} aturan pakar</b>.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    kat_utama, kat_utama_val = (max(kategori_cf, key=kategori_cf.get), None)
    if kategori_cf:
        kat_utama_val = kategori_cf[kat_utama]

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f"""<div class="stat-card"><div class="ic">{icon('brain', 18)}</div>
            <div class="label">Klasifikasi Machine Learning</div>
            <div class="value">{pred_kelas}</div>
            <div class="sub">Probabilitas {cf_ml*100:.2f}%</div></div>""", unsafe_allow_html=True)
    with m2:
        if kategori_cf:
            st.markdown(f"""<div class="stat-card"><div class="ic">{icon('shield', 18)}</div>
                <div class="label">Keputusan Sistem Pakar (CF)</div>
                <div class="value">{kat_utama.split(':')[0]}</div>
                <div class="sub">Keyakinan gabungan {kat_utama_val*100:.2f}%</div></div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="stat-card"><div class="ic">{icon('shield', 18)}</div>
                <div class="label">Keputusan Sistem Pakar (CF)</div>
                <div class="value">Normal</div>
                <div class="sub">Tidak ada aturan tambahan</div></div>""", unsafe_allow_html=True)
    with m3:
        st.markdown(f"""<div class="stat-card"><div class="ic">{icon('cycle', 18)}</div>
            <div class="label">Aturan IF-THEN Terpicu</div>
            <div class="value">{len(aturan_aktif)} / 10</div>
            <div class="sub">Forward Chaining aktif</div></div>""", unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        st.markdown('**Distribusi Probabilitas Tiga Kelas Risiko (Output Model ML)**')
        bar_colors = {'Risiko Rendah': 'var(--success)', 'Risiko Sedang': 'var(--warning)', 'Risiko Tinggi': 'var(--danger)'}
        rows_html = ""
        for nama_k in ['Risiko Rendah', 'Risiko Sedang', 'Risiko Tinggi']:
            val_p = float(prob_dict.get(nama_k, 0.0)) * 100
            rows_html += f"""<div class="prob-row">
                <div class="prob-head"><span class="name">{nama_k}</span><span class="val">{val_p:.2f}%</span></div>
                <div class="prob-track"><div class="prob-fill" style="width:{val_p}%; background:{bar_colors[nama_k]};"></div></div>
            </div>"""
        st.markdown(rows_html, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([
        'Rekomendasi Intervensi Personal',
        'Jejak Penalaran Forward Chaining & CF',
        'Performa & Grafik Evaluasi Model'
    ])

    with tab1:
        if rekomendasi_list:
            for idx, (kat_rec, teks_rec) in enumerate(rekomendasi_list, 1):
                ic_name, ic_color = KATEGORI_META.get(kat_rec, ('shield', 'var(--accent)'))
                st.markdown(f"""
                <div class="rec-card" style="--rec-color:{ic_color};">
                    <div class="ic">{icon(ic_name, 17)}</div>
                    <div>
                        <div class="rec-label">Rekomendasi #{idx} &middot; {kat_rec}</div>
                        <div class="rec-text">{teks_rec}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success('Pola tidur dan kebiasaan akademik Anda tergolong seimbang. Pertahankan durasi tidur 7-8 jam per malam.')

        if kategori_cf:
            st.markdown('**Rekapitulasi Tingkat Keyakinan per Kategori Intervensi (CF Gabungan Paralel):**')
            df_kat = pd.DataFrame([
                {'Kategori Intervensi': k, 'Nilai CF Gabungan': f'{v*100:.2f}%'}
                for k, v in sorted(kategori_cf.items(), key=lambda x: x[1], reverse=True)
            ])
            st.dataframe(df_kat, use_container_width=True, hide_index=True)

    with tab2:
        if aturan_aktif:
            st.dataframe(pd.DataFrame(aturan_aktif), use_container_width=True, hide_index=True)
            st.caption('Rumus perhitungan: CF Aturan = min(CF Premis) x CF Pakar | CF Gabungan = CF1 + CF2 x (1 - CF1).')
        else:
            st.info('Tidak ada aturan kontekstual tambahan yang aktif pada kombinasi masukan ini.')

    with tab3:
        g1, g2 = st.columns(2)
        ada_grafik = False
        if os.path.exists('grafik_perbandingan_ml.png'):
            ada_grafik = True
            with g1:
                st.image('grafik_perbandingan_ml.png', caption='Perbandingan Metrik Evaluasi Model (500 Sampel)', use_container_width=True)
        if os.path.exists('grafik_confusion_matrix.png'):
            ada_grafik = True
            with g2:
                st.image('grafik_confusion_matrix.png', caption='Confusion Matrix Model Terbaik', use_container_width=True)
        if not ada_grafik:
            st.info('Grafik evaluasi model belum tersedia di folder aplikasi.')

    st.warning('Catatan Etika: Hasil sistem ini merupakan instrumen skrining edukatif awal dan bukan pengganti diagnosis dokter atau tenaga medis profesional.')