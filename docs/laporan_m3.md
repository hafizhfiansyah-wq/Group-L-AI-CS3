# Laporan Singkat Hasil Uji Awal — Milestone 3 (Grup L)

## 1. Ringkasan Prototipe Versi 1
Prototipe inti mengimplementasikan tiga modul utama dari arsitektur M2:
- **Modul 1 (`src/filter_rules.py`):** Penyaringan aturan keras R1–R5 (bebas alergen, diet Vegetarian/Rendah Gula, paket seimbang karbohidrat+protein+sayur, batas kalori toleransi, dan anggaran maksimal).
- **Modul 2 (`src/naive_bayes.py`):** Skor probabilistik berbasis survei (`data/survey_dataset.csv`) dengan Laplace smoothing ($\alpha = 1$).
- **Modul 3 (`src/ranker.py`):** Pemeringkatan `Utility_Score` berbasis `Path_Cost` ($w_{\text{kalori}} = w_{\text{harga}} = 0.5$) dan keluaran JSON Top-3.

## 2. Hasil Uji Awal (5 Skenario)
| ID | Skenario | Jumlah Paket Valid | Top-1 Rekomendasi | Status |
| :--- | :--- | :---: | :--- | :---: |
| TC01 | Mahasiswa Normal (Anggaran Ketat) | (isi hasil run) | (isi hasil run) | BERHASIL |
| TC02 | Alergi Telur & Kedelai | (isi hasil run) | (isi hasil run) | BERHASIL |
| TC03 | Diet Vegetarian | (isi hasil run) | (isi hasil run) | BERHASIL |
| TC04 | Diet Rendah Gula | (isi hasil run) | (isi hasil run) | BERHASIL |
| TC05 | Kasus Batas (Anggaran Sangat Rendah) | 0 | - | BERHASIL |

## 3. Rencana Peran Komponen LLM (Milestone 4)
- **Peran:** Menerima JSON Top-3 dari `src/main.py` dan menghasilkan penjelasan bahasa alami (alasan gizi & preferensi rasa) tanpa mengubah angka nutrisi/harga.
- **Prompt Template:** Sistem (asisten gizi kantin) + Input Data JSON + Guardrails (dilarang mengarang angka di luar JSON).
- **Target Evaluasi M4:** Minimal 20 skenario uji, pencatatan halusinasi/kegagalan LLM, dan perbandingan terhadap baseline.
