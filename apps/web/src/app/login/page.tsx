"use client";

// 03_login · HU-002 y HU-004 esc. 3
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState, type FormEvent } from "react";
import { api, ErrorApi, type Usuario } from "@/lib/api";
import { rutaInicio } from "@/lib/reglas";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { Despertando } from "@/components/ui/Despertando";
import { Logo } from "@/components/ui/Icono";

const MOTIVOS: Record<string, string> = {
  expirada: "Tu sesión expiró. Inicia sesión de nuevo.",
  salida: "Cerraste sesión correctamente.",
  eliminada: "Tu cuenta fue eliminada. Gracias por usar Rumbo.",
};

function FormLogin() {
  const router = useRouter();
  const motivo = useSearchParams().get("motivo") ?? "";
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState<ErrorApi | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setErr(null);
    try {
      const u = await api<Usuario>("/auth/login", { method: "POST", json: { email, password } });
      router.replace(rutaInicio(u.rol));
    } catch (x) {
      setErr(x as ErrorApi);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={enviar} className="w-full max-w-[440px] space-y-5 rounded-tarjeta border border-arena bg-white p-8 shadow-tarjeta">
      <div className="flex justify-center"><Logo /></div>
      <h1 className="text-center text-2xl font-bold">Bienvenido de vuelta</h1>
      <Despertando />
      {MOTIVOS[motivo] && !err && <Aviso tipo={motivo === "salida" || motivo === "eliminada" ? "exito" : "info"}>{MOTIVOS[motivo]}</Aviso>}
      <Campo id="email" type="email" etiqueta="Correo" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required />
      <Campo id="password" type="password" etiqueta="Contraseña" value={password} onChange={(e) => setPassword(e.target.value)}
        autoComplete="current-password" required error={err && err.status !== 422 ? err.message : undefined} />
      <span className="block text-right text-sm text-tinta-suave" title="Disponible en una fase posterior">¿Olvidaste tu contraseña?</span>
      <Boton type="submit" variante="indigo" ancho disabled={enviando || !email || !password}>
        {enviando ? "Ingresando…" : "Ingresar"}
      </Boton>
      <p className="text-center text-sm text-tinta-suave">
        ¿Nuevo en Rumbo? <Link href="/registro" className="font-semibold text-indigo">Crea tu cuenta</Link>
      </p>
    </form>
  );
}

export default function Login() {
  return (
    <main className="grid min-h-screen place-items-center p-6">
      <Suspense><FormLogin /></Suspense>
    </main>
  );
}
