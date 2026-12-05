"use client";

// 11_mapa_posicionamiento · HU-011
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { CUADRANTE, type EstadoAnalisis, type Posicionamiento } from "@/lib/analisis";
import { Aviso } from "@/components/ui/Controles";
import { ConAnalisis, OrigenIA } from "@/components/analisis/Estados";
import { Matriz } from "@/components/analisis/Matriz";
import { EstadoError } from "@/components/ui/EstadoError";

function Chispa() {
  return (
    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#2D2A6E" strokeWidth={1.4} aria-hidden="true">
      <path d="M12 3c.6 4.6 2.4 6.4 7 7-4.6.6-6.4 2.4-7 7-.6-4.6-2.4-6.4-7-7 4.6-.6 6.4-2.4 7-7z" strokeLinejoin="round" />
    </svg>
  );
}

function Vista({ a }: { a: EstadoAnalisis }) {
  const [p, setP] = useState<Posicionamiento | null>(null);
  const [error, setError] = useState<ErrorApi | null>(null);
  useEffect(() => {
    api<Posicionamiento>(`/analisis/${a.id}/posicionamiento`).then(setP).catch((e: ErrorApi) => setError(e));
  }, [a.id]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        <h2 className="mr-auto text-[32px] font-bold sm:text-[40px]">Mapa de posicionamiento</h2>
        <OrigenIA a={a} />
      </div>
      {error && <EstadoError error={error} />}
      {!p && !error && <p className="text-tinta-suave" aria-busy="true">Cargando…</p>}
      {p && (
        <div className="grid gap-6 xl:grid-cols-[1.6fr_1fr]">
          <section className="rounded-tarjeta border border-arena bg-white p-5 shadow-tarjeta sm:p-10">
            <Matriz p={p} />
          </section>
          <aside className="h-fit space-y-5 rounded-tarjeta border border-indigo/20 bg-indigo-suave p-8">
            <Chispa />
            <h3 className="text-[26px] font-bold">Lectura de tu posición</h3>
            <p className="inline-flex rounded-full bg-white px-3 py-1 text-[14px] font-semibold text-indigo">
              Cuadrante {CUADRANTE[p.cuadrante].nombre} · {CUADRANTE[p.cuadrante].gama}
            </p>
            <p className="text-[18px] leading-relaxed">{p.lectura}</p>
            {p.es_referencial && (
              <Aviso tipo="info">Posicionamiento referencial: menos de 3 competidores publican precios en tu radio, así que la comparación es aproximada.</Aviso>
            )}
            <p className="text-[13px] text-tinta-suave">
              Precio: dónde está tu precio promedio frente a la zona (0 = el más barato). Calidad percibida: calificaciones públicas
              de la zona; sin reseñas propias, la tuya se estima en el promedio.
            </p>
            <Link href="/analisis-4p" className="inline-flex h-12 items-center rounded-control border-[1.5px] border-indigo bg-white px-6 font-semibold text-indigo hover:bg-indigo-suave">
              Ver mi diagnóstico 4P
            </Link>
          </aside>
        </div>
      )}
    </div>
  );
}

export default function Pagina() {
  return <AppShell titulo="Posicionamiento" rol="emprendedor"><ConAnalisis>{(a) => <Vista a={a} />}</ConAnalisis></AppShell>;
}
