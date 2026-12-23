import tkinter as tk
from tkinter import messagebox

import akun


BG = "#e6ecf5"
NAVY = "#1e3a8a"
ACCENT = "#f59e0b"
CARD = "#ffffff"
SHADOW = "#cbd5e1"
BIRU = "#1d4ed8"
ABU = "#e2e8f0"
MERAH = "#dc2626"
TEKS = "#0f172a"


def layar(jendela, judul, subjudul=""):
    for widget in jendela.winfo_children():
        widget.destroy()

    jendela.configure(bg=BG)
    header = tk.Frame(jendela, bg=NAVY, pady=14)
    header.pack(fill="x")

    tk.Label(
        header,
        font=("Arial", 10, "bold"),
        bg=NAVY,
        fg="#bfdbfe",
    ).pack()
    tk.Label(
        header,
        text=judul,
        font=("Arial", 17, "bold"),
        bg=NAVY,
        fg="white",
    ).pack()

    if subjudul:
        tk.Label(
            header,
            text=subjudul,
            font=("Arial", 10),
            bg=NAVY,
            fg="#dbeafe",
        ).pack()

    tk.Frame(jendela, bg=ACCENT, height=4).pack(fill="x")

    area = tk.Frame(jendela, bg=BG)
    area.pack(expand=True, fill="both", padx=22, pady=14)

    bayangan = tk.Frame(area, bg=SHADOW)
    bayangan.pack(fill="x", expand=True)

    kartu = tk.Frame(
        bayangan,
        bg=CARD,
        bd=1,
        relief="raised",
        padx=20,
        pady=16,
    )
    kartu.pack(fill="x", padx=(0, 3), pady=(0, 3))
    return kartu


def badge_rekening(kartu):
    kotak = tk.Frame(
        kartu,
        bg="#dbeafe",
        bd=1,
        relief="groove",
        padx=10,
        pady=5,
    )
    kotak.pack(fill="x", pady=(0, 10))

    tk.Label(
        kotak,
        text="NOMOR REKENING",
        font=("Arial", 8, "bold"),
        bg="#dbeafe",
        fg=NAVY,
    ).pack()
    tk.Label(
        kotak,
        text=akun.rekening_aktif["rekening"],
        font=("Arial", 13, "bold"),
        bg="#dbeafe",
        fg=TEKS,
    ).pack()


def input_box(kartu, label, show=""):
    tk.Label(
        kartu,
        text=label,
        font=("Arial", 10, "bold"),
        bg=CARD,
        fg=TEKS,
        anchor="w",
    ).pack(fill="x", pady=(8, 3))

    kolom_input = tk.Entry(
        kartu,
        font=("Arial", 12),
        justify="center",
        bg="#f8fafc",
        relief="sunken",
        bd=2,
        show=show,
    )
    kolom_input.pack(fill="x", ipady=5)
    return kolom_input


def tombol(kartu, teks, perintah, bg=BIRU, fg="white"):
    tombol_widget = tk.Button(
        kartu,
        text=teks,
        command=perintah,
        font=("Arial", 11, "bold"),
        bg=bg,
        fg=fg,
        relief="raised",
        bd=2,
        cursor="hand2",
        pady=4,
    )
    tombol_widget.pack(fill="x", pady=4)


def hasil(berhasil, pesan, kembali):
    if berhasil:
        messagebox.showinfo("Berhasil", pesan)
        kembali()
    else:
        messagebox.showerror("Error", pesan)


def cek_saldo():
    saldo = akun.rekening_aktif["saldo"]
    messagebox.showinfo(
        "Saldo",
        f"Saldo Anda:\n{akun.rupiah(saldo)}",
    )


def lihat_riwayat():
    riwayat = akun.rekening_aktif["riwayat"]
    pesan = "\n".join(riwayat) if riwayat else "Belum ada transaksi."
    messagebox.showinfo("Riwayat", pesan)


def info_rekening():
    nomor_rekening = akun.rekening_aktif["rekening"]
    saldo = akun.rekening_aktif["saldo"]
    pesan = (
        f"Rekening: {nomor_rekening}\n"
        f"Saldo: {akun.rupiah(saldo)}"
    )
    messagebox.showinfo("Info Rekening", pesan)


def tampil_tarik(jendela, kembali):
    kartu = layar(jendela, "TARIK TUNAI", "Ambil uang dari rekening")
    badge_rekening(kartu)
    kolom_jumlah = input_box(kartu, "Jumlah penarikan (Rp):")
    tk.Frame(kartu, bg=CARD, height=8).pack()

    def proses_tarik():
        berhasil, pesan = akun.tarik(kolom_jumlah.get())
        hasil(berhasil, pesan, kembali)

    tombol(kartu, "Tarik Tunai", proses_tarik)
    tombol(kartu, "Kembali", kembali, bg=ABU, fg=TEKS)


def tampil_setor(jendela, kembali):
    kartu = layar(jendela, "SETOR TUNAI", "Tambah saldo rekening")
    badge_rekening(kartu)
    kolom_jumlah = input_box(kartu, "Jumlah setoran (Rp):")
    tk.Frame(kartu, bg=CARD, height=8).pack()

    def proses_setor():
        berhasil, pesan = akun.setor(kolom_jumlah.get())
        hasil(berhasil, pesan, kembali)

    tombol(kartu, "Setor Tunai", proses_setor)
    tombol(kartu, "Kembali", kembali, bg=ABU, fg=TEKS)


def tampil_transfer(jendela, kembali):
    kartu = layar(jendela, "TRANSFER", "Kirim saldo ke rekening lain")
    badge_rekening(kartu)
    kolom_tujuan = input_box(kartu, "Rekening tujuan (NIM):")
    kolom_jumlah = input_box(kartu, "Jumlah transfer (Rp):")
    tk.Frame(kartu, bg=CARD, height=8).pack()

    def proses_transfer():
        berhasil, pesan = akun.transfer(
            kolom_tujuan.get(),
            kolom_jumlah.get(),
        )
        hasil(berhasil, pesan, kembali)

    tombol(kartu, "Kirim Transfer", proses_transfer)
    tombol(kartu, "Kembali", kembali, bg=ABU, fg=TEKS)


def tampil_lainnya(jendela, kembali):
    kartu = layar(
        jendela,
        "TRANSAKSI LAINNYA",
        "Pengaturan & info akun",
    )
    badge_rekening(kartu)
    tombol(
        kartu,
        "Ganti PIN",
        lambda: tampil_ganti_pin(
            jendela,
            lambda: tampil_lainnya(jendela, kembali),
        ),
    )
    tombol(kartu, "Riwayat Transaksi", lihat_riwayat)
    tombol(kartu, "Info Rekening", info_rekening)
    tk.Frame(kartu, bg=CARD, height=6).pack()
    tombol(kartu, "Kembali", kembali, bg=ABU, fg=TEKS)


def tampil_ganti_pin(jendela, kembali):
    kartu = layar(jendela, "GANTI PIN", "Perbarui 3 digit PIN ATM")
    badge_rekening(kartu)
    kolom_pin_lama = input_box(kartu, "PIN lama:", show="*")
    kolom_pin_baru = input_box(kartu, "PIN baru (3 digit):", show="*")
    tk.Frame(kartu, bg=CARD, height=8).pack()

    def proses_ganti_pin():
        berhasil, pesan = akun.ganti_pin(
            kolom_pin_lama.get(),
            kolom_pin_baru.get(),
        )
        hasil(berhasil, pesan, kembali)

    tombol(kartu, "Simpan PIN", proses_ganti_pin)
    tombol(kartu, "Kembali", kembali, bg=ABU, fg=TEKS)
