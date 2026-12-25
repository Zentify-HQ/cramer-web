from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


def get_label_variabel(n):
    """Menghasilkan label variabel sesuai ordo matriks."""
    if n <= 4:
        return ["x", "y", "z", "w"][:n]
    return [f"x{i+1}" for i in range(n)]


def hitung_determinan_gauss(matrix):
    """Menghitung determinan menggunakan Eliminasi Gauss (O(n^3)), aman untuk ordo hingga 10x10."""
    n = len(matrix)
    m = [row[:] for row in matrix]
    det = 1.0
    swaps = 0

    for i in range(n):
        # Partial pivoting untuk stabilitas numerik
        pivot_row = max(range(i, n), key=lambda r: abs(m[r][i]))
        if abs(m[pivot_row][i]) < 1e-12:
            return 0.0, {
                "metode": "Eliminasi Gauss (Segitiga Atas)",
                "catatan": f"Ditemukan pivot nol pada kolom {i+1}, sehingga determinan bernilai 0.",
                "diagonal": [],
                "swaps": swaps,
                "upper": [[round(v, 4) for v in row] for row in m],
            }

        if pivot_row != i:
            m[i], m[pivot_row] = m[pivot_row], m[i]
            swaps += 1

        pivot = m[i][i]
        det *= pivot

        for r in range(i + 1, n):
            factor = m[r][i] / pivot
            for c in range(i, n):
                m[r][c] -= factor * m[i][c]

    if swaps % 2 == 1:
        det = -det

    diagonal = [round(m[i][i], 4) for i in range(n)]
    tanda = "(-1)" if swaps % 2 == 1 else "(+1)"
    ekspansi_str = (
        f"{tanda} × " + " × ".join([str(d) for d in diagonal]) + f" = {round(det, 4)}"
    )

    return det, {
        "metode": "Eliminasi Gauss (Segitiga Atas)",
        "catatan": f"Terdapat {swaps} kali pertukaran baris (tanda determinan: {tanda}).",
        "ekspansi": ekspansi_str,
        "upper": [[round(v, 4) for v in row] for row in m],
    }


def hitung_determinan_detail(matrix):
    """Memilih Ekspansi Kofaktor untuk ordo ≤ 3 dan Eliminasi Gauss untuk ordo ≥ 4."""
    n = len(matrix)

    if n == 1:
        val = round(matrix[0][0], 4)
        return val, f"{val}"

    if n == 2:
        a, b = matrix[0][0], matrix[0][1]
        c, d = matrix[1][0], matrix[1][1]
        val = a * d - b * c
        langkah = f"({a} × {d}) - ({b} × {c}) = {round(a*d, 4)} - {round(b*c, 4)} = {round(val, 4)}"
        return val, langkah

    # Ordo 4x4 hingga 10x10 menggunakan Eliminasi Gauss agar cepat & tidak timeout
    if n >= 4:
        return hitung_determinan_gauss(matrix)

    # Ordo 3x3 menggunakan Ekspansi Kofaktor lengkap
    det = 0
    suku_teks = []
    rincian_minor = []

    for c in range(n):
        elemen = matrix[0][c]
        sub_matrix = [row[:c] + row[c + 1 :] for row in matrix[1:]]
        tanda = (-1) ** c
        tanda_str = "+" if tanda == 1 else "-"

        sub_det, sub_langkah = hitung_determinan_detail(sub_matrix)
        kontribusi = tanda * elemen * sub_det
        det += kontribusi

        if c == 0:
            suku_teks.append(f"{elemen}({round(sub_det, 4)})")
        else:
            suku_teks.append(f"{tanda_str} {elemen}({round(sub_det, 4)})")

        rincian_minor.append(
            {
                "posisi": f"M₁{c+1}",
                "tanda": tanda_str,
                "elemen": elemen,
                "det_minor": round(sub_det, 4),
                "rumus_minor": sub_langkah,
            }
        )

    ekspansi_str = " ".join(suku_teks) + f" = {round(det, 4)}"
    return det, {
        "metode": "Ekspansi Kofaktor (Baris 1)",
        "ekspansi": ekspansi_str,
        "rincian": rincian_minor,
    }


def ganti_kolom(matrix, col_idx, konstanta):
    new_matrix = [row[:] for row in matrix]
    for i in range(len(matrix)):
        new_matrix[i][col_idx] = konstanta[i]
    return new_matrix


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/hitung", methods=["POST"])
def hitung():
    try:
        data = request.get_json()
        matrix = data["matrix"]
        konstanta = data["konstanta"]
        n = len(matrix)

        if n < 2 or n > 10:
            return (
                jsonify({"error": "Ordo matriks harus antara 2×2 hingga 10×10."}),
                400,
            )

        label_var = get_label_variabel(n)
        det_utama, detail_utama = hitung_determinan_detail(matrix)

        hasil = {
            "ordo": n,
            "label_var": label_var,
            "matrix_utama": matrix,
            "det_utama": round(det_utama, 4),
            "detail_utama": detail_utama,
            "langkah_variabel": [],
            "solusi": None,
            "pesan": "",
        }

        if abs(det_utama) < 1e-9:
            hasil["pesan"] = (
                "Determinan utama (D) = 0. Sistem tidak memiliki solusi tunggal, sehingga Aturan Cramer tidak dapat dilanjutkan."
            )
            return jsonify(hasil)

        solusi = []
        for i in range(n):
            m_i = ganti_kolom(matrix, i, konstanta)
            d_i, detail_i = hitung_determinan_detail(m_i)
            nilai_var = round(d_i / det_utama, 4)
            solusi.append(nilai_var)

            hasil["langkah_variabel"].append(
                {
                    "var": label_var[i],
                    "matrix": m_i,
                    "det": round(d_i, 4),
                    "detail": detail_i,
                    "nilai": nilai_var,
                }
            )

        hasil["solusi"] = solusi
        hasil["pesan"] = "Perhitungan selesai menggunakan Aturan Cramer."
        return jsonify(hasil)

    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True)
