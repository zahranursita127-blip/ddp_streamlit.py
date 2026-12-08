import streamlit as st
from streamlit_option_menu import option_menu
from datetime import date
import csv
import io


# Konfigurasi judul tab browser
st.set_page_config(page_title="Aplikasi Uang Kas", page_icon="💰", layout="wide")
with st.sidebar:
    opsi = option_menu("Menu",['Rekap Saldo','catat pemasukan','catat pengeluaran','laporan kas'],menu_icon="display",default_index=0)
if opsi == "Rekap Saldo":
# 1. INISIALISASI SESSION STATE (Penyimpanan data sementara antar halaman)
    if "transaksi" not in st.session_state:
        st.session_state["transaksi"] = []

    if "daftar_anggota" not in st.session_state:
        st.session_state["daftar_anggota"] = ["Nico", "Doni", "Zaki", "Zahra", "boboiboy topan"]

    # 2. FUNGSI-FUNGSI BANTUAN (Konsep Modular / def)
    def format_rupiah(angka):
        return f"Rp {angka:,.0f}".replace(",", ".")

    def hitung_keuangan():
        total_masuk = 0
        total_keluar = 0
        # Perulangan untuk menjumlahkan setiap transaksi
        for item in st.session_state["transaksi"]:
            if item["jenis"] == "Pemasukan":
                total_masuk += item["nominal"]
            elif item["jenis"] == "Pengeluaran":
                total_keluar += item["nominal"]
        saldo = total_masuk - total_keluar
        return total_masuk, total_keluar, saldo

    # 3. TAMPILAN UTAMA HALAMAN 1
    st.title("💰 Dashboard & Rekap Saldo Kas")
    st.write("Selamat datang di sistem pencatatan uang kas kelas/organisasi.")
    st.divider()

    # Memanggil fungsi perhitungan
    masuk, keluar, saldo = hitung_keuangan()

    # Menampilkan 3 Kartu Metrik berdampingan
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Pemasukan", format_rupiah(masuk))
    col2.metric("Total Pengeluaran", format_rupiah(keluar))
    col3.metric("Sisa Saldo Akhir", format_rupiah(saldo))

    # Logika Percabangan (if-else) untuk peringatan status kas
    if saldo < 50000:
        st.error("⚠️ Peringatan: Sisa saldo menipis (kurang dari Rp 50.000). Segera lakukan penagihan kas!")
    else:
        st.success("✅ Status Kas: Saldo dalam kondisi aman.")

        st.divider()

    # Menampilkan Grafik & 5 Transaksi Terakhir
    kiri, kanan = st.columns(2)

    with kiri:
        st.subheader("📊 Perbandingan Masuk vs Keluar")
        data_grafik = {
            "Pemasukan": masuk,
            "Pengeluaran": keluar
        }
        st.dataframe(data_grafik, use_container_width=True)

    with kanan:
        st.subheader("🕒 5 Transaksi Terakhir")
        if len(st.session_state["transaksi"]) == 0:
            st.info("Belum ada data transaksi yang dicatat.")
        else:
            # Mengambil 5 data terakhir dan membalik urutannya (terbaru di atas)
            lima_terakhir = st.session_state["transaksi"][-5:][::-1]
            st.table(lima_terakhir)
elif opsi == "catat pemasukan":
    
    st.set_page_config(page_title="Catat Pemasukan", page_icon="📥")

    # Pastikan session_state tetap ada jika halaman dibuka langsung
    if "transaksi" not in st.session_state:
        st.session_state["transaksi"] = []
    if "daftar_anggota" not in st.session_state:
        st.session_state["daftar_anggota"] = ["Nico", "Doni", "Zaki", "Zahra", "Boboiboy topan"]

    st.title("📥 Catat Pemasukan Kas")
    st.write("Gunakan form di bawah ini untuk mencatat iuran anggota atau sumber dana masuk lainnya.")

    # FORM INPUT PEMASUKAN
    with st.form("form_pemasukan", clear_on_submit=True):
        tanggal = st.date_input("Tanggal Transaksi", value=date.today())
        kategori = st.selectbox("Kategori Pemasukan", ["Iuran Kas Rutin", "Denda", "Donasi", "Dana Usaha"])
    
        # Pilihan nama anggota atau sumber dana manual
        nama = st.selectbox("Pilih Nama Anggota (Jika Iuran)", st.session_state["daftar_anggota"] + ["Lainnya / Non-Anggota"])
        sumber_lain = st.text_input("Atau ketik nama/sumber dana manual (opsional)")
    
        nominal = st.number_input("Nominal Pemasukan (Rp)", min_value=1000, step=1000, value=10000)
        keterangan = st.text_input("Keterangan (contoh: Kas Minggu ke-1)")
    
        submit = st.form_submit_button("Simpan Pemasukan")

        if submit:
            # Menentukan nama penyetor yang dipakai
            penyetor = sumber_lain if sumber_lain.strip() != "" else nama
        
            # Membuat dictionary data baru
            data_baru = {
                "tanggal": str(tanggal),
                "jenis": "Pemasukan",
                "kategori": kategori,
                "nama_ket": f"{penyetor} - {keterangan}",
                "nominal": nominal
            }
        
            # Menyimpan ke dalam list session_state
            st.session_state["transaksi"].append(data_baru)
            st.success(f"Berhasil mencatat pemasukan sebesar Rp {nominal:,.0f} dari {penyetor}!")

    st.divider()

    # FITUR CEK STATUS IURAN ANGGOTA
    st.subheader("📋 Status Pembayaran Kas Anggota")

    # Mencari siapa saja yang sudah pernah bayar 'Iuran Kas Rutin'
    sudah_bayar = []
    for item in st.session_state["transaksi"]:
        if item["jenis"] == "Pemasukan" and item["kategori"] == "Iuran Kas Rutin":
            for anggota in st.session_state["daftar_anggota"]:
                if anggota in item["nama_ket"] and anggota not in sudah_bayar:
                    sudah_bayar.append(anggota)

    col1, col2 = st.columns(2)
    with col1:
        st.write("**✅ Sudah Bayar:**")
        if len(sudah_bayar) == 0:
           st.write("- Belum ada -")
        for orang in sudah_bayar:
           st.write(f"- {orang}")

    with col2:
        st.write("**❌ Belum Bayar:**")
        for orang in st.session_state["daftar_anggota"]:
            if orang not in sudah_bayar:
                st.write(f"- {orang}")
elif opsi == "catat pengeluaran":

    st.set_page_config(page_title="Catat Pengeluaran", page_icon="📤")

    if "transaksi" not in st.session_state:
        st.session_state["transaksi"] = []

    # Fungsi lokal untuk mengecek sisa saldo saat ini
    def cek_saldo_sekarang():
        masuk = sum(x["nominal"] for x in st.session_state["transaksi"] if x["jenis"] == "Pemasukan")
        keluar = sum(x["nominal"] for x in st.session_state["transaksi"] if x["jenis"] == "Pengeluaran")
        return masuk - keluar

    st.title("📤 Catat Pengeluaran Kas")

    saldo_saat_ini = cek_saldo_sekarang()
    st.info(f"💳 **Sisa Saldo Kas Tersedia:** Rp {saldo_saat_ini:,.0f}".replace(",", "."))

    # FORM INPUT PENGELUARAN
    with st.form("form_pengeluaran", clear_on_submit=True):
        tanggal = st.date_input("Tanggal Pengeluaran", value=date.today())
        keperluan = st.text_input("Keperluan / Nama Barang (contoh: Fotokopi Soal)")
        kategori = st.selectbox("Kategori Pengeluaran", ["ATK & Perlengkapan", "Konsumsi", "Acara/Kegiatan", "Operasional"])
        nominal = st.number_input("Nominal Pengeluaran (Rp)", min_value=500, step=500, value=5000)
        pj = st.text_input("Penanggung Jawab")
    
        submit = st.form_submit_button("Simpan Pengeluaran")

    if submit:
        # Validasi 1: Input teks tidak boleh kosong
        if keperluan.strip() == "" or pj.strip() == "":
            st.warning("⚠️ Mohon isi nama keperluan dan penanggung jawab!")
        # Validasi 2: Pengeluaran tidak boleh melebihi sisa saldo
        elif nominal > saldo_saat_ini:
            st.error(f"❌ Transaksi ditolak! Nominal (Rp {nominal:,.0f}) melebihi sisa saldo kas (Rp {saldo_saat_ini:,.0f}).")
        else:
            data_baru = {
                "tanggal": str(tanggal),
                "jenis": "Pengeluaran",
                "kategori": kategori,
                "nama_ket": f"{keperluan} (PJ: {pj})",
                "nominal": nominal
            }
            st.session_state["transaksi"].append(data_baru)
            st.success(f"Pengeluaran untuk '{keperluan}' sebesar Rp {nominal:,.0f} berhasil dicatat!")
            st.rerun() # Refresh halaman agar info sisa saldo di atas langsung ter-update
elif opsi == "laporan kas":
    st.set_page_config(page_title="Laporan Kas", page_icon="📑", layout="wide")

    if "transaksi" not in st.session_state:
        st.session_state["transaksi"] = []

    st.title("📑 Laporan & Riwayat Mutasi Kas")

    data_semua = st.session_state["transaksi"]

    if len(data_semua) == 0:
        st.info("Belum ada data transaksi untuk ditampilkan. Silakan input di halaman Pemasukan atau Pengeluaran.")
    else:
        # 1. BAGIAN FILTER DATA
        st.subheader("🔍 Filter Riwayat Transaksi")
        col1, col2 = st.columns(2)
    
        with col1:
            filter_jenis = st.selectbox("Filter Jenis Transaksi", ["Semua", "Pemasukan", "Pengeluaran"])
        with col2:
            # Mengambil daftar kategori unik yang ada di data
            semua_kategori = ["Semua"] + list(set(item["kategori"] for item in data_semua))
            filter_kategori = st.selectbox("Filter Kategori", semua_kategori)

        # Proses penyaringan data menggunakan perulangan & percabangan
        hasil_filter = []
        for item in data_semua:
            cocok_jenis = (filter_jenis == "Semua") or (item["jenis"] == filter_jenis)
            cocok_kategori = (filter_kategori == "Semua") or (item["kategori"] == filter_kategori)
        
            if cocok_jenis and cocok_kategori:
                hasil_filter.append(item)

        # Menampilkan tabel hasil filter
        st.dataframe(hasil_filter, use_container_width=True)

        st.divider()

        # 2. REKAP PENGELUARAN PER KATEGORI
        st.subheader("📊 Rekap Pengeluaran per Kategori")
        rekap_kategori = {}
        for item in data_semua:
            if item["jenis"] == "Pengeluaran":
                kat = item["kategori"]
                if kat in rekap_kategori:
                    rekap_kategori[kat] += item["nominal"]
                else:
                    rekap_kategori[kat] = item["nominal"]

        if len(rekap_kategori) == 0:
            st.write("Belum ada data pengeluaran.")
        else:
            for kat, total in rekap_kategori.items():
                st.write(f"- **{kat}**: Rp {total:,.0f}".replace(",", "."))

        st.divider()

        # 3. FITUR DOWNLOAD CSV & RESET DATA
        col_dl, col_reset = st.columns(2)

        with col_dl:
            # Mengubah list of dictionary menjadi file CSV di memori menggunakan modul bawaan 'csv'
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=["tanggal", "jenis", "kategori", "nama_ket", "nominal"])
            writer.writeheader()
            writer.writerows(hasil_filter)
            csv_data = output.getvalue()

            st.download_button(
                label="📥 Unduh Laporan (CSV / Excel)",
                data=csv_data,
                file_name="laporan_uang_kas.csv",
                mime="text/csv"
            )

        with col_reset:
            if st.button("🗑️ Hapus Semua Data Kas", type="primary"):
                st.session_state["transaksi"] = []
                st.warning("Semua data transaksi telah dikosongkan!")
                st.rerun()