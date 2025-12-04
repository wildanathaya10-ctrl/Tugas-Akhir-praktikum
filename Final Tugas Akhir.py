import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext, simpledialog
import json
import threading
import time
import os

# Kelas utama aplikasi - Ini adalah contoh Object Oriented Programming (OOP)
# Kelas ini mengenkapsulasi data dan metode untuk kalkulator zakat mal
class ZakatMalCalculator:
    def __init__(self, root):
        # Variabel instance (data) - Menyimpan referensi ke root window dan data lainnya
        self.root = root
        self.root.title("Kalkulator Zakat Mal")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        self.root.configure(bg="#E6F7FF")  # Background biru muda
        
        # Styling - Menggunakan data (string, warna) untuk mengatur tampilan GUI
        style = ttk.Style()
        style.configure("TLabel", font=("Arial", 10), background="#E6F7FF")
        style.configure("TButton", font=("Arial", 10, "bold"), padding=5)
        style.configure("Title.TLabel", font=("Arial", 14, "bold"), foreground="#FF5722", background="#E6F7FF")  # Oranye
        style.configure("Input.TLabel", font=("Arial", 10, "bold"), foreground="#063E6C", background="#FFF3E0")  # Biru
        style.configure("Result.TLabel", font=("Arial", 11, "bold"), foreground="#2E7D32", background="#E8F5E8")  # Hijau gelap
        
        # Folder pribadi untuk menyimpan hasil output dan riwayat
        self.private_folder = os.path.join(os.path.expanduser("~"), "ZakatResults")
        if not os.path.exists(self.private_folder):
            try:
                os.makedirs(self.private_folder)
            except Exception as e:
                # Jika pembuatan folder gagal, tetap gunakan working dir sebagai fallback
                messagebox.showwarning("Peringatan", f"Gagal membuat folder pribadi: {e}\nMenggunakan folder saat ini untuk menyimpan riwayat.")
                self.private_folder = os.path.abspath(".")
        
        # File riwayat sekarang berada di dalam folder pribadi
        self.history_file = os.path.join(self.private_folder, "zakat_history.json")
        
        # Variabel data - List untuk menyimpan riwayat perhitungan
        self.history = []
        
        # Muat riwayat dari file jika ada
        self.load_history()
        
        # Frame utama - Bagian dari GUI (Graphical User Interface)
        self.main_frame = tk.Frame(self.root, bg="#E6F7FF", padx=20, pady=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Judul - Elemen GUI
        tk.Label(self.main_frame, text="🕌 Kalkulator Zakat Mal 🕌", font=("Arial", 16, "bold"), fg="#1381FD", bg="#D2E8F3").pack(pady=(0, 20))
        
        # Notebook untuk tab - GUI widget untuk tab
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab Perhitungan - GUI tab
        calc_tab = tk.Frame(self.notebook, bg="#E6F7FF")
        self.notebook.add(calc_tab, text="Perhitungan")
        
        # Frame input dengan background oranye muda - GUI frame
        input_frame = tk.Frame(calc_tab, bg="#FFF3E0", relief="raised", bd=2)
        input_frame.pack(pady=10, padx=10, fill="x")
        
        # Input harga emas per gram - GUI entry widget, menggunakan variabel data
        tk.Label(input_frame, text="💰 Harga Emas per Gram (Rp):", font=("Arial", 10, "bold"), fg="#0D36BC", bg="#FFF3E0").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.emas_price_entry = tk.Entry(input_frame, width=20, font=("Arial", 10))
        self.emas_price_entry.grid(row=0, column=1, padx=10, pady=5)
        self.emas_price_entry.insert(0, "1000000")  # Default - Data default
        
        # Tombol update harga emas (simulasi, tanpa API untuk menghindari error) - GUI button, method
        self.update_button = tk.Button(input_frame, text="🔄 Update Harga Emas", command=self.update_emas_price, bg="#FF9800", fg="white", font=("Arial", 9, "bold"))
        self.update_button.grid(row=0, column=2, padx=10, pady=5)
        
        # Input total harta - GUI entry, variabel data
        tk.Label(input_frame, text="🏦 Total Harta (Rp):", font=("Arial", 10, "bold"), fg="#062BC0", bg="#FFF3E0").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.harta_entry = tk.Entry(input_frame, width=20, font=("Arial", 10))
        self.harta_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # Input hutang - GUI entry, variabel data
        tk.Label(input_frame, text="💸 Total Hutang (Rp):", font=("Arial", 10, "bold"), fg="#0D27CE", bg="#FFF3E0").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.hutang_entry = tk.Entry(input_frame, width=20, font=("Arial", 10))
        self.hutang_entry.grid(row=2, column=1, padx=10, pady=5)
        
        # Tombol-tombol - GUI buttons, methods
        button_frame = tk.Frame(input_frame, bg="#FFF3E0")
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        self.calc_button = tk.Button(button_frame, text="🔢 Hitung Zakat", command=self.hitung_zakat, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), relief="raised", bd=2)
        self.calc_button.pack(side=tk.LEFT, padx=5)
        self.calc_button.bind("<Enter>", lambda e: self.calc_button.config(bg="#45A049"))  # Hover effect - Event handling in GUI
        self.calc_button.bind("<Leave>", lambda e: self.calc_button.config(bg="#4CAF50"))
        
        self.reset_button = tk.Button(button_frame, text="🔄 Reset", command=self.reset_fields, bg="#F44336", fg="white", font=("Arial", 10, "bold"))
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        self.save_button = tk.Button(button_frame, text="💾 Simpan Hasil", command=self.save_result, bg="#2196F3", fg="white", font=("Arial", 10, "bold"))
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        # Frame hasil dengan background hijau muda - GUI frame
        result_frame = tk.Frame(calc_tab, bg="#E8F5E8", relief="sunken", bd=2)
        result_frame.pack(pady=10, padx=10, fill="x")
        
        # Label hasil - GUI label, variabel data
        self.result_label = tk.Label(result_frame, text="", font=("Arial", 11, "bold"), fg="#2E7D32", bg="#E8F5E8", justify="left")
        self.result_label.pack(pady=10, padx=10)
        
        # Frame grafik (sederhana tanpa matplotlib untuk menghindari error) - GUI frame
        self.graph_frame = tk.Frame(calc_tab, bg="#E6F7FF")
        self.graph_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Tab Riwayat - GUI tab
        history_tab = tk.Frame(self.notebook, bg="#E6F7FF")
        self.notebook.add(history_tab, text="Riwayat")
        
        self.history_listbox = tk.Listbox(history_tab, font=("Arial", 10), bg="#FFF3E0", selectmode=tk.SINGLE)
        self.history_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Muat riwayat ke listbox
        for item in self.history:
            self.history_listbox.insert(tk.END, item)
        
        # Tombol hapus riwayat - GUI button, method
        self.clear_history_button = tk.Button(history_tab, text="🗑️ Hapus Riwayat", command=self.clear_history, bg="#F44336", fg="white", font=("Arial", 10, "bold"))
        self.clear_history_button.pack(pady=5)
        
        # Tab Penjelasan - GUI tab
        info_tab = tk.Frame(self.notebook, bg="#E6F7FF")
        self.notebook.add(info_tab, text="Penjelasan")
        
        info_text = scrolledtext.ScrolledText(info_tab, wrap=tk.WORD, font=("Arial", 10), bg="#FFF3E0")
        info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        info_text.insert(tk.END, """
🕌 Zakat Mal adalah zakat yang dikenakan atas harta kekayaan yang dimiliki seseorang selama satu tahun hijriah penuh, jika telah mencapai nisab.

📏 Nisab: Setara dengan 85 gram emas murni. Jika harta bersih (harta - hutang) >= nisab, maka wajib zakat 2.5%.

💡 Cara Perhitungan:
- Harta bersih = Total Harta - Total Hutang
- Jika Harta Bersih >= Nisab, Zakat = Harta Bersih * 2.5%

🔄 Update Harga Emas: Sekarang bisa diubah manual atau dengan penambahan/pengurangan angka (contoh: +50000 atau -25000, atau masukkan harga baru langsung).
""")
        info_text.config(state=tk.DISABLED)
        
        # Footer - GUI label
        tk.Label(self.main_frame, text="© 2023 Kalkulator Zakat - Dibuat dengan Python", font=("Arial", 8), fg="gray", bg="#E6F7FF").pack(side=tk.BOTTOM, pady=10)
    
    # Method untuk memuat riwayat dari file
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Pastikan format list of strings
                    if isinstance(data, list):
                        self.history = data
                    else:
                        # Jika format tidak sesuai, ignore dan reset history
                        self.history = []
            except Exception:
                # Jika gagal membaca, set history kosong
                self.history = []
        else:
            self.history = []
    
    # Method untuk menyimpan riwayat ke file (di folder pribadi)
    def save_history(self):
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            # Jika gagal menyimpan, beri peringatan singkat (tetap tidak crash)
            messagebox.showwarning("Peringatan", f"Gagal menyimpan riwayat ke {self.history_file}:\n{e}")
    
    # Method untuk menyimpan hasil output ke folder pribadi
    def save_result_to_private_folder(self, result):
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"zakat_result_{timestamp}.txt"
        filepath = os.path.join(self.private_folder, filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(result)
        except Exception as e:
            # Jika gagal, beri peringatan ringan
            messagebox.showwarning("Peringatan", f"Gagal menyimpan hasil ke folder pribadi:\n{e}")
    
    # Method (function) - Mengupdate harga emas, menerima angka apa saja
    def update_emas_price(self):
        """
        Penggunaan:
        - Masukkan '+50000' untuk menambah 50.000 ke harga saat ini
        - Masukkan '-25000' untuk mengurangi 25.000 dari harga saat ini
        - Masukkan '1200000' untuk langsung mengganti harga menjadi 1.200.000
        """
        current_text = self.emas_price_entry.get().strip()
        try:
            current_price = float(current_text.replace(",", "").replace(" ", ""))
        except Exception:
            messagebox.showerror("Error", "Harga emas saat ini tidak valid. Silakan set ulang terlebih dahulu.")
            return

        user_input = simpledialog.askstring(
            "Update Harga Emas",
            "Masukkan nilai:\n- Tambah/kurang: gunakan + atau - di depan (mis. +50000 atau -25000)\n- Atau masukkan harga baru langsung (mis. 1200000)",
            parent=self.root
        )
        if user_input is None:
            # user cancel
            return

        s = user_input.strip().replace(",", "").replace(" ", "")
        if not s:
            messagebox.showwarning("Peringatan", "Input kosong.")
            return

        try:
            # Jika diawali tanda + atau -, kita anggap sebagai delta
            if s[0] in ("+", "-"):
                delta = float(s)
                new_price = current_price + delta
            else:
                # langsung nilai absolut
                new_price = float(s)
        except ValueError:
            messagebox.showerror("Error", "Masukkan angka yang valid (contoh: +50000, -25000, atau 1200000).")
            return

        if new_price <= 0:
            messagebox.showerror("Error", "Harga emas harus lebih dari 0.")
            return

        # Format tampilan: buang desimal bila bilangan bulat
        if float(new_price).is_integer():
            display = f"{int(new_price)}"
        else:
            display = f"{new_price:.2f}"

        self.emas_price_entry.delete(0, tk.END)
        self.emas_price_entry.insert(0, display)

        messagebox.showinfo("Sukses", f"Harga emas diperbarui menjadi Rp {int(float(display)):,}")
        
    # Method utama - Function and method, menggunakan pengkondisian, perhitungan data
    def hitung_zakat(self):
        try:
            # Variabel lokal - Data dari input GUI
            emas_price = float(self.emas_price_entry.get().replace(",", "").replace(" ", ""))
            harta = float(self.harta_entry.get().replace(",", "").replace(" ", ""))
            hutang = float(self.hutang_entry.get().replace(",", "").replace(" ", ""))
            
            # Pengkondisian - Memeriksa validitas input
            if emas_price <= 0 or harta < 0 or hutang < 0:
                messagebox.showerror("Error", "❌ Input harus angka positif!")
                return
            
            nisab = 85 * emas_price
            harta_bersih = harta - hutang
            
            # Pengkondisian - Menentukan apakah wajib zakat
            if harta_bersih >= nisab:
                zakat = harta_bersih * 0.025
                result = f"✅ Anda wajib membayar zakat mal sebesar Rp {zakat:,.0f}\n💼 Harta bersih: Rp {harta_bersih:,.0f}\n📏 Nisab: Rp {nisab:,.0f}"
            else:
                zakat = 0
                result = f"❌ Anda belum wajib membayar zakat mal.\n💼 Harta bersih: Rp {harta_bersih:,.0f}\n📏 Nisab: Rp {nisab:,.0f}"
            
            self.result_label.config(text=result)
            
            # Tambah ke riwayat - Menggunakan data list, perulangan tidak langsung
            entry = f"{time.strftime('%Y-%m-%d %H:%M:%S')}: {result.replace(chr(10), ' | ')}"
            self.history.append(entry)
            self.history_listbox.insert(tk.END, self.history[-1])
            
            # Simpan riwayat ke file (folder pribadi)
            self.save_history()
            
            # Simpan hasil output ke folder pribadi
            self.save_result_to_private_folder(result)
            
            # Tampilkan grafik sederhana (teks-based) - Memanggil method lain
            self.show_simple_graph(harta, hutang, harta_bersih, nisab, zakat)
        
        except ValueError:
            messagebox.showerror("Error", "❌ Masukkan angka yang valid!")
    
    # Method untuk grafik - Function and method, menggunakan perulangan untuk membersihkan widget GUI
    def show_simple_graph(self, harta, hutang, harta_bersih, nisab, zakat):
        # Perulangan - Menghapus widget lama di frame grafik
        for widget in self.graph_frame.winfo_children():
            widget.destroy()
        
        # Visualisasi sederhana dengan label dan progress bar simulasi - GUI elements
        tk.Label(self.graph_frame, text="📊 Visualisasi Sederhana:", font=("Arial", 12, "bold"), bg="#E6F7FF").pack(pady=5)
        tk.Label(self.graph_frame, text=f"Harta: Rp {harta:,.0f}", bg="#E6F7FF").pack()
        tk.Label(self.graph_frame, text=f"Hutang: Rp {hutang:,.0f}", bg="#E6F7FF").pack()
        tk.Label(self.graph_frame, text=f"Harta Bersih: Rp {harta_bersih:,.0f}", bg="#E6F7FF").pack()
        tk.Label(self.graph_frame, text=f"Nisab: Rp {nisab:,.0f}", bg="#E6F7FF").pack()
        tk.Label(self.graph_frame, text=f"Zakat: Rp {zakat:,.0f}", bg="#E6F7FF").pack()
        
        # Simulasi bar chart dengan teks - Menggunakan perulangan dalam function draw_bar
        max_val = max(harta, hutang, harta_bersih, nisab, zakat) if max(harta, hutang, harta_bersih, nisab, zakat) > 0 else 1
        def draw_bar(label, value):
            bar_length = int((value / max_val) * 50)  # Skala 50 karakter - Perhitungan data
            bar = "█" * bar_length  # Perulangan untuk membuat string bar
            tk.Label(self.graph_frame, text=f"{label}: {bar} ({value:,.0f})", bg="#E6F7FF", font=("Courier", 10)).pack()
        
        draw_bar("Harta", harta)
        draw_bar("Hutang", hutang)
        draw_bar("Harta Bersih", harta_bersih)
        draw_bar("Nisab", nisab)
        draw_bar("Zakat", zakat)
    
    # Method reset - Function and method, menggunakan perulangan untuk membersihkan GUI
    def reset_fields(self):
        self.emas_price_entry.delete(0, tk.END)
        self.emas_price_entry.insert(0, "1000000")
        self.harta_entry.delete(0, tk.END)
        self.hutang_entry.delete(0, tk.END)
        self.result_label.config(text="")
        # Perulangan - Menghapus widget grafik
        for widget in self.graph_frame.winfo_children():
            widget.destroy()
    
    # Method simpan - Function and method, menggunakan pengkondisian
    def save_result(self):
        result = self.result_label.cget("text")
        # Pengkondisian - Memeriksa apakah ada hasil
        if not result:
            messagebox.showwarning("Peringatan", "Tidak ada hasil untuk disimpan!")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(result)
                messagebox.showinfo("Sukses", "Hasil berhasil disimpan!")
            except Exception as e:
                messagebox.showwarning("Peringatan", f"Gagal menyimpan file:\n{e}")
    
    # Method hapus riwayat - Function and method, menggunakan data list
    def clear_history(self):
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin menghapus semua riwayat?"):
            self.history.clear()
            self.history_listbox.delete(0, tk.END)
            # Hapus file riwayat di folder pribadi jika ada
            if os.path.exists(self.history_file):
                try:
                    os.remove(self.history_file)
                except Exception as e:
                    messagebox.showwarning("Peringatan", f"Gagal menghapus file riwayat:\n{e}")

# Jalankan aplikasi - OOP instantiation
if __name__ == "__main__":
    root = tk.Tk()
    app = ZakatMalCalculator(root)  # Membuat objek dari kelas
    root.mainloop()
