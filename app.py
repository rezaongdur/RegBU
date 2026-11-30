import os
import sqlite3
import base64
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, make_response
from werkzeug.utils import secure_filename
import weasyprint

app = Flask(__name__)
app.secret_key = "kunci_rahasia_dokumen_bisnis_lokal"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# --- DATABASE INITIALIZATION ---
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_perusahaan TEXT NOT NULL,
            nama_pimpinan TEXT NOT NULL,
            jabatan_pimpinan TEXT DEFAULT 'Direktur',
            kop_atas TEXT,
            kop_bawah TEXT,
            ttd_img TEXT,
            stempel_img TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# --- HELPER FUNCTIONS ---
def save_uploaded_file(file_obj, prefix):
    if file_obj and file_obj.filename != "":
        ext = os.path.splitext(file_obj.filename)[1].lower()
        filename = f"{prefix}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}{ext}"
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file_obj.save(filepath)
        return filename
    return None

def image_to_base64(filename):
    """Konversi gambar lokal ke Base64 agar 100% terbaca oleh WeasyPrint."""
    if not filename:
        return None
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if not os.path.exists(filepath):
        return None
    ext = os.path.splitext(filename)[1].lower().replace(".", "")
    if ext == "jpg":
        ext = "jpeg"
    with open(filepath, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/{ext};base64,{encoded}"

def terbilang(n):
    """Konversi angka integer ke teks Terbilang Bahasa Indonesia."""
    angka = ["", "Satu", "Dua", "Tiga", "Empat", "Lima", "Enam", "Tujuh", "Delapan", "Sembilan", "Sepuluh", "Sebelas"]
    n = int(round(n))
    if n < 0:
        return "Minus " + terbilang(abs(n))
    elif n < 12:
        return angka[n]
    elif n < 20:
        return terbilang(n - 10) + " Belas"
    elif n < 100:
        return terbilang(n // 10) + " Puluh " + terbilang(n % 10)
    elif n < 200:
        return "Seratus " + terbilang(n - 100)
    elif n < 1000:
        return terbilang(n // 100) + " Ratus " + terbilang(n % 100)
    elif n < 2000:
        return "Seribu " + terbilang(n - 1000)
    elif n < 1000000:
        return terbilang(n // 1000) + " Ribu " + terbilang(n % 1000)
    elif n < 1000000000:
        return terbilang(n // 1000000) + " Juta " + terbilang(n % 1000000)
    elif n < 1000000000000:
        return terbilang(n // 1000000000) + " Miliar " + terbilang(n % 1000000000)
    else:
        return terbilang(n // 1000000000000) + " Triliun " + terbilang(n % 1000000000000)

@app.template_filter("rupiah")
def format_rupiah(value):
    try:
        val = float(value)
        return f"Rp {val:,.0f}".replace(",", ".")
    except (ValueError, TypeError):
        return "Rp 0"

@app.template_filter("angka_indo")
def format_angka(value):
    try:
        val = float(value)
        if val.is_integer():
            return f"{int(val):,}".replace(",", ".")
        return f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "0"

# --- ROUTES: MASTER DATA PERUSAHAAN ---
@app.route("/")
def index():
    conn = get_db()
    companies = conn.execute("SELECT * FROM companies ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", companies=companies, edit_company=None)

@app.route("/company/save", methods=["POST"])
def save_company():
    company_id = request.form.get("company_id")
    nama_perusahaan = request.form.get("nama_perusahaan")
    nama_pimpinan = request.form.get("nama_pimpinan")
    jabatan_pimpinan = request.form.get("jabatan_pimpinan") or "Direktur"

    kop_atas = save_uploaded_file(request.files.get("kop_atas"), "kop_atas")
    kop_bawah = save_uploaded_file(request.files.get("kop_bawah"), "kop_bawah")
    ttd_img = save_uploaded_file(request.files.get("ttd_img"), "ttd")
    stempel_img = save_uploaded_file(request.files.get("stempel_img"), "stempel")

    conn = get_db()
    if company_id:  # Mode Edit
        existing = conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()
        kop_atas = kop_atas or existing["kop_atas"]
        kop_bawah = kop_bawah or existing["kop_bawah"]
        ttd_img = ttd_img or existing["ttd_img"]
        stempel_img = stempel_img or existing["stempel_img"]

        conn.execute("""
            UPDATE companies 
            SET nama_perusahaan=?, nama_pimpinan=?, jabatan_pimpinan=?, kop_atas=?, kop_bawah=?, ttd_img=?, stempel_img=?
            WHERE id=?
        """, (nama_perusahaan, nama_pimpinan, jabatan_pimpinan, kop_atas, kop_bawah, ttd_img, stempel_img, company_id))
        flash("Data perusahaan berhasil diperbarui!", "success")
    else:  # Mode Tambah Baru
        conn.execute("""
            INSERT INTO companies (nama_perusahaan, nama_pimpinan, jabatan_pimpinan, kop_atas, kop_bawah, ttd_img, stempel_img)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nama_perusahaan, nama_pimpinan, jabatan_pimpinan, kop_atas, kop_bawah, ttd_img, stempel_img))
        flash("Perusahaan baru berhasil disimpan!", "success")

    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/company/edit/<int:company_id>")
def edit_company(company_id):
    conn = get_db()
    companies = conn.execute("SELECT * FROM companies ORDER BY id DESC").fetchall()
    edit_data = conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()
    conn.close()
    return render_template("index.html", companies=companies, edit_company=edit_data)

@app.route("/company/delete/<int:company_id>", methods=["POST"])
def delete_company(company_id):
    conn = get_db()
    conn.execute("DELETE FROM companies WHERE id = ?", (company_id,))
    conn.commit()
    conn.close()
    flash("Data perusahaan berhasil dihapus.", "warning")
    return redirect(url_for("index"))

# --- ROUTES: PEMBUATAN DOKUMEN & RENDER PDF ---
@app.route("/create/<int:company_id>")
def create_doc(company_id):
    conn = get_db()
    company = conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()
    conn.close()
    if not company:
        flash("Perusahaan tidak ditemukan.", "danger")
        return redirect(url_for("index"))
    today_str = datetime.now().strftime("%Y-%m-%d")
    return render_template("create_doc.html", company=company, today=today_str)

@app.route("/generate_pdf", methods=["POST"])
def generate_pdf():
    company_id = request.form.get("company_id")
    conn = get_db()
    company = conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()
    conn.close()

    doc_type = request.form.get("doc_type")        # kwitansi | invoice | surat_jalan
    template_id = request.form.get("template_id")  # 1 | 2 | 3 | 4

    # Data Umum
    nomor_dokumen = request.form.get("nomor_dokumen", "-")
    tanggal_raw = request.form.get("tanggal", datetime.now().strftime("%Y-%m-%d"))
    try:
        dt_obj = datetime.strptime(tanggal_raw, "%Y-%m-%d")
        bulan_indo = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        tanggal_fmt = f"{dt_obj.day} {bulan_indo[dt_obj.month]} {dt_obj.year}"
    except Exception:
        tanggal_fmt = tanggal_raw

    kota_ttd = request.form.get("kota_ttd", "Jakarta")
    nama_klien = request.form.get("nama_klien", "-")
    alamat_klien = request.form.get("alamat_klien", "-")

    # Data Khusus Kwitansi
    nominal_kwitansi = float(request.form.get("nominal_kwitansi") or 0)
    untuk_pembayaran = request.form.get("untuk_pembayaran", "-")
    metode_bayar = request.form.get("metode_bayar", "Transfer Bank")

    # Data Khusus Invoice & Surat Jalan (Items Dinamis dari Spreadsheet Grid)
    kode_list = request.form.getlist("item_kode[]")
    nama_list = request.form.getlist("item_nama[]")
    qty_list = request.form.getlist("item_qty[]")
    satuan_list = request.form.getlist("item_satuan[]")
    harga_list = request.form.getlist("item_harga[]")
    ket_list = request.form.getlist("item_ket[]")

    items = []
    subtotal = 0
    for i in range(len(nama_list)):
        if nama_list[i].strip() == "":
            continue
        qty = float(qty_list[i] or 0)
        harga = float(harga_list[i] or 0)
        jumlah = qty * harga
        subtotal += jumlah
        items.append({
            "no": len(items) + 1,
            "kode": kode_list[i] if i < len(kode_list) and kode_list[i].strip() else "-",
            "nama": nama_list[i].strip(),
            "qty": qty,
            "satuan": satuan_list[i] if i < len(satuan_list) and satuan_list[i].strip() else "Unit",
            "harga": harga,
            "jumlah": jumlah,
            "ket": ket_list[i] if i < len(ket_list) and ket_list[i].strip() else "-"
        })

    # Perhitungan Pajak & Diskon Invoice
    diskon_persen = float(request.form.get("diskon_persen") or 0)
    ppn_persen = float(request.form.get("ppn_persen") or 0)
    nominal_diskon = subtotal * (diskon_persen / 100.0)
    dpp = subtotal - nominal_diskon
    nominal_ppn = dpp * (ppn_persen / 100.0)
    grand_total = dpp + nominal_ppn

    # Info Tambahan Invoice
    jatuh_tempo = request.form.get("jatuh_tempo", "-")
    info_rekening = request.form.get("info_rekening", "")

    # Info Tambahan Surat Jalan
    no_po = request.form.get("no_po", "-")
    no_polisi = request.form.get("no_polisi", "-")
    nama_supir = request.form.get("nama_supir", "-")

    # Tentukan Nilai Terbilang
    nilai_terbilang = nominal_kwitansi if doc_type == "kwitansi" else grand_total
    teks_terbilang = " ".join(terbilang(nilai_terbilang).split()) + " Rupiah"

    # Konversi Aset Gambar ke Base64
    assets = {
        "kop_atas": image_to_base64(company["kop_atas"]),
        "kop_bawah": image_to_base64(company["kop_bawah"]),
        "ttd_img": image_to_base64(company["ttd_img"]),
        "stempel_img": image_to_base64(company["stempel_img"]),
    }

    context = {
        "company": company,
        "assets": assets,
        "doc_type": doc_type,
        "template_id": template_id,
        "nomor_dokumen": nomor_dokumen,
        "tanggal": tanggal_fmt,
        "kota_ttd": kota_ttd,
        "nama_klien": nama_klien,
        "alamat_klien": alamat_klien,
        "nominal_kwitansi": nominal_kwitansi,
        "untuk_pembayaran": untuk_pembayaran,
        "metode_bayar": metode_bayar,
        "items": items,
        "subtotal": subtotal,
        "diskon_persen": diskon_persen,
        "nominal_diskon": nominal_diskon,
        "ppn_persen": ppn_persen,
        "nominal_ppn": nominal_ppn,
        "grand_total": grand_total,
        "jatuh_tempo": jatuh_tempo,
        "info_rekening": info_rekening,
        "no_po": no_po,
        "no_polisi": no_polisi,
        "nama_supir": nama_supir,
        "terbilang": teks_terbilang,
    }

    html_string = render_template("pdf_templates.html", **context)
    pdf_bytes = weasyprint.HTML(string=html_string, base_url=BASE_DIR).write_pdf()

    filename = f"{doc_type.upper()}_{nomor_dokumen.replace('/', '-')}.pdf"
    response = make_response(pdf_bytes)
    response.headers["Content-Type"] = "application/pdf"
    action = request.form.get("output_action", "preview")
    disposition = "inline" if action == "preview" else "attachment"
    response.headers["Content-Disposition"] = f'{disposition}; filename="{filename}"'
    return response

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
