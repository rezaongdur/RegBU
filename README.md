# DocGen Bisnis Pro (Kwitansi, Invoice, Surat Jalan PDF)

## Fitur Utama
- **Master Data Perusahaan:** Simpan profil perusahaan, pimpinan, Kop Atas, Kop Bawah, Tanda Tangan PNG, dan Stempel PNG ke SQLite.
- **Spreadsheet Grid Ala Excel:** Input rincian barang/jasa dengan navigasi tombol panah/Enter, *Formula Bar*, kalkulasi otomatis per baris & Grand Total real-time, serta dukungan **Copy-Paste massal langsung dari Microsoft Excel / Google Sheets** (`Ctrl+C` -> `Ctrl+V`).
- **12 Desain PDF Siap Cetak:** 4 variasi desain untuk masing-masing Kwitansi, Invoice, dan Surat Jalan.

## Cara Menjalankan
1. Pastikan **GTK3 Runtime for Windows (64-bit)** sudah terinstal dan masuk ke PATH (dibutuhkan oleh WeasyPrint).
2. Jalankan `start.bat` (Windows) atau jalankan perintah manual di terminal:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
3. Buka browser dan akses `http://127.0.0.1:5000`.
