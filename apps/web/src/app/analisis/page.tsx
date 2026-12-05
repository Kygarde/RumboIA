"use client";

// 08_analisis_en_progreso + 25_estado_error · HU-009 (polling del avance por etapas)
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, ErrorApi } from "@/lib/api";
import { EN_CURSO, type EstadoAnalisis } from "@/lib/analisis";
import { Aviso } from "@/components/ui/Controles";
import { Icono, Logo } from "@/components/ui/Icono";
import { MapaBrujula } from "@/components/analisis/Ilustracion";
import { ErrorAnalisis, SinCompetidores } from "@/components/analisis/Estados";

const ICONOS = ["radar", "usuarios", "grafico", "rejilla"] as const;

export default function Analisis() {
  const router = useRouter();
  const [a, setA] = useState<EstadoAnalisis | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let vivo = true;
    let espera: ReturnType<typeof setTimeout>;
    let intentos404 = 0;
    async function leer() {
      try {
        const x = await api<EstadoAnalisis>("/analisis/actual");
        if (!vivo) return;
        setA(x);
        setError(null);
        if (EN_CURSO.has(x.estado)) espera = setTimeout(leer, 1200);
        else if (x.estado === "completado" && x.competidores_encontrados > 0) espera = setTimeout(() => router.replace("/inicio"), 1500);
      } catch (e) {
        const err = e as ErrorApi;
        if (err.status === 401) router.replace("/login");
        // Recién completado el onboarding, el worker tarda unos segundos en crear el análisis (evento asíncrono)
        else if (err.status === 404 && intentos404++ < 15) espera = setTimeout(leer, 1000);
        else if (err.status === 404) router.replace("/inicio");
        else { setError(err.message); espera = setTimeout(leer, 3000); }  // RNF-04: reintenta solo
      }
    }
    void leer();
    return () => { vivo = false; clearTimeout(espera); };
  }, [router]);

  const listo = a?.estado === "completado";
  return (
    <div className="min-h-screen bg-crema">
      <header className="px-6 py-8 sm:px-16"><Link href="/inicio" aria-label="Ir al inicio"><Logo /></Link></header>
      <main className="mx-auto max-w-[640px] px-4 pb-16">
        {error && <Aviso>{error} Reintentando…</Aviso>}
        {!a && !error && <p className="text-center text-tinta-suave" aria-busy="true">Cargando…</p>}
        {a?.estado === "fallido" && <ErrorAnalisis a={a} />}
        {listo && a.competidores_encontrados === 0 && <SinCompetidores a={a} />}
        {a && (EN_CURSO.has(a.estado) || (listo && a.competidores_encontrados > 0)) && (
          <section className="text-center" aria-live="polite">
            <div className="flex justify-center"><MapaBrujula tam={320} /></div>
            <h1 className="mt-8 text-[30px] font-bold sm:text-[40px]">{listo ? "¡Tu análisis está listo!" : "Estamos armando tu plan"}</h1>
            <div className="mt-6 text-right text-[18px] font-bold text-indigo">{a.progreso_pct}%</div>
            <div className="mt-2 h-2.5 rounded-full bg-indigo-suave" role="progressbar" aria-valuemin={0} aria-valuemax={100}
              aria-valuenow={a.progreso_pct}>
              <div className="h-full rounded-full bg-indigo transition-all duration-700" style={{ width: `${a.progreso_pct}%` }} />
            </div>
            <ul className="mt-6 space-y-5 rounded-tarjeta border border-arena bg-white p-7 text-left text-[17px] shadow-tarjeta">
              {a.etapas.map((e, i) => (
                <li key={e.nombre} className={`flex items-center gap-4 ${e.estado === "hecha" ? "text-tinta" : e.estado === "en_curso" ? "text-indigo" : "text-tinta-suave/70"}`}>
                  <span className={e.estado === "hecha" ? "text-menta" : ""}>
                    <Icono nombre={e.estado === "hecha" ? "check" : ICONOS[i]} tam={22} />
                  </span>
                  {e.estado === "hecha" ? e.detalle : e.estado === "en_curso" ? `${e.nombre}…` : e.nombre}
                </li>
              ))}
            </ul>
            <p className="mt-6 text-[14px] text-tinta-suave">
              {listo ? "Te llevamos a tu inicio…" : "Puede tardar hasta 1 minuto. Puedes cerrar esta pestaña: tu análisis sigue en curso."}
            </p>
          </section>
        )}
      </main>
    </div>
  );
}
