import { useState } from "react";
import { useAuth } from "../auth.jsx";

const COMMON = ["12345678", "123456789", "1234567890", "11111111", "00000000", "password", "password1", "qwerty123", "abc12345", "admin123", "password123"];

export function passwordProblem(pw) {
  if (pw.length < 8) return "Kata sandi minimal 8 karakter.";
  if (!/[A-Za-z]/.test(pw) || !/\d/.test(pw)) return "Kata sandi harus mengandung huruf dan angka.";
  if (COMMON.includes(pw.toLowerCase()) || new Set(pw).size < 4) return "Kata sandi terlalu mudah ditebak. Gunakan kombinasi yang lebih unik.";
  return "";
}

function strength(pw) {
  if (!pw) return { level: 0, label: "" };
  let score = 0;
  if (pw.length >= 8) score++;
  if (pw.length >= 12) score++;
  if (/[a-z]/.test(pw) && /[A-Z]/.test(pw)) score++;
  if (/\d/.test(pw) && /[A-Za-z]/.test(pw)) score++;
  if (/[^A-Za-z0-9]/.test(pw)) score++;
  if (passwordProblem(pw)) return { level: 1, label: "Lemah" };
  return score >= 4 ? { level: 3, label: "Kuat" } : { level: 2, label: "Sedang" };
}

export default function AuthPage() {
  const { login, register, notice } = useAuth();
  const [mode, setMode] = useState("login"); // login | register
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [showPw, setShowPw] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const isRegister = mode === "register";
  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (isRegister) {
      const problem = passwordProblem(form.password);
      if (problem) {
        setError(problem);
        return;
      }
    }
    setBusy(true);
    try {
      if (isRegister) await register(form.name.trim(), form.email.trim(), form.password);
      else await login(form.email.trim(), form.password);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <section className="hero auth-hero">
      <div className="hero-copy">
        <p className="eyebrow">Rekomendasi kacamata berbasis AI</p>
        <h1>Temukan kacamata yang <em>pas</em> untuk bentuk wajahmu.</h1>
        <p className="lead">
          Masuk untuk menganalisis bentuk wajah, melihat rekomendasi frame, dan mencobanya langsung sebelum membeli.
        </p>
      </div>

      <div className="card auth-card">
        <div className="auth-tabs" role="tablist">
          <button role="tab" aria-selected={!isRegister} className={!isRegister ? "on" : ""} onClick={() => { setMode("login"); setError(""); }}>
            Masuk
          </button>
          <button role="tab" aria-selected={isRegister} className={isRegister ? "on" : ""} onClick={() => { setMode("register"); setError(""); }}>
            Daftar
          </button>
        </div>

        <form onSubmit={submit} noValidate={false}>
          {notice && !error && <p className="notice" role="status">{notice}</p>}

          {isRegister && (
            <label className="field">
              <span>Nama</span>
              <input value={form.name} onChange={set("name")} required minLength={2} maxLength={60} autoComplete="name" />
            </label>
          )}
          <label className="field">
            <span>Email</span>
            <input type="email" value={form.email} onChange={set("email")} required autoComplete="email" inputMode="email" />
          </label>
          <label className="field">
            <span>Kata sandi</span>
            <div className="pw">
              <input
                type={showPw ? "text" : "password"}
                value={form.password}
                onChange={set("password")}
                required
                minLength={isRegister ? 8 : undefined} title="Minimal 8 karakter, kombinasi huruf dan angka"
                autoComplete={isRegister ? "new-password" : "current-password"}
              />
              <button type="button" className="pw-toggle" onClick={() => setShowPw((v) => !v)} aria-pressed={showPw}>
                {showPw ? "Sembunyikan" : "Tampilkan"}
              </button>
            </div>
            {isRegister && (
              <>
                <div className={`pw-meter lv${strength(form.password).level}`} aria-hidden="true"><i /><i /><i /></div>
                <small className="muted">
                  {form.password ? `Kekuatan: ${strength(form.password).label}. ` : ""}
                  Minimal 8 karakter, kombinasi huruf dan angka.
                </small>
              </>
            )}
          </label>

          {error && <p className="error" role="alert">{error}</p>}

          <button className="btn btn-primary btn-block" disabled={busy}>
            {busy ? "Memproses…" : isRegister ? "Buat akun" : "Masuk"}
          </button>
        </form>

        <p className="muted small auth-switch">
          {isRegister ? "Sudah punya akun?" : "Belum punya akun?"}{" "}
          <button className="link" onClick={() => { setMode(isRegister ? "login" : "register"); setError(""); }}>
            {isRegister ? "Masuk" : "Daftar"}
          </button>
        </p>
      </div>
    </section>
  );
}
