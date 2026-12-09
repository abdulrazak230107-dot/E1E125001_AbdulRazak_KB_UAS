import pandas as pd
import numpy as np
import joblib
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

for name, model in models.items():
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring='f1_macro')
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    prec, rec, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='macro')
    cm = confusion_matrix(y_test, y_pred, labels=['Risiko Rendah', 'Risiko Sedang', 'Risiko Tinggi'])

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