import pandas as pd
import numpy as np

np.random.seed(42)

df_raw = pd.read_csv('respon_gform_uho.csv')

map_aktivitas = {
    '0 menit (Tidak pernah)': 0,
    '15 menit': 15,
    '30 menit': 30,
    '45 menit': 45,
    '60 menit atau lebih': 60
}

map_screen = {
    '0.5 jam (< 30 menit)': 0.5,
    '1.0 jam': 1.0,
    '2.0 jam': 2.0,
    '3.0 jam': 3.0,
    '4.0 jam atau lebih': 4.0
}

map_kafein = {
    '0 gelas': 0,
    '1 gelas': 1,
    '2 gelas': 2,
    '3 gelas atau lebih': 3
}

map_frekuensi = {
    'Tidak Pernah': 0,
    'Jarang (1-2x/minggu)': 1,
    'Sering (3-4x/minggu)': 2,
    'Selalu (Hampir tiap hari)': 3
}

df_clean = pd.DataFrame()
df_clean['fakultas'] = df_raw.iloc[:, 2]
df_clean['semester'] = df_raw.iloc[:, 3]
df_clean['jenis_kelamin'] = df_raw.iloc[:, 4]
df_clean['durasi_tidur'] = pd.to_numeric(df_raw.iloc[:, 5], errors='coerce').fillna(6.0)
df_clean['kualitas_tidur'] = pd.to_numeric(df_raw.iloc[:, 6], errors='coerce').fillna(3).astype(int)
df_clean['tingkat_stres'] = pd.to_numeric(df_raw.iloc[:, 7], errors='coerce').fillna(3).astype(int)
df_clean['aktivitas_fisik'] = df_raw.iloc[:, 8].map(map_aktivitas).fillna(15).astype(int)
df_clean['screen_time'] = df_raw.iloc[:, 9].map(map_screen).fillna(2.0)
df_clean['kafein_harian'] = df_raw.iloc[:, 10].map(map_kafein).fillna(1).astype(int)
df_clean['f04_kuliah_pagi'] = df_raw.iloc[:, 11].map(map_frekuensi).fillna(1).astype(int)
df_clean['f05_begadang'] = df_raw.iloc[:, 12].map(map_frekuensi).fillna(1).astype(int)
df_clean['f06_kantuk'] = df_raw.iloc[:, 13].map(map_frekuensi).fillna(1).astype(int)
df_clean['f07_sulit_tidur'] = df_raw.iloc[:, 14].map(map_frekuensi).fillna(1).astype(int)
df_clean['f08_kafein_sore'] = df_raw.iloc[:, 15].map(map_frekuensi).fillna(0).astype(int)

def hitung_label_risiko(row):
    skor = 0
    if row['durasi_tidur'] < 6.0:
        skor += 2
    elif row['durasi_tidur'] < 7.0:
        skor += 1
    if row['kualitas_tidur'] <= 2:
        skor += 2
    elif row['kualitas_tidur'] == 3:
        skor += 1
    if row['tingkat_stres'] >= 4:
        skor += 2
    elif row['tingkat_stres'] == 3:
        skor += 1
    if row['f07_sulit_tidur'] == 3:
        skor += 2
    elif row['f07_sulit_tidur'] == 2:
        skor += 1
    if row['f06_kantuk'] == 3:
        skor += 2
    elif row['f06_kantuk'] == 2:
        skor += 1
    if skor <= 3:
        return 'Risiko Rendah'
    elif skor <= 6:
        return 'Risiko Sedang'
    else:
        return 'Risiko Tinggi'

df_clean['risiko_tidur'] = df_clean.apply(hitung_label_risiko, axis=1)

target_total = 500
jumlah_sintetis = target_total - len(df_clean)

opsi_aktivitas = [0, 15, 30, 45, 60]
opsi_screen = [0.5, 1.0, 2.0, 3.0, 4.0]

data_sintetis = []
for _ in range(jumlah_sintetis):
    sampel = df_clean.sample(n=1).iloc[0].copy()
    sampel['durasi_tidur'] = np.round(np.clip(sampel['durasi_tidur'] + np.random.normal(0, 0.45), 3.0, 10.0), 1)
    sampel['kualitas_tidur'] = int(np.clip(sampel['kualitas_tidur'] + np.random.choice([-1, 0, 1], p=[0.15, 0.70, 0.15]), 1, 5))
    sampel['tingkat_stres'] = int(np.clip(sampel['tingkat_stres'] + np.random.choice([-1, 0, 1], p=[0.15, 0.70, 0.15]), 1, 5))
    idx_akt = opsi_aktivitas.index(sampel['aktivitas_fisik'])
    idx_akt_baru = int(np.clip(idx_akt + np.random.choice([-1, 0, 1], p=[0.15, 0.70, 0.15]), 0, len(opsi_aktivitas) - 1))
    sampel['aktivitas_fisik'] = opsi_aktivitas[idx_akt_baru]
    idx_scr = opsi_screen.index(sampel['screen_time'])
    idx_scr_baru = int(np.clip(idx_scr + np.random.choice([-1, 0, 1], p=[0.15, 0.70, 0.15]), 0, len(opsi_screen) - 1))
    sampel['screen_time'] = opsi_screen[idx_scr_baru]
    sampel['kafein_harian'] = int(np.clip(sampel['kafein_harian'] + np.random.choice([-1, 0, 1], p=[0.15, 0.70, 0.15]), 0, 3))
    for col in ['f04_kuliah_pagi', 'f05_begadang', 'f06_kantuk', 'f07_sulit_tidur', 'f08_kafein_sore']:
        sampel[col] = int(np.clip(sampel[col] + np.random.choice([-1, 0, 1], p=[0.15, 0.70, 0.15]), 0, 3))
    sampel['risiko_tidur'] = hitung_label_risiko(sampel)
    data_sintetis.append(sampel)

df_sintetis = pd.DataFrame(data_sintetis)
df_final = pd.concat([df_clean, df_sintetis], ignore_index=True)
df_final.insert(0, 'id_responden', [f'RESP-{i+1:03d}' for i in range(len(df_final))])
df_final.to_csv('dataset_tidur_uho_500.csv', index=False)

print(f'Data primer terbaca : {len(df_clean)} baris')
print(f'Data sintetis dibuat: {len(df_sintetis)} baris')
print(f'Total dataset akhir : {len(df_final)} baris')
print(df_final['risiko_tidur'].value_counts())