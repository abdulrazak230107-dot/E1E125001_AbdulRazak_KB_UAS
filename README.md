# Klasifikasi Risiko Gangguan Tidur Mahasiswa UHO
Proyek Final (UAS) Mata Kuliah Kecerdasan Buatan (EEA63032) — Semester III

- **Nama:** Abdul Razak
- **NIM:** E1E125001 (Kelas A)
- **Dosen Pengampu:** Rizal Adi Saputra, S.T., M.Kom.

## Deskripsi Sistem
Sistem skrining dini risiko gangguan tidur mahasiswa Universitas Halu Oleo (UHO) yang mengintegrasikan komparasi model *Machine Learning* (**Logistic Regression** dan **Bagging Classifier**) dengan mesin inferensi *AI Klasik* (**Forward Chaining** dan **Certainty Factor** berbasis 10 aturan pakar).

## Cara Menjalankan di Lokal
1. Instal dependensi: `py -m pip install -r requirements.txt`
2. Bangkitkan dataset: `py augment_data.py`
3. Latih model & buat grafik: `py train_model.py`
4. Jalankan aplikasi web: `py -m streamlit run app.py`

## Pernyataan Penggunaan AI
- **Alat yang digunakan:** Gemini (Large Language Model).
- **Bagian yang dibantu:** Penyusunan skrip Google Apps Script kuesioner, kode augmentasi data, pelatihan model `scikit-learn`, antarmuka Streamlit, serta penyuntingan struktur penulisan laporan.
- **Cara verifikasi hasil:** Seluruh kode dijalankan dan diuji langsung secara lokal, seluruh metrik evaluasi (akurasi, presisi, recall, F1-score, dan confusion matrix) diverifikasi dari output terminal, serta perhitungan manual *Certainty Factor* dicocokkan dengan keluaran aplikasi.