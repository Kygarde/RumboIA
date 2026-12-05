"use client";

// 12_analisis_4p · HU-012 (lleva al plan estratégico, HU-013)
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { P_INFO, type DiagnosticoP, type EstadoAnalisis, type P } from "@/lib/analisis";

import { Icono, type NombreIcono } from "@/components/ui/Icono";
import { ConAnalisis, OrigenIA } from "@/components/analisis/Estados";
import { EstadoError } from "@/components/ui/EstadoError";

const ICONO: Record<P, NombreIcono> = { producto: "billetera", precio: "etiqueta", plaza: "pin", promocion: "chispa" };

function Vista({ a }: { a: EstadoAnalisis }) {
  const [d, setD] = useState<DiagnosticoP[] | null>(null);
  const [error, setError] = useState<ErrorApi | null>(null);
  useEffect(() => {
    api<DiagnosticoP[]>(`/analisis/${a.id}/diagnostico-4p`).then(setD).catch((e: ErrorApi) => setError(e));
  }, [a.id]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end gap-3">
        <div className="mr-auto">
          <h2 className="text-[32px] font-bold sm:text-[40px]">Análisis 4P</h2>
          <p className="mt-1 text-[17px] text-tinta-suave">Basado en {a.competidores_encontrados} competidores y tu catálogo</p>
        </div>
        <OrigenIA a={a} />
      </div>
      {error && <EstadoError error={error} />}
      {!d && !error && <p className="text-tinta-suave" aria-busy="true">Cargando…</p>}
      <div className="grid gap-6 lg:grid-cols-2">
        {d?.map((x) => {
          const info = P_INFO[x.p];
          return (
            <section key={x.p} className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
              <div className="flex items-center gap-4">
                <span className="grid h-12 w-12 place-items-center rounded-control bg-indigo-suave" style={{ color: info.color }}>
                  <Icono nombre={ICONO[x.p]} tam={24} />
                </span>
                <h3 className="mr-auto text-[24px] font-bold">{info.nombre}</h3>
                <span className={`font-titulo text-[30px] font-bold ${info.texto}`}>{x.puntaje}/10</span>
              </div>
              <div className="mt-6 h-2 rounded-full bg-indigo-suave" role="meter" aria-valuemin={0} aria-valuemax={10}
                aria-valuenow={x.puntaje} aria-label={`Puntaje de ${info.nombre}`}>
                <div className={`h-full rounded-full ${info.barra}`} style={{ width: `${x.puntaje * 10}%` }} />
              </div>
              <ul className="mt-6 space-y-4">
                {x.hallazgos.map((h) => (
                  <li key={h.texto} className="flex gap-3">
                    <span className="mt-2 h-3 w-3 shrink-0 rounded-full" style={{ background: info.color }} aria-hidden="true" />
                    <div>
                      <p className="text-[17px]">{h.texto}</p>
                      <p className="mt-0.5 text-[14px] text-tinta-suave">{h.evidencia}</p>
                    </div>
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
      </div>
      {d && (
        <div className="flex items-center justify-end gap-4">
          <span className="text-[14px] text-tinta-suave">Tu plan prioriza las P con menor puntaje</span>
          <Link href="/plan" className="inline-flex h-12 items-center rounded-control bg-terracota px-6 font-semibold text-white hover:brightness-95">
            Ver mi plan estratégico
          </Link>
        </div>
      )}
    </div>
  );
}

export default function Pagina() {
  return <AppShell titulo="Análisis 4P" rol="emprendedor"><ConAnalisis>{(a) => <Vista a={a} />}</ConAnalisis></AppShell>;
}
