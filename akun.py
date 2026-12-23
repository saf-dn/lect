import json
import os


DB_FILE = os.path.join(os.path.dirname(__file__), "database.json")

database = {
    "aktif": "",
    "akun": {},
}

rekening_aktif = {
    "rekening": "",
    "pin": "",
    "saldo": 0,
    "riwayat": [],
}


def sinkronkan_rekening_aktif():
    nomor_rekening = database["aktif"]
    if nomor_rekening not in database["akun"]:
        return

    detail_akun = database["akun"][nomor_rekening]
    rekening_aktif["rekening"] = nomor_rekening
    rekening_aktif["pin"] = detail_akun["pin"]
    rekening_aktif["saldo"] = detail_akun["saldo"]
    rekening_aktif["riwayat"] = detail_akun["riwayat"]


def muat_data():
    if not os.path.exists(DB_FILE):
        return

    try:
        with open(DB_FILE, "r") as file_database:
            isi_database = json.load(file_database)
    except json.JSONDecodeError:
        return

    if "akun" in isi_database:
        database["aktif"] = isi_database.get("aktif", "")
        database["akun"] = isi_database.get("akun", {})
    elif isi_database.get("rekening"):
        nomor_rekening = isi_database["rekening"]
        database["aktif"] = nomor_rekening
        database["akun"] = {
            nomor_rekening: {
                "pin": isi_database.get("pin", nomor_rekening[-3:]),
                "saldo": isi_database.get("saldo", 0),
                "riwayat": isi_database.get("riwayat", []),
            }
        }

    sinkronkan_rekening_aktif()


def simpan_data():
    sinkronkan_rekening_aktif()
    with open(DB_FILE, "w") as file_database:
        json.dump(database, file_database, indent=4)


def rupiah(jumlah):
    return f"Rp {jumlah:,.0f}".replace(",", ".")


def buat_akun(nim):
    nim = nim.strip().upper()
    format_nim_valid = (
        len(nim) >= 4
        and nim[0].isalpha()
        and nim[1:].isdigit()
    )
    if not format_nim_valid:
        pesan = (
            "Format NIM salah!\n"
            "Harus 1 huruf di depan + minimal 3 angka.\n"
            "Contoh: L400260001"
        )
        return False, pesan

    database["aktif"] = nim
    if nim in database["akun"]:
        simpan_data()
        if terkunci():
            return True, (
                f"Akun ditemukan!\nRekening: {nim}\n"
                "Akun terkunci, silakan reset PIN."
            )
        return True, (
            f"Akun ditemukan!\nRekening: {nim}\n"
            "Silakan masukkan PIN Anda."
        )

    database["akun"][nim] = {
        "pin": nim[-3:],
        "saldo": 0,
        "riwayat": [],
        "salah_pin": 0,
    }
    simpan_data()

    return True, (
        f"Akun baru dibuat!\nRekening: {nim}\n"
        f"PIN ATM: {nim[-3:]}"
    )


def terkunci():
    nomor_rekening = database["aktif"]
    return (
        nomor_rekening in database["akun"]
        and database["akun"][nomor_rekening].get("salah_pin", 0) >= 3
    )


def cek_login(pin):
    detail_akun = database["akun"][database["aktif"]]
    if pin.strip() == detail_akun["pin"]:
        detail_akun["salah_pin"] = 0
        simpan_data()
        return True, ""

    jumlah_kesalahan = detail_akun.get("salah_pin", 0) + 1
    detail_akun["salah_pin"] = jumlah_kesalahan
    simpan_data()

    if jumlah_kesalahan >= 3:
        return False, (
            "PIN salah 3 kali!\n"
            "Silakan reset PIN dengan verifikasi NIM."
        )
    return False, f"PIN salah! Sisa percobaan: {3 - jumlah_kesalahan}"


def reset_pin(nim, pin_baru):
    nomor_rekening = database["aktif"]
    if nim.strip().upper() != nomor_rekening:
        return False, "NIM tidak sesuai dengan rekening ini!"

    pin_baru = pin_baru.strip()
    if len(pin_baru) != 3 or not pin_baru.isdigit():
        return False, "PIN baru harus 3 digit angka!"

    detail_akun = database["akun"][nomor_rekening]
    detail_akun["pin"] = pin_baru
    detail_akun["salah_pin"] = 0
    detail_akun["riwayat"].append("Reset PIN (verifikasi NIM)")
    simpan_data()

    return True, "PIN berhasil direset!\nSilakan login dengan PIN baru."


def tarik(teks_jumlah):
    teks_jumlah = teks_jumlah.strip()
    if not teks_jumlah.isdigit() or int(teks_jumlah) <= 0:
        return False, "Masukkan angka yang valid!"

    jumlah = int(teks_jumlah)
    detail_akun = database["akun"][database["aktif"]]
    if jumlah > detail_akun["saldo"]:
        return False, "Saldo tidak mencukupi!"

    detail_akun["saldo"] -= jumlah
    detail_akun["riwayat"].append(f"Tarik: -{rupiah(jumlah)}")
    simpan_data()

    pesan = (
        f"Berhasil tarik {rupiah(jumlah)}\n"
        f"Saldo: {rupiah(detail_akun['saldo'])}"
    )
    return True, pesan


def setor(teks_jumlah):
    teks_jumlah = teks_jumlah.strip()
    if not teks_jumlah.isdigit() or int(teks_jumlah) <= 0:
        return False, "Masukkan angka yang valid!"

    jumlah = int(teks_jumlah)
    detail_akun = database["akun"][database["aktif"]]
    detail_akun["saldo"] += jumlah
    detail_akun["riwayat"].append(f"Setor: +{rupiah(jumlah)}")
    simpan_data()

    pesan = (
        f"Berhasil setor {rupiah(jumlah)}\n"
        f"Saldo: {rupiah(detail_akun['saldo'])}"
    )
    return True, pesan


def transfer(nomor_tujuan, teks_jumlah):
    nomor_tujuan = nomor_tujuan.strip().upper()
    teks_jumlah = teks_jumlah.strip()
    nomor_pengirim = database["aktif"]

    if not nomor_tujuan:
        return False, "Rekening tujuan kosong!"
    if nomor_tujuan == nomor_pengirim:
        return False, "Tidak bisa transfer ke rekening sendiri!"
    if nomor_tujuan not in database["akun"]:
        pesan = (
            "Rekening tujuan tidak ditemukan!\n"
            "Pastikan rekening sudah terdaftar."
        )
        return False, pesan
    if not teks_jumlah.isdigit() or int(teks_jumlah) <= 0:
        return False, "Masukkan angka yang valid!"

    jumlah = int(teks_jumlah)
    akun_pengirim = database["akun"][nomor_pengirim]
    akun_tujuan = database["akun"][nomor_tujuan]
    if jumlah > akun_pengirim["saldo"]:
        return False, "Saldo tidak mencukupi!"

    akun_pengirim["saldo"] -= jumlah
    akun_pengirim["riwayat"].append(
        f"Transfer ke {nomor_tujuan}: -{rupiah(jumlah)}"
    )
    akun_tujuan["saldo"] += jumlah
    akun_tujuan["riwayat"].append(
        f"Transfer dari {nomor_pengirim}: +{rupiah(jumlah)}"
    )
    simpan_data()

    pesan = (
        f"Berhasil transfer {rupiah(jumlah)} ke {nomor_tujuan}\n"
        f"Saldo: {rupiah(akun_pengirim['saldo'])}"
    )
    return True, pesan


def ganti_pin(pin_lama, pin_baru):
    detail_akun = database["akun"][database["aktif"]]
    if pin_lama.strip() != detail_akun["pin"]:
        return False, "PIN lama salah!"

    pin_baru = pin_baru.strip()
    if len(pin_baru) != 3 or not pin_baru.isdigit():
        return False, "PIN baru harus 3 digit angka!"

    detail_akun["pin"] = pin_baru
    detail_akun["riwayat"].append("Ganti PIN")
    simpan_data()
    return True, "PIN berhasil diganti!"
