# ANALISIS-MEDICAL-FRAUD-
# Medical Claim Fraud & Anomaly Monitor: Validasi Data, Cross-Matching & Antrean Audit Klaim Rawat Jalan

Aplikasi pemantauan validasi data, rekonsiliasi lintas sumber (*cross-data matching*), deteksi anomali transaksi klaim kesehatan, serta antrean tindakan audit berbasis Python dan Streamlit.

## Problem Utama
- **Volume Besar & Dominasi Nilai Outlier:** Pada 517.737 klaim rawat jalan (133.980 peserta `BeneID` dan 5.012 `Provider` dengan total penggantian 148.246.120 dan median 80), sebanyak 78.375 klaim *outlier* (>440) menyumbang 71,71% (106.314.050) dari total biaya sehingga pemeriksaan manual seluruh transaksi tidak efisien.
- **Celah Kelengkapan Data & Pola Transaksi Berisiko:** Ditemukan 10.453 klaim tanpa diagnosis utama (`ClmDiagnosisCode_1`), 1.396 klaim tanpa `AttendingPhysician`, 19.568 klaim bernilai penggantian 0, 218 klaim berulang pada hari yang sama, serta 338 klaim dengan frekuensi >=6 kali per bulan.

## Hasil Utama
- **Sistem Audit & Observabilitas Terpadu:** Mengotomatiskan validasi kelengkapan data, *cross-data matching* (dengan file referensi eksternal atau simulasi master peserta/tarif/lokasi), skoring risiko (`Tinggi`, `Menengah`, `Normal`), pencarian cepat `ClaimID`/`BeneID`/`Provider`, panel *Perlu Tindakan*, serta ekspor laporan audit CSV (`medical_claims_audit_report.csv`).
- **Prioritas Investigasi Terukur:** Memetakan penyedia layanan dengan konsentrasi nilai penggantian terbesar (seperti `PRV51459`, `PRV53797`, dan `PRV51574`) serta mengelompokkan transaksi anomali ke antrean audit siap tindak lanjut.

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run medical_fraud_app.py
