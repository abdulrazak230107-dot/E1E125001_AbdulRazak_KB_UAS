import os
import streamlit as st
import numpy as np
import pandas as pd
import joblib

st.set_page_config(
    page_title='Skrining Gangguan Tidur UHO',
    page_icon='🌙',
    layout='wide',
    initial_sidebar_state='expanded'
)

st.markdown("""
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #0D9488 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.15);
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        margin-bottom: 0.35rem;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #E2E8F0;
        margin-bottom: 1rem;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .hero-badge {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.25);
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        color: #F8FAFC;
    }
    .status-banner {
        padding: 1.25rem 1.5rem;
        border-radius: 14px;
        margin-bottom: 1rem;
        border-left: 6px solid;
    }
    .status-rendah {
        background-color: #ECFDF5;
        border-color: #10B981;
        color: #065F46;
    }
    .status-sedang {
        background-color: #FFFBEB;
        border-color: #F59E0B;
        color: #92400E;
    }
    .status-tinggi {
        background-color: #FEF2F2;
        border-color: #EF4444;
        color: #991B1B;
    }
    .rec-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0D9488;
        padding: 1rem 1.2rem;
        border-radius: 10px;
        margin-bottom: 0.75rem;
        color: #1E293B;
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

st.markdown("""
<div class="hero-box">
    <div class="hero-title">Sistem Skrining Dini Risiko Gangguan Tidur Mahasiswa UHO</div>
    <div class="hero-subtitle">Arsitektur Hibrida Machine Learning dan Penalaran Forward Chaining - Certainty Factor</div>
    <div class="badge-row">
        <span class="hero-badge">Abdul Razak (E1E125001)</span>
        <span class="hero-badge">Teknik Informatika UHO</span>
        <span class="hero-badge">500 Sampel (146 Primer UHO)</span>
        <span class="hero-badge">Anonim & Patuh UU PDP</span>
    </div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.subheader('Kalibrasi Bobot CF Pakar')
    st.caption('Sesuaikan nilai keyakinan pakar untuk pengujian sensitivitas aturan:')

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
    st.info('Model Produksi Aktif: **Bagging Classifier** terintegrasi 10 aturan produksi `IF-THEN`.')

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
        st.subheader('1. Data Pola Tidur & Gaya Hidup')
        st.caption('Parameter numerik untuk klasifikasi model Machine Learning')
        durasi_tidur = st.number_input('Rata-rata durasi tidur per malam (jam)', min_value=2.0, max_value=14.0, step=0.5, key='durasi')
        kualitas_tidur = st.slider('Kualitas tidur subjektif (1 = Sangat Buruk, 5 = Sangat Baik)', 1, 5, key='kualitas')
        tingkat_stres = st.slider('Tingkat stres perkuliahan/tugas (1 = Rendah, 5 = Sangat Tinggi)', 1, 5, key='stres')
        aktivitas_fisik = st.selectbox('Durasi aktivitas fisik/olahraga per hari (menit)', [0, 15, 30, 45, 60], key='aktivitas')
        screen_time = st.selectbox('Durasi menatap layar HP/laptop sebelum tidur (jam)', [0.5, 1.0, 2.0, 3.0, 4.0], key='screen')
        kafein_harian = st.selectbox('Konsumsi minuman berkafein per hari (gelas)', [0, 1, 2, 3], key='kafein')

with col2:
    with st.container(border=True):
        st.subheader('2. Kebiasaan Akademik & Gejala')
        st.caption('Fakta kontekstual untuk mesin inferensi Forward Chaining - CF')
        f04_label = st.selectbox('Jadwal kuliah pagi (<= 08.00 WITA) minimal 3x/minggu', list_opsi_cf, key='f04')
        f05_label = st.selectbox('Begadang mengerjakan tugas/proyek lewat pukul 00.00 WITA', list_opsi_cf, key='f05')
        f06_label = st.selectbox('Mengalami kantuk berat atau sulit fokus saat kuliah di kelas', list_opsi_cf, key='f06')
        f07_label = st.selectbox('Sulit memulai tidur (> 30 menit) atau sering terbangun tengah malam', list_opsi_cf, key='f07')
        f08_label = st.selectbox('Mengonsumsi kopi/minuman berkafein di atas pukul 16.00 WITA', list_opsi_cf, key='f08')

analisis_klik = st.button('Jalankan Analisis Risiko & Rekomendasi Intervensi', type='primary', use_container_width=True)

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
    st.markdown(f"""
    <div class="status-banner {css_kelas}">
        <div style="font-size:0.85rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em;">Hasil Skrining Terintegrasi</div>
        <div style="font-size:1.5rem; font-weight:800; margin:0.2rem 0;">{pred_kelas} (Keyakinan Model: {cf_ml*100:.2f}%)</div>
        <div style="font-size:0.95rem;">Fakta utama diteruskan ke mesin inferensi Forward Chaining dan memicu <b>{len(aturan_aktif)} aturan pakar</b>.</div>
    </div>
    """, unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric('Klasifikasi Machine Learning', pred_kelas, f'Probabilitas: {cf_ml*100:.2f}%')
    with m2:
        if kategori_cf:
            kat_utama = max(kategori_cf, key=kategori_cf.get)
            st.metric('Keputusan Sistem Pakar (CF)', kat_utama.split(':')[0], f'Keyakinan Gabungan: {kategori_cf[kat_utama]*100:.2f}%')
        else:
            st.metric('Keputusan Sistem Pakar (CF)', 'Normal', 'Tidak ada aturan tambahan')
    with m3:
        st.metric('Aturan IF-THEN Terpicu', f'{len(aturan_aktif)} dari 10 Aturan', 'Forward Chaining Aktif')

    with st.container(border=True):
        st.markdown('**Distribusi Probabilitas Tiga Kelas Risiko (Output Model ML)**')
        p1, p2, p3 = st.columns(3)
        for col_p, nama_k in zip([p1, p2, p3], ['Risiko Rendah', 'Risiko Sedang', 'Risiko Tinggi']):
            val_p = float(prob_dict.get(nama_k, 0.0))
            with col_p:
                st.write(f'{nama_k}: **{val_p*100:.2f}%**')
                st.progress(val_p)

    tab1, tab2, tab3 = st.tabs([
        'Rekomendasi Intervensi Personal',
        'Jejak Penalaran Forward Chaining & CF',
        'Performa & Grafik Evaluasi Model'
    ])

    with tab1:
        if rekomendasi_list:
            for idx, (kat_rec, teks_rec) in enumerate(rekomendasi_list, 1):
                st.markdown(f"""
                <div class="rec-card">
                    <div style="font-size:0.82rem; font-weight:700; color:#0F766E; margin-bottom:0.25rem;">REKOMENDASI #{idx} — {kat_rec}</div>
                    <div style="font-size:0.98rem;">{teks_rec}</div>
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
        if os.path.exists('grafik_perbandingan_ml.png'):
            with g1:
                st.image('grafik_perbandingan_ml.png', caption='Perbandingan Metrik Evaluasi Model (500 Sampel)', use_container_width=True)
        if os.path.exists('grafik_confusion_matrix.png'):
            with g2:
                st.image('grafik_confusion_matrix.png', caption='Confusion Matrix Model Terbaik', use_container_width=True)

    st.warning('Catatan Etika: Hasil sistem ini merupakan instrumen skrining edukatif awal dan bukan pengganti diagnosis dokter atau tenaga medis profesional.')