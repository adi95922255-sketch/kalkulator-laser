import streamlit as st

# Konfigurasi halaman
st.set_page_config(
    page_title="Aplikasi Nota Laser Cutting", page_icon="🖨️", layout="centered"
)

st.title("🖨️ Kalkulator Nota Laser Cutting")

# Inisialisasi Session State untuk menyimpan daftar pesanan
if "daftar_pesanan" not in st.session_state:
  st.session_state.daftar_pesanan = []

# Input Data Pemesan dan Bahan
nama_pelanggan = st.text_input("Nama Pemesan:", value="")

pilihan_bahan = ["Plat Hitam", "Galvanis", "Stanlis", "MDF", "ACP"]
jenis_bahan = st.selectbox("Jenis Bahan", pilihan_bahan)

# Nilai default otomatis berdasarkan jenis bahan
default_values = {
    "Plat Hitam": {"harga": 350000.0, "tebal": 1.5},
    "Galvanis": {"harga": 300000.0, "tebal": 1.2},
    "Stanlis": {"harga": 500000.0, "tebal": 1.0},
    "MDF": {"harga": 200000.0, "tebal": 3.0},
    "ACP": {"harga": 250000.0, "tebal": 4.0},
}

def_harga = default_values.get(jenis_bahan, {"harga": 250000.0, "tebal": 1.0})[
    "harga"
]
def_tebal = default_values.get(jenis_bahan, {"harga": 250000.0, "tebal": 1.0})[
    "tebal"
]

col1, col2 = st.columns(2)
with col1:
  harga_per_meter = st.number_input(
      "Harga Per Meter (Rp):", min_value=0.0, value=def_harga, step=1000.0
  )
with col2:
  tebal = st.number_input(
      "Ketebalan (mm):", min_value=0.0, value=def_tebal, step=0.1
  )

col3, col4, col5 = st.columns(3)
with col3:
  panjang = st.number_input("Panjang (cm):", min_value=0.0, value=0.0, step=1.0)
with col4:
  lebar = st.number_input("Lebar (cm):", min_value=0.0, value=0.0, step=1.0)
with col5:
  jumlah = st.number_input("Jumlah (Pcs):", min_value=1, value=1, step=1)

# Tombol Tambah Item
if st.button("+ Tambah Ukuran Ini ke Daftar", type="primary"):
  if panjang > 0 and lebar > 0 and jumlah > 0:
    luas_pcs_m2 = (panjang * lebar) / 10000
    total_luas_m2 = luas_pcs_m2 * jumlah
    subtotal = total_luas_m2 * harga_per_meter

    item = {
        "bahan": jenis_bahan,
        "harga_meter": harga_per_meter,
        "tebal": tebal,
        "panjang": panjang,
        "lebar": lebar,
        "jumlah": jumlah,
        "subtotal": subtotal,
        "luas_m2": total_luas_m2,
    }
    st.session_state.daftar_pesanan.append(item)
    st.success("Item berhasil ditambahkan ke daftar!")
    st.rerun()
  else:
    st.warning("Mohon isi Panjang, Lebar, dan Jumlah dengan benar (> 0).")

# Menampilkan Daftar Pesanan yang Sudah Masuk
if st.session_state.daftar_pesanan:
  st.markdown("---")
  st.subheader("Daftar Item Pesanan:")

  for i, item in enumerate(st.session_state.daftar_pesanan, 1):
    p_str = f"{item['panjang']:g}"
    l_str = f"{item['lebar']:g}"
    j_str = f"{item['jumlah']}pcs"
    luas_str = f"{item['luas_m2']:g}"

    col_item, col_del = st.columns([5, 1])
    with col_item:
      st.text(f"{i}. {p_str} x {l_str} x {j_str} = {luas_str} m")
    with col_del:
      if st.button("Delete", key=f"del_{i}"):
        st.session_state.daftar_pesanan.pop(i - 1)
        st.rerun()

  # Tombol Aksi Akhir
  col_act1, col_act2 = st.columns(2)
  with col_act1:
    if st.button("Cetak Total Keseluruhan Nota"):
      st.session_state.tampilkan_nota = True
  with col_act2:
    if st.button("Reset / Kosongkan Semua"):
      st.session_state.daftar_pesanan = []
      if "tampilkan_nota" in st.session_state:
        del st.session_state.tampilkan_nota
      st.rerun()

# Area Tampilan Nota Akhir
if st.session_state.get("tampilkan_nota", False) and st.session_state.daftar_pesanan:
  st.markdown("---")
  st.subheader("Hasil Nota Akhir:")

  nama_pemesan = nama_pelanggan if nama_pelanggan else "Umum"

  nota_text = "========== NOTA LASER CUTTING ==========\n"
  nota_text += f"Nama Pemesan : {nama_pemesan}\n"
  nota_text += "----------------------------------------\n"
  nota_text += "Rincian Jasa:\n"

  total_keseluruhan = 0
  for i, item in enumerate(st.session_state.daftar_pesanan, 1):
    item["harga_meter"] = harga_per_meter
    item["subtotal"] = item["luas_m2"] * harga_per_meter
    total_keseluruhan += item["subtotal"]

    p_str = f"{item['panjang']:g}"
    l_str = f"{item['lebar']:g}"
    j_str = f"{item['jumlah']}pcs"
    luas_str = f"{item['luas_m2']:g}"

    nota_text += f"{i}.  {p_str:>3}  x  {l_str:<3}  x  {j_str:<5}  =  {luas_str}\n"

  last_item_luas = (
      st.session_state.daftar_pesanan[-1]["luas_m2"]
      if st.session_state.daftar_pesanan
      else 1
  )
  total_luas_keseluruhan = total_keseluruhan / harga_per_meter

  nota_text += f"                    Total  =  {total_luas_keseluruhan:g}  Meter\n"
  nota_text += "----------------------------------------\n"

  harga_str = f"{harga_per_meter:,.0f}".replace(",", ".")
  total_str = f"Rp {total_keseluruhan:,.0f}".replace(",", ".")
  luas_total_str = f"{total_luas_keseluruhan:g}"

  nota_text += f"      {harga_str}  x  {luas_total_str}  =  {total_str}\n"
  nota_text += "========================================"

  st.code(nota_text, language="text")
