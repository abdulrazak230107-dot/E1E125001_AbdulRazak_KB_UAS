import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import BaggingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report

df = pd.read_csv('dataset_tidur_uho_500.csv')

fitur = ['durasi_tidur', 'kualitas_tidur', 'tingkat_stres', 'aktivitas_fisik', 'screen_time', 'kafein_harian']
X = df[fitur]
y = df['risiko_tidur']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Bagging Classifier': BaggingClassifier(
        estimator=DecisionTreeClassifier(random_state=42),
        n_estimators=50,
        random_state=42
    )
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
best_model = None
best_f1 = -1.0
best_name = ''
hasil_skor = {}
hasil_cm = {}

for name, model in models.items():
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1_macro')
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    prec, rec, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='macro')
    cm = confusion_matrix(y_test, y_pred, labels=['Risiko Rendah', 'Risiko Sedang', 'Risiko Tinggi'])

    hasil_skor[name] = [acc * 100, prec * 100, rec * 100, f1 * 100]
    hasil_cm[name] = cm

    print(f'=== {name} ===')
    print(f'5-Fold CV F1-Macro : {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})')
    print(f'Test Accuracy      : {acc:.4f}')
    print(f'Macro Precision    : {prec:.4f}')
    print(f'Macro Recall       : {rec:.4f}')
    print(f'Macro F1-Score     : {f1:.4f}')
    print('Confusion Matrix (Rendah, Sedang, Tinggi):')
    print(cm)
    print(classification_report(y_test, y_pred))

    if f1 > best_f1:
        best_f1 = f1
        best_model = model
        best_name = name

joblib.dump(best_model, 'model_tidur.pkl')
joblib.dump(scaler, 'scaler.pkl')
print(f'Model terbaik disimpan: {best_name} (F1-Macro: {best_f1:.4f})')

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#CBD5E1'

metrik = ['Accuracy', 'Macro Precision', 'Macro Recall', 'Macro F1-Score']
x = np.arange(len(metrik))
width = 0.35

fig, ax = plt.subplots(figsize=(8, 4.8), dpi=300)
rects1 = ax.bar(x - width/2, hasil_skor['Logistic Regression'], width, label='Logistic Regression', color='#0D9488')
rects2 = ax.bar(x + width/2, hasil_skor['Bagging Classifier'], width, label='Bagging Classifier', color='#1E3A8A')

ax.set_ylabel('Persentase (%)', fontsize=12, fontweight='bold')
ax.set_title('Perbandingan Performa Model Machine Learning (Data Uji)', fontsize=13, fontweight='bold', pad=14)
ax.set_xticks(x)
ax.set_xticklabels(metrik, fontsize=11, fontweight='bold')
ax.set_ylim(50, 95)
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.legend(frameon=True, fontsize=10, loc='upper right')

for rect in rects1:
    h = rect.get_height()
    ax.annotate(f'{h:.2f}%', xy=(rect.get_x() + rect.get_width()/2, h),
                xytext=(0, 4), textcoords='offset points', ha='center', fontsize=9.5, fontweight='bold', color='#0F766E')
for rect in rects2:
    h = rect.get_height()
    ax.annotate(f'{h:.2f}%', xy=(rect.get_x() + rect.get_width()/2, h),
                xytext=(0, 4), textcoords='offset points', ha='center', fontsize=9.5, fontweight='bold', color='#1E3A8A')

plt.tight_layout()
plt.savefig('grafik_perbandingan_ml.png', dpi=300)
plt.close()

cm_terbaik = hasil_cm[best_name]
kelas = ['Rendah', 'Sedang', 'Tinggi']

fig, ax = plt.subplots(figsize=(5.5, 4.8), dpi=300)
im = ax.imshow(cm_terbaik, cmap='Blues')

ax.set_xticks(np.arange(len(kelas)))
ax.set_yticks(np.arange(len(kelas)))
ax.set_xticklabels(kelas, fontsize=11, fontweight='bold')
ax.set_yticklabels(kelas, fontsize=11, fontweight='bold')
ax.set_xlabel('Label Prediksi Model', fontsize=11, fontweight='bold', labelpad=8)
ax.set_ylabel('Label Aktual', fontsize=11, fontweight='bold', labelpad=8)
ax.set_title(f'Confusion Matrix: {best_name}', fontsize=12, fontweight='bold', pad=12)

for i in range(len(kelas)):
    for j in range(len(kelas)):
        warna_teks = 'white' if cm_terbaik[i, j] > (cm_terbaik.max() / 2) else '#0F172A'
        ax.text(j, i, str(cm_terbaik[i, j]), ha='center', va='center', color=warna_teks, fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('grafik_confusion_matrix.png', dpi=300)
plt.close()