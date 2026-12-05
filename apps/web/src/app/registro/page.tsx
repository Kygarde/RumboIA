"use client";

// 02_registro · HU-001
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { api, ErrorApi } from "@/lib/api";
import { reglasPassword } from "@/lib/reglas";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { Despertando } from "@/components/ui/Despertando";
import { Icono, Logo } from "@/components/ui/Icono";

type Rol = "emprendedor" | "aliado";

export default function Registro() {
  const router = useRouter();
  const [rol, setRol] = useState<Rol>("emprendedor");
  const [f, setF] = useState({ nombre: "", email: "", password: "", acepta: false });
  const [err, setErr] = useState<ErrorApi | null>(null);
  const [enviando, setEnviando] = useState(false);
  const reglas = reglasPassword(f.password);
  const valido = f.nombre.trim().length >= 2 && f.email.includes("@") && reglas.every((r) => r.ok) && f.acepta;

  async function enviar(e: FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setErr(null);
    try {
      await api("/auth/registro", { method: "POST", json: { nombre: f.nombre, email: f.email, password: f.password, rol, acepta_terminos: f.acepta } });
      await api("/auth/login", { method: "POST", json: { email: f.email, password: f.password } });
      router.replace(rol === "aliado" ? "/aliado" : "/onboarding");  // 02 → 04: el emprendedor empieza su onboarding
    } catch (x) {
      setErr(x as ErrorApi);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="grid min-h-screen md:grid-cols-[2fr_3fr]">
      <aside className="hidden flex-col justify-between bg-indigo p-12 text-white md:flex">
        <Logo claro />
        <p className="font-titulo text-4xl font-bold leading-tight">Empieza con el pie derecho</p>
        <span className="text-sm text-white/70">Plan estratégico para microemprendedores</span>
      </aside>
      <main className="flex items-center justify-center bg-white p-6">
        <form onSubmit={enviar} className="w-full max-w-md space-y-5" noValidate>
          <h1 className="text-3xl font-bold">Crea tu cuenta</h1>
          <Despertando />
          <fieldset className="grid grid-cols-2 gap-3">
            <legend className="sr-only">Tipo de cuenta</legend>
            {(["emprendedor", "aliado"] as Rol[]).map((r) => (
              <button type="button" key={r} onClick={() => setRol(r)} aria-pressed={rol === r}
                className={`rounded-tarjeta border-2 p-4 text-left font-semibold transition ${rol === r ? "border-terracota bg-terracota/5" : "border-arena"}`}>
                {r === "emprendedor" ? "Soy emprendedor" : "Soy aliado"}
                <span className="mt-1 block text-xs font-normal text-tinta-suave">
                  {r === "emprendedor" ? "Quiero mi plan de marketing" : "Ofrezco servicios a negocios"}
                </span>
              </button>
            ))}
          </fieldset>
          {err && !err.problema.errores && <Aviso>{err.message}</Aviso>}
          <Campo id="nombre" etiqueta="Nombre completo" value={f.nombre} onChange={(e) => setF({ ...f, nombre: e.target.value })}
            error={err?.delCampo("nombre")} autoComplete="name" />
          <Campo id="email" type="email" etiqueta="Correo" value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })}
            error={err?.status === 409 ? "Este correo ya está registrado" : err?.delCampo("email")} autoComplete="email" />
          <Campo id="password" type="password" etiqueta="Contraseña" value={f.password}
            onChange={(e) => setF({ ...f, password: e.target.value })} error={err?.delCampo("password")} autoComplete="new-password"
            ayuda={
              <ul className="space-y-0.5 text-[13px]" aria-live="polite">
                {reglas.map((r) => (
                  <li key={r.texto} className={`flex items-center gap-1.5 ${r.ok ? "text-menta-texto" : "text-tinta-suave"}`}>
                    <Icono nombre={r.ok ? "check" : "alerta"} tam={14} />{r.texto}
                  </li>
                ))}
              </ul>
            } />
          <label className="flex items-start gap-3 text-sm">
            <input type="checkbox" className="mt-0.5 h-4 w-4 accent-indigo" checked={f.acepta}
              onChange={(e) => setF({ ...f, acepta: e.target.checked })} />
            Acepto los términos y la política de privacidad
          </label>
          <Boton type="submit" ancho disabled={!valido || enviando}>{enviando ? "Creando…" : "Crear cuenta"}</Boton>
          <p className="text-center text-sm text-tinta-suave">
            ¿Ya tienes cuenta? <Link href="/login" className="font-semibold text-indigo">Inicia sesión</Link>
          </p>
        </form>
      </main>
    </div>
  );
}
