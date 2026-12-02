"""Koneksi PostgreSQL (opsional). Jika database mati / belum diatur, aplikasi tetap
berjalan memakai katalog di memori (GLASSES_CATALOG) dan log dilewati.

Atur lewat environment variable, contoh (PowerShell):
    $env:DATABASE_URL = "postgresql://postgres:PASSWORD_ANDA@localhost:5432/framefit_db"
"""
import logging
import os

log = logging.getLogger("framefit.db")

DATABASE_URL = os.getenv("DATABASE_URL", "")

try:
    import psycopg2
except ImportError:  # paket belum dipasang
    psycopg2 = None


def _connect():
    if not DATABASE_URL or psycopg2 is None:
        return None
    try:
        return psycopg2.connect(DATABASE_URL, connect_timeout=3)
    except Exception as exc:
        log.warning("Tidak bisa terhubung ke PostgreSQL: %s", exc)
        return None


def fetch_recommendations(face_shape: str, limit: int | None = None):
    """Rekomendasi dari tabel glasses + face_shape_frames. None bila DB tidak tersedia/kosong."""
    conn = _connect()
    if conn is None:
        return None
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT g.id, g.name, g.style, g.description
                FROM face_shape_frames f
                JOIN glasses g ON g.id = f.glasses_id
                WHERE f.face_shape = %s AND g.is_active
                ORDER BY f.priority, g.id
                LIMIT %s
                """,
                (face_shape, limit),  # LIMIT NULL = tanpa batas
            )
            rows = cur.fetchall()
        if not rows:
            return None
        return [{"id": r[0], "name": r[1], "style": r[2], "description": r[3]} for r in rows]
    except Exception as exc:
        log.warning("Gagal membaca rekomendasi dari DB: %s", exc)
        return None
    finally:
        conn.close()


def log_prediction(face_shape: str, confidence: float, styles: list[str]) -> None:
    """Simpan satu baris ke prediction_logs. Gagal = diabaikan (tidak mengganggu pengguna)."""
    conn = _connect()
    if conn is None:
        return
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO prediction_logs (face_shape, confidence, recommended_styles) "
                "VALUES (%s, %s, %s)",
                (face_shape, confidence, styles),
            )
    except Exception as exc:
        log.warning("Gagal menyimpan prediction_logs: %s", exc)
    finally:
        conn.close()
