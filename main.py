import tkinter as tk
from tkinter import messagebox

import akun
import transaksi

    
jendela = tk.Tk()
jendela.title("Kelompok 4")

lebar_jendela = 360
tinggi_jendela = 640
posisi_x = (jendela.winfo_screenwidth() - lebar_jendela) // 2
posisi_y = max(
    0,
    (jendela.winfo_screenheight() - tinggi_jendela) // 2 - 20,
)

jendela.geometry(
    f"{lebar_jendela}x{tinggi_jendela}+{posisi_x}+{posisi_y}"
)
jendela.resizable(False, False)


def tampilkan_setup():
    kartu = transaksi.layar(
        jendela,
        "REGISTRASI ATM",
        "Masukkan NIM untuk membuat akun",
    )
    tk.Label(
        kartu,
        text="Contoh: L400260001\nPIN = 3 digit terakhir NIM",
        bg=transaksi.CARD,
        fg="#64748b",
    ).pack(pady=4)

    kolom_nim = transaksi.input_box(kartu, "NIM:")
    tk.Frame(kartu, bg=transaksi.CARD, height=10).pack()

    def proses_registrasi():
        berhasil, pesan = akun.buat_akun(kolom_nim.get())
        transaksi.hasil(berhasil, pesan, tampilkan_login)

    transaksi.tombol(kartu, "Lanjut", proses_registrasi)


def tampilkan_login():
    if akun.terkunci():
        return tampilkan_reset_pin()

    kartu = transaksi.layar(
        jendela,
        "LOGIN ATM",
        "Masukkan PIN untuk lanjut",
    )
    transaksi.badge_rekening(kartu)
    kolom_pin = transaksi.input_box(kartu, "PIN ATM:", show="*")

    def proses_login():
        berhasil, pesan = akun.cek_login(kolom_pin.get())
        if berhasil:
            tampilkan_menu()
            return

        messagebox.showerror("Error", pesan)
        if akun.terkunci():
            tampilkan_reset_pin()

    tk.Frame(kartu, bg=transaksi.CARD, height=10).pack()
    transaksi.tombol(kartu, "Masuk", proses_login)
    transaksi.tombol(
        kartu,
        "Keluar / Ganti NIM",
        tampilkan_setup,
        bg=transaksi.ABU,
        fg=transaksi.TEKS,
    )


def tampilkan_reset_pin():
    kartu = transaksi.layar(
        jendela,
        "RESET PIN",
        "Salah PIN 3x — verifikasi NIM",
    )
    transaksi.badge_rekening(kartu)
    kolom_nim = transaksi.input_box(kartu, "Verifikasi NIM:")
    kolom_pin_baru = transaksi.input_box(
        kartu,
        "PIN Baru (3 digit):",
        show="*",
    )
    tk.Frame(kartu, bg=transaksi.CARD, height=10).pack()

    def proses_reset_pin():
        berhasil, pesan = akun.reset_pin(
            kolom_nim.get(),
            kolom_pin_baru.get(),
        )
        transaksi.hasil(berhasil, pesan, tampilkan_login)

    transaksi.tombol(
        kartu,
        "Reset PIN",
        proses_reset_pin,
        bg=transaksi.ACCENT,
        fg=transaksi.TEKS,
    )
    transaksi.tombol(
        kartu,
        "Keluar / Ganti NIM",
        tampilkan_setup,
        bg=transaksi.ABU,
        fg=transaksi.TEKS,
    )


def tampilkan_menu():
    kartu = transaksi.layar(
        jendela,
        "MENU UTAMA",
        "Pilih layanan transaksi",
    )
    transaksi.badge_rekening(kartu)
    transaksi.tombol(
        kartu,
        "Tarik Tunai",
        lambda: transaksi.tampil_tarik(jendela, tampilkan_menu),
    )
    transaksi.tombol(
        kartu,
        "Setor Tunai",
        lambda: transaksi.tampil_setor(jendela, tampilkan_menu),
    )
    transaksi.tombol(
        kartu,
        "Transfer",
        lambda: transaksi.tampil_transfer(jendela, tampilkan_menu),
    )
    transaksi.tombol(
        kartu,
        "Transaksi Lainnya",
        lambda: transaksi.tampil_lainnya(jendela, tampilkan_menu),
    )
    transaksi.tombol(kartu, "Cek Saldo", transaksi.cek_saldo)

    tk.Frame(kartu, bg=transaksi.CARD, height=6).pack()
    transaksi.tombol(
        kartu,
        "Keluar",
        tampilkan_login,
        bg=transaksi.MERAH,
    )


akun.muat_data()
if akun.rekening_aktif["rekening"]:
    tampilkan_login()
else:
    tampilkan_setup()

jendela.mainloop()
