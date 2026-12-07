# Data Compression Tools

Aplikasi GUI sederhana berbasis Python (Tkinter) untuk kompresi dan dekompresi file secara lossless. Proyek ini dibuat untuk tugas mata kuliah Sistem Berkas

- **Nama:** Taufiqurachman
- **NIM:** 251011401188
- **Kelas:** 03TPLP027

## Struktur File
- `main.py` — antarmuka GUI dan penghitung rasio ukuran serta waktu proses
- `huffman.py` — implementasi algoritma Huffman Coding manual (`.txt` ke `.huff`)
- `file_compressor.py` — kompresi file universal pakai modul `zlib` (semua format ke `.zcmp`)

## Cara Menjalankan
Pastikan Python 3 sudah terpasang, lalu jalankan perintah berikut di terminal:

```bash
git clone [https://github.com/tfq-rachman/data-compression-tools.git](https://github.com/tfq-rachman/data-compression-tools.git)
cd data-compression-tools
python main.py
