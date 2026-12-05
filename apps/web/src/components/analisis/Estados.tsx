"use client";

// Estados compartidos del análisis: 24 (sin análisis), 25 (error con «Reintentar») y sin competidores (HU-009 esc. 2)
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { api, ErrorApi } from "@/lib/api";
import { ERRORES, EN_CURSO, km, radiosMayores, type EstadoAnalisis } from "@/lib/analisis";
import { Aviso, Boton } from "@/components/ui/Controles";
import { MapaBrujula } from "./Ilustracion";
import { EstadoError } from "@/components/ui/EstadoError";

export type Carga = { tipo: "cargando" } | { tipo: "sin" } | { tipo: "error"; mensaje: string; e?: ErrorApi } | { tipo: "ok"; a: EstadoAnalisis };

/** Lee el análisis actual. Si está en curso, lleva a la pantalla 08. */
export function useAnalisisActual(): [Carga, (a: EstadoAnalisis) => void] {
  const router = useRouter();
  const [c, setC] = useState<Carga>({ tipo: "cargando" });
  useEffect(() => {
    api<EstadoAnalisis>("/analisis/actual")
      .then((a) => (EN_CURSO.has(a.estado) ? router.replace("/analisis") : setC({ tipo: "ok", a })))
      .catch((e: ErrorApi) => setC(e?.status === 404 ? { tipo: "sin" } : { tipo: "error", mensaje: e?.message ?? "Error", e }));
  }, [router]);
  return [c, (a) => setC({ tipo: "ok", a })];
}

/** 24_estado_vacio_sin_plan · HU-026 esc. 1: sin plan, con el progreso del onboarding y «Empezar ahora». */
export function SinAnalisis() {
  const [paso, setPaso] = useState<number | null>(null);
  useEffect(() => { api<{ onboarding_paso: number }>("/negocio").then((n) => setPaso(n.onboarding_paso)).catch(() => setPaso(0)); }, []);
  const p = Math.min(paso ?? 0, 4);
  return (
    <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-16 text-center shadow-tarjeta">
      <MapaBrujula tam={240} />
      <h3 className="mt-4 text-2xl font-bold">Aún no tienes un plan</h3>
      <p className="mt-2 max-w-md text-tinta-suave">Completa 4 pasos y en minutos tendrás tu plan estratégico.</p>
      <Link href="/onboarding" className="mt-6 inline-flex h-12 items-center rounded-control bg-terracota px-8 font-semibold text-white hover:brightness-95">
        {p > 0 ? "Continuar" : "Empezar ahora"}
      </Link>
      {paso !== null && (
        <div className="mt-6 w-full max-w-[280px]">
          <div className="h-2 rounded-full bg-indigo-suave" role="progressbar" aria-valuemin={0} aria-valuemax={4} aria-valuenow={p}>
            <div className="h-2 rounded-full bg-terracota" style={{ width: `${Math.max(p, 1) * 25}%` }} />
          </div>
          <p className="mt-2 text-[14px] text-tinta-suave">Llevas {p} de 4 pasos</p>
        </div>
      )}
    </section>
  );
}

export function ErrorAnalisis({ a }: { a: EstadoAnalisis }) {
  const router = useRouter();
  const [enviando, setEnviando] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  async function reintentar() {
    setEnviando(true);
    try {
      await api(`/analisis/${a.id}/reintentar`, { method: "POST" });
      router.push("/analisis");
    } catch (e) {
      setErr((e as ErrorApi).message);
      setEnviando(false);
    }
  }
  return (
    <section className="grid place-items-center px-6 py-14 text-center">
      <MapaBrujula error tam={290} />
      <h2 className="mt-8 text-[30px] font-bold sm:text-[38px]">No pudimos terminar tu análisis</h2>
      <p className="mt-3 text-[17px] text-tinta-suave">{ERRORES[a.error_codigo ?? ""] ?? ERRORES["ANL-500"]}</p>
      {err && <div className="mt-4"><Aviso>{err}</Aviso></div>}
      <div className="mt-6 flex gap-4">
        <Boton onClick={reintentar} disabled={enviando}>{enviando ? "Reintentando…" : "Reintentar"}</Boton>
        <Boton variante="secundario" onClick={() => router.push("/inicio")}>Volver al inicio</Boton>
      </div>
      <p className="mt-6 text-[14px] text-tinta-suave">Código de error: {a.error_codigo ?? "ANL-500"}</p>
    </section>
  );
}

export function SinCompetidores({ a }: { a: EstadoAnalisis }) {
  const router = useRouter();
  const [enviando, setEnviando] = useState<number | null>(null);
  const [err, setErr] = useState<string | null>(null);
  async function ampliar(r: number) {
    setEnviando(r);
    setErr(null);
    try {
      // La zona del negocio también se actualiza para que el siguiente plan use el radio nuevo
      const n = await api<{ zona: { lat: number | null; lng: number | null; distrito_respaldo: string | null } | null }>("/negocio");
      if (n.zona) await api("/negocio/zona", { method: "PUT", json: { ...n.zona, radio_km: r } });
      await api(`/analisis/${a.id}/ampliar`, { method: "POST", json: { radio_km: r } });
      router.push("/analisis");
    } catch (e) {
      setErr((e as ErrorApi).message);
      setEnviando(null);
    }
  }
  return (
    <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-14 text-center shadow-tarjeta">
      <MapaBrujula tam={240} />
      <h3 className="mt-6 text-2xl font-bold">No encontramos competidores en {km(a.radio_km)}</h3>
      <p className="mt-2 max-w-md text-tinta-suave">Amplía el radio de búsqueda para comparar tu negocio con más reposterías.</p>
      {err && <div className="mt-4"><Aviso>{err}</Aviso></div>}
      <div className="mt-6 flex flex-wrap justify-center gap-3">
        {radiosMayores(a.radio_km).map((r) => (
          <Boton key={r} variante={r === radiosMayores(a.radio_km)[0] ? "primario" : "secundario"} disabled={enviando !== null}
            onClick={() => ampliar(r)}>
            {enviando === r ? "Ampliando…" : `Ampliar a ${km(r)}`}
          </Boton>
        ))}
      </div>
    </section>
  );
}

export function Demo({ a }: { a: EstadoAnalisis }) {
  if (a.fuente !== "dataset_semilla") return null;
  return (
    <span className="inline-flex rounded-full bg-indigo-suave px-3 py-1 text-[13px] text-indigo"
      title="Competidores ficticios generados por el dataset semilla (el grounding con Google Maps no está en el nivel gratuito de la Gemini API)">
      Datos de demostración
    </span>
  );
}

/** Posicionamiento, 4P, Promociones y Plan: el texto lo escribe la IA (Gemini en la nube). Los competidores de
 * demostración solo se ven con nombre en el Radar, que es la única pantalla con la etiqueta «Datos de demostración». */
export function OrigenIA({ a }: { a: EstadoAnalisis }) {
  return (
    <span className="inline-flex rounded-full bg-indigo-suave px-3 py-1 text-[13px] text-indigo"
      title={a.fuente === "dataset_semilla"
        ? "Escrito por la IA a partir de tu negocio y de los competidores del radar (estos son de demostración)"
        : "Escrito por la IA a partir de tu negocio y de los competidores del radar"}>
      Generado con IA
    </span>
  );
}

/** Envoltura para Radar, Posicionamiento y 4P: resuelve los estados y solo dibuja con un análisis útil. */
export function ConAnalisis({ children }: { children: (a: EstadoAnalisis) => ReactNode }) {
  const [c] = useAnalisisActual();
  if (c.tipo === "cargando") return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  if (c.tipo === "sin") return <SinAnalisis />;
  if (c.tipo === "error") return <EstadoError error={c.e ?? c.mensaje} />;
  if (c.a.estado === "fallido") return <ErrorAnalisis a={c.a} />;
  if (c.a.competidores_encontrados === 0) return <SinCompetidores a={c.a} />;
  return <>{children(c.a)}</>;
}
