import streamlit as st
import numpy as np
import pandas as pd
import joblib

st.set_page_config(page_title='Skrining Gangguan Tidur UHO', layout='wide')

model = joblib.load('model_tidur.pkl')
scaler = joblib.load('scaler.pkl')

st.title('Sistem Skrining Risiko Gangguan Tidur Mahasiswa UHO')
st.caption('Integrasi Machine Learning dan Forward Chaining - Certainty Factor | E1E125001 - Abdul Razak')

with st.sidebar:
    st.header('Parameter Bobot CF Pakar')
    st.caption('Ubah nilai bobot aturan untuk pengujian sensitivitas sistem:')
    cf_r1 = st.slider('CF R1 (Rendah + Tidak Begadang)', 0.1, 1.0, 0.90, 0.05)
    cf_r2 = st.slider('CF R2 (Rendah + Begadang Tugas)', 0.1, 1.0, 0.75, 0.05)
    cf_r3 = st.slider('CF R3 (Sedang + Kafein Sore/Malam)', 0.1, 1.0, 0.80, 0.05)
    cf_r4 = st.slider('CF R4 (Sedang + Kuliah Pagi)', 0.1, 1.0, 0.80, 0.05)
    cf_r5 = st.slider('CF R5 (Sedang + Kantuk Berat)', 0.1, 1.0, 0.85, 0.05)
    cf_r6 = st.slider('CF R6 (Sedang + Sulit Tidur)', 0.1, 1.0, 0.80, 0.05)
    cf_r7 = st.slider('CF R7 (Tinggi + Begadang + Kuliah Pagi)', 0.1, 1.0, 0.90, 0.05)
    cf_r8 = st.slider('CF R8 (Tinggi + Sulit Tidur)', 0.1, 1.0, 0.85, 0.05)
    cf_r9 = st.slider('CF R9 (Tinggi + Kantuk + Kafein)', 0.1, 1.0, 0.85, 0.05)
    cf_r10 = st.slider('CF R10 (Tinggi + Sulit Tidur + Kantuk)', 0.1, 1.0, 0.95, 0.05)

opsi_cf = {
    'Tidak Pernah': 0.0,
    'Jarang (1-2x/minggu)': 0.4,
    'Sering (3-4x/minggu)': 0.7,
    'Selalu (Hampir tiap hari)': 1.0
}

col1, col2 = st.columns(2)

with col1:
    st.subheader('1. Data Pola Tidur & Gaya Hidup (Input ML)')
    durasi_tidur = st.number_input('Rata-rata durasi tidur per malam (jam)', min_value=2.0, max_value=14.0, value=6.0, step=0.5)
    kualitas_tidur = st.slider('Kualitas tidur subjektif (1 = Sangat Buruk, 5 = Sangat Baik)', 1, 5, 3)
    tingkat_stres = st.slider('Tingkat stres perkuliahan/tugas (1 = Sangat Rendah, 5 = Sangat Tinggi)', 1, 5, 3)
    aktivitas_fisik = st.selectbox('Durasi aktivitas fisik/olahraga per hari (menit)', [0, 15, 30, 45, 60], index=1)
    screen_time = st.selectbox('Durasi menatap layar HP/laptop sebelum tidur (jam)', [0.5, 1.0, 2.0, 3.0, 4.0], index=2)
    kafein_harian = st.selectbox('Konsumsi minuman berkafein per hari (gelas)', [0, 1, 2, 3], index=1)

with col2:
    st.subheader('2. Kebiasaan Akademik & Gejala (Input Aturan CF)')
    f04_label = st.selectbox('Jadwal kuliah pagi (<= 08.00 WITA) minimal 3x/minggu', list(opsi_cf.keys()), index=2)
    f05_label = st.selectbox('Begadang mengerjakan tugas/proyek lewat pukul 00.00 WITA', list(opsi_cf.keys()), index=2)
    f06_label = st.selectbox('Mengalami kantuk berat atau sulit fokus saat kuliah di kelas', list(opsi_cf.keys()), index=1)
    f07_label = st.selectbox('Sulit memulai tidur (> 30 menit) atau sering terbangun tengah malam', list(opsi_cf.keys()), index=1)
    f08_label = st.selectbox('Mengonsumsi kopi/minuman berkafein di atas pukul 16.00 WITA', list(opsi_cf.keys()), index=1)

if st.button('Analisis Risiko & Rekomendasi Intervensi', type='primary'):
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
    cf_ml = float(proba[kelas_list.index(pred_kelas)])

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
        ('R1', f01 > 0 and not_f05 > 0, min(f01, not_f05) * cf_r1, 'K1: Pertahankan Pola Sehat', 'Pertahankan jadwal tidur konsisten 7-8 jam per malam dan rutinitas fisik harian.'),
        ('R2', f01 > 0 and f05 > 0, min(f01, f05) * cf_r2, 'K2: Pencegahan Dini', 'Terapkan manajemen waktu tugas (time-blocking) agar begadang tidak menjadi pola permanen.'),
        ('R3', f02 > 0 and f08 > 0, min(f02, f08) * cf_r3, 'K3: Restriksi Stimulan & Layar', 'Hentikan konsumsi kafein minimal 6 jam sebelum tidur dan aktifkan filter cahaya biru gawai.'),
        ('R4', f02 > 0 and f04 > 0, min(f02, f04) * cf_r4, 'K3: Restriksi Stimulan & Layar', 'Majukan jam tidur secara bertahap 30 menit lebih awal untuk menyesuaikan jadwal kuliah 07.30/08.00 WITA.'),
        ('R5', f02 > 0 and f06 > 0, min(f02, f06) * cf_r5, 'K4: Pemulihan Ritme Sirkadian', 'Lakukan power nap maksimal 20 menit di siang hari dan hindari tidur sore berkepanjangan.'),
        ('R6', f02 > 0 and f07 > 0, min(f02, f07) * cf_r6, 'K4: Pemulihan Ritme Sirkadian', 'Terapkan teknik relaksasi pernapasan (4-7-8 breathing) dan hindari penggunaan HP di tempat tidur.'),
        ('R7', f03 > 0 and f05 > 0 and f04 > 0, min(f03, f05, f04) * cf_r7, 'K5: Intervensi Jadwal Intensif', 'Restrukturisasi beban kerja malam hari dan terapkan sleep hygiene ketat karena terjadi defisit tidur akut.'),
        ('R8', f03 > 0 and f07 > 0, min(f03, f07) * cf_r8, 'K5: Intervensi Jadwal Intensif', 'Catat jurnal tidur selama 7 hari untuk mengidentifikasi pemicu insomnia dan kurangi aktivitas berat malam hari.'),
        ('R9', f03 > 0 and f06 > 0 and f08 > 0, min(f03, f06, f08) * cf_r9, 'K5: Intervensi Jadwal Intensif', 'Hentikan siklus ketergantungan kafein malam untuk mengompensasi kantuk siang hari.'),
        ('R10', f03 > 0 and f07 > 0 and f06 > 0, min(f03, f07, f06) * cf_r10, 'K6: Rujukan Konsultasi Medis', 'Disarankan berkonsultasi dengan tenaga medis atau layanan kesehatan kampus untuk evaluasi gangguan tidur lebih lanjut.')
    ]

    aturan_aktif = []
    kategori_cf = {}
    rekomendasi_list = []

    for kode, kondisi, nilai_cf, kategori, saran in rules:
        if kondisi and nilai_cf > 0:
            aturan_aktif.append({'Aturan': kode, 'Kategori': kategori, 'CF Aturan': f'{nilai_cf*100:.2f}%', 'Rekomendasi': saran})
            if kategori not in kategori_cf:
                kategori_cf[kategori] = nilai_cf
            else:
                kategori_cf[kategori] = kategori_cf[kategori] + nilai_cf * (1.0 - kategori_cf[kategori])
            if saran not in rekomendasi_list:
                rekomendasi_list.append(saran)

    st.divider()
    res1, res2 = st.columns(2)
    with res1:
        st.metric('Hasil Klasifikasi Machine Learning', pred_kelas, f'Probabilitas Model: {cf_ml*100:.2f}%')
    with res2:
        if kategori_cf:
            kat_utama = max(kategori_cf, key=kategori_cf.get)
            st.metric('Keputusan Utama Sistem Pakar (CF Gabungan)', kat_utama, f'Tingkat Keyakinan: {kategori_cf[kat_utama]*100:.2f}%')
        else:
            st.info('Tidak ada aturan kontekstual tambahan yang terpicu.')

    if aturan_aktif:
        st.subheader('Detail Penalaran Forward Chaining & Certainty Factor')
        st.dataframe(pd.DataFrame(aturan_aktif), use_container_width=True)
        st.subheader('Rekomendasi Tindakan Personal')
        for idx, rec in enumerate(rekomendasi_list, 1):
            st.write(f'{idx}. {rec}')

    st.warning('Catatan Etika: Hasil sistem ini merupakan skrining edukatif awal dan bukan pengganti diagnosis dokter atau tenaga medis profesional.')