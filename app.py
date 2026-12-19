from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


def hitung_determinan_detail(matrix):
    """Menghitung determinan sekaligus mengembalikan langkah ekspansi kofaktor."""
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
                "minor": sub_matrix,
                "det_minor": round(sub_det, 4),
                "rumus_minor": sub_langkah if n == 3 else f"det = {round(sub_det, 4)}",
                "kontribusi": round(kontribusi, 4),
            }
        )

    ekspansi_str = " ".join(suku_teks) + f" = {round(det, 4)}"
    return det, {"ekspansi": ekspansi_str, "rincian": rincian_minor}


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
        label_var = ["x", "y", "z", "w"]
        n = len(matrix)

        det_utama, detail_utama = hitung_determinan_detail(matrix)

        hasil = {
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
