import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from file_compressor import compress_zlib, decompress_zlib
from huffman import compress_huffman, decompress_huffman


class DataCompressionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Compression Tools - Python")
        self.root.geometry("680x550")
        self.root.minsize(640, 520)
        self.root.resizable(True, True)

        self.is_fullscreen = False
        self._last_stats_width = 0

        self.selected_file = tk.StringVar()
        self.method_var = tk.StringVar(value="huffman")

        self.root.bind("<F11>", self._toggle_fullscreen)
        self.root.bind("<Escape>", self._exit_fullscreen)

        self._build_ui()

    def _toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)

    def _exit_fullscreen(self, event=None):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)

    def _on_stats_resize(self, event):
        if event.width != self._last_stats_width:
            self._last_stats_width = event.width
            self.lbl_output.config(wraplength=max(300, event.width - 30))

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill="both", expand=True)

        title_lbl = ttk.Label(
            main_frame,
            text="Data Compression Tools",
            font=("Segoe UI", 16, "bold")
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = ttk.Label(
            main_frame,
            text="Kompresi & Dekompresi File Menggunakan Huffman Coding dan Zlib (DEFLATE)",
            font=("Segoe UI", 9)
        )
        subtitle_lbl.pack(anchor="w", pady=(0, 15))

        file_frame = ttk.LabelFrame(main_frame, text=" 1. Pilih File Target ", padding=10)
        file_frame.pack(fill="x", pady=(0, 12))

        entry_file = ttk.Entry(file_frame, textvariable=self.selected_file)
        entry_file.pack(side="left", fill="x", expand=True, padx=(0, 8))

        btn_browse = ttk.Button(file_frame, text="Browse...", command=self._browse_file)
        btn_browse.pack(side="left")

        algo_frame = ttk.LabelFrame(main_frame, text=" 2. Pilih Metode Kompresi ", padding=10)
        algo_frame.pack(fill="x", pady=(0, 12))

        rb_huffman = ttk.Radiobutton(
            algo_frame,
            text="Huffman Coding (Khusus File Teks .txt -> .huff | Implementasi Algoritma)",
            variable=self.method_var,
            value="huffman"
        )
        rb_huffman.pack(anchor="w", pady=2)

        rb_zlib = ttk.Radiobutton(
            algo_frame,
            text="Zlib / DEFLATE (Semua Jenis File -> .zcmp | Kompresi Universal)",
            variable=self.method_var,
            value="zlib"
        )
        rb_zlib.pack(anchor="w", pady=2)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(0, 15))

        btn_compress = ttk.Button(
            btn_frame,
            text="Kompres File",
            command=self._handle_compress
        )
        btn_compress.pack(side="left", expand=True, fill="x", padx=(0, 5), ipady=5)

        btn_decompress = ttk.Button(
            btn_frame,
            text="Dekompres File",
            command=self._handle_decompress
        )
        btn_decompress.pack(side="left", expand=True, fill="x", padx=(5, 0), ipady=5)

        stats_frame = ttk.LabelFrame(main_frame, text=" 3. Statistik & Hasil Proses ", padding=12)
        stats_frame.pack(fill="both", expand=True)
        stats_frame.bind("<Configure>", self._on_stats_resize)

        self.lbl_status = ttk.Label(stats_frame, text="Status: Menunggu input file...", font=("Segoe UI", 9, "bold"))
        self.lbl_status.pack(anchor="w", pady=3)

        self.lbl_orig_size = ttk.Label(stats_frame, text="Ukuran Awal: -")
        self.lbl_orig_size.pack(anchor="w", pady=3)

        self.lbl_new_size = ttk.Label(stats_frame, text="Ukuran Hasil: -")
        self.lbl_new_size.pack(anchor="w", pady=3)

        self.lbl_ratio = ttk.Label(stats_frame, text="Rasio / Penghematan: -")
        self.lbl_ratio.pack(anchor="w", pady=3)

        self.lbl_time = ttk.Label(stats_frame, text="Waktu Eksekusi: -")
        self.lbl_time.pack(anchor="w", pady=3)

        self.lbl_output = ttk.Label(stats_frame, text="File Output: -", wraplength=580)
        self.lbl_output.pack(anchor="w", pady=3, fill="x")

    def _browse_file(self):
        file_path = filedialog.askopenfilename(title="Pilih File")
        if file_path:
            self.selected_file.set(file_path)
            if file_path.lower().endswith(".huff"):
                self.method_var.set("huffman")
            elif file_path.lower().endswith(".zcmp"):
                self.method_var.set("zlib")

    def _format_size(self, size_bytes):
        if size_bytes < 1024:
            return f"{size_bytes} Bytes"
        return f"{size_bytes:,} Bytes ({size_bytes / 1024:.2f} KB)"

    def _handle_compress(self):
        input_path = self.selected_file.get().strip()
        if not input_path or not os.path.exists(input_path):
            messagebox.showwarning("Peringatan", "Silakan pilih file yang valid terlebih dahulu.")
            return

        method = self.method_var.get()
        if method == "huffman" and not input_path.lower().endswith(".txt"):
            messagebox.showwarning(
                "Format Tidak Sesuai",
                "Metode Huffman pada aplikasi ini khusus untuk file teks (.txt).\n"
                "Gunakan metode Zlib / DEFLATE untuk jenis file lainnya."
            )
            return

        try:
            orig_size = os.path.getsize(input_path)
            start_time = time.perf_counter()

            if method == "huffman":
                output_path = compress_huffman(input_path)
            else:
                output_path = compress_zlib(input_path)

            elapsed_ms = (time.perf_counter() - start_time) * 1000
            new_size = os.path.getsize(output_path)

            saving = ((orig_size - new_size) / orig_size) * 100
            ratio = orig_size / new_size if new_size > 0 else 0

            self.lbl_status.config(text="Status: Kompresi Berhasil!", foreground="green")
            self.lbl_orig_size.config(text=f"Ukuran Awal: {self._format_size(orig_size)}")
            self.lbl_new_size.config(text=f"Ukuran Terkompresi: {self._format_size(new_size)}")
            self.lbl_ratio.config(
                text=f"Rasio Kompresi: {ratio:.2f}x | Penghematan Ruang: {saving:.2f}%"
            )
            self.lbl_time.config(text=f"Waktu Eksekusi: {elapsed_ms:.2f} ms")
            self.lbl_output.config(text=f"File Output: {output_path}")

        except Exception as e:
            self.lbl_status.config(text="Status: Terjadi Kesalahan", foreground="red")
            messagebox.showerror("Error", str(e))

    def _handle_decompress(self):
        input_path = self.selected_file.get().strip()
        if not input_path or not os.path.exists(input_path):
            messagebox.showwarning("Peringatan", "Silakan pilih file terkompresi (.huff / .zcmp).")
            return

        try:
            comp_size = os.path.getsize(input_path)
            start_time = time.perf_counter()

            if input_path.lower().endswith(".huff"):
                output_path = decompress_huffman(input_path)
            elif input_path.lower().endswith(".zcmp"):
                output_path = decompress_zlib(input_path)
            else:
                messagebox.showwarning(
                    "Format Tidak Didukung",
                    "Pilih file hasil kompresi berakhiran .huff atau .zcmp."
                )
                return

            elapsed_ms = (time.perf_counter() - start_time) * 1000
            restored_size = os.path.getsize(output_path)

            self.lbl_status.config(text="Status: Dekompresi Berhasil!", foreground="blue")
            self.lbl_orig_size.config(text=f"Ukuran File Terkompresi: {self._format_size(comp_size)}")
            self.lbl_new_size.config(text=f"Ukuran File Setelah Dipulihkan: {self._format_size(restored_size)}")
            self.lbl_ratio.config(text="Rasio / Penghematan: Data dipulihkan 100% (Lossless)")
            self.lbl_time.config(text=f"Waktu Eksekusi: {elapsed_ms:.2f} ms")
            self.lbl_output.config(text=f"File Output: {output_path}")

        except Exception as e:
            self.lbl_status.config(text="Status: Gagal Dekompresi", foreground="red")
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = DataCompressionApp(root)
    root.mainloop()