"use client";

// 10_radar_competencia · HU-010 (filtro por amenaza en servidor: GET /analisis/{id}/competidores?amenaza=)
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { AMENAZA, km, radiosMayores, type Amenaza, type Competidor, type EstadoAnalisis } from "@/lib/analisis";
import { soles } from "@/lib/onboarding";

import { Icono } from "@/components/ui/Icono";
import { ConAnalisis, Demo } from "@/components/analisis/Estados";
import { MapaRadar } from "@/components/analisis/MapaRadar";
import { EstadoError } from "@/components/ui/EstadoError";

const FILTROS: [Amenaza | null, string][] = [[null, "Todos"], ["alta", "Amenaza alta"], ["media", "Media"], ["baja", "Baja"]];

function Radar({ a }: { a: EstadoAnalisis }) {
  const router = useRouter();
  const [filtro, setFiltro] = useState<Amenaza | null>(null);
  const [cs, setCs] = useState<Competidor[] | null>(null);
  const [elegido, setElegido] = useState<string | null>(null);
  const [error, setError] = useState<ErrorApi | null>(null);
  const [radioAbierto, setRadioAbierto] = useState(false);

  useEffect(() => {
    setCs(null);
    api<Competidor[]>(`/analisis/${a.id}/competidores${filtro ? `?amenaza=${filtro}` : ""}`)
      .then(setCs).catch((e: ErrorApi) => setError(e));
  }, [a.id, filtro]);

  useEffect(() => {
    if (elegido) document.getElementById(`comp-${elegido}`)?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [elegido]);

  async function ampliar(r: number) {
    try {
      const n = await api<{ zona: Record<string, unknown> | null }>("/negocio");
      if (n.zona) await api("/negocio/zona", { method: "PUT", json: { ...n.zona, radio_km: r } });
      await api(`/analisis/${a.id}/ampliar`, { method: "POST", json: { radio_km: r } });
      router.push("/analisis");
    } catch (e) {
      setError(e as ErrorApi);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        <h2 className="mr-auto text-[32px] font-bold sm:text-[40px]">Radar de competencia</h2>
        <Demo a={a} />
      </div>
      <div className="flex flex-wrap items-center gap-3">
        {FILTROS.map(([f, t]) => (
          <button key={t} type="button" onClick={() => setFiltro(f)} aria-pressed={filtro === f}
            className={`h-10 rounded-full border px-4 text-[15px] transition ${filtro === f ? "border-indigo bg-indigo-suave text-indigo" : "border-transparent bg-indigo-suave/60 text-tinta-suave hover:border-indigo/40"}`}>
            {t}
          </button>
        ))}
        <div className="relative ml-auto">
          <button type="button" onClick={() => setRadioAbierto(!radioAbierto)} aria-expanded={radioAbierto}
            className="h-12 rounded-control border-[1.5px] border-indigo bg-white px-5 font-semibold text-indigo hover:bg-indigo-suave">
            Radio: {km(a.radio_km)}
          </button>
          {radioAbierto && radiosMayores(a.radio_km).length > 0 && (
            <div className="absolute right-0 z-[500] mt-2 w-56 rounded-tarjeta border border-arena bg-white p-2 shadow-tarjeta">
              <p className="px-3 py-2 text-[13px] text-tinta-suave">Ampliar y volver a analizar</p>
              {radiosMayores(a.radio_km).map((r) => (
                <button key={r} type="button" onClick={() => ampliar(r)}
                  className="block w-full rounded-control px-3 py-2 text-left hover:bg-crema">Ampliar a {km(r)}</button>
              ))}
            </div>
          )}
        </div>
      </div>
      {error && <EstadoError error={error} />}
      <div className="grid gap-6 xl:grid-cols-[1.5fr_1fr]">
        <section className="space-y-4 rounded-tarjeta border border-arena bg-white p-4 shadow-tarjeta sm:p-5">
          <MapaRadar centro={[a.centro_lat, a.centro_lng]} radioKm={a.radio_km} competidores={cs ?? []} onElegir={setElegido} />
          <p className="flex items-center gap-3 rounded-control bg-indigo-suave px-5 py-4 text-[15px] text-indigo">
            <Icono nombre="info" tam={20} />
            Rojo: compite directo contigo en precio y cercanía · Ámbar: competencia media · Verde: baja
          </p>
        </section>
        <section className="max-h-[680px] space-y-4 overflow-y-auto rounded-tarjeta border border-arena bg-white p-4 shadow-tarjeta sm:p-6"
          aria-label="Lista de competidores">
          {cs === null && <p className="text-tinta-suave" aria-busy="true">Cargando…</p>}
          {cs?.length === 0 && <p className="text-tinta-suave">No hay competidores con ese nivel de amenaza.</p>}
          <p className="text-[14px] text-tinta-suave">{cs && `${cs.length} competidor${cs.length === 1 ? "" : "es"}`}</p>
          {cs?.map((c) => (
            <article id={`comp-${c.id}`} key={c.id}
              className={`rounded-tarjeta border p-5 transition ${elegido === c.id ? "border-indigo ring-2 ring-indigo/20" : "border-arena"}`}>
              <div className="flex items-start justify-between gap-3">
                <h3 className="font-cuerpo text-[18px] font-bold">{c.nombre}</h3>
                <span className={`shrink-0 rounded-full px-3 py-1 text-[13px] ${AMENAZA[c.amenaza].clase}`}>{AMENAZA[c.amenaza].etiqueta}</span>
              </div>
              <p className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-1 text-[15px] text-tinta-suave">
                <span className="flex items-center gap-1.5"><Icono nombre="pin" tam={16} />{km(c.distancia_km)}</span>
                <span>{c.precio_promedio != null ? `${soles(c.precio_promedio)} prom.` : "Sin precio publicado"}</span>
                {c.calificacion != null && <span>{c.calificacion.toFixed(1)} ★{c.num_resenas ? ` (${c.num_resenas})` : ""}</span>}
              </p>
              {c.fuente_url && (
                // Atribución que exige Google para datos de Grounding with Google Maps: el texto «Google Maps» no se cambia
                <a href={c.fuente_url} target="_blank" rel="noopener noreferrer"
                  className="mt-3 inline-flex items-center gap-1 text-[13px] text-[#5E5E5E] underline-offset-2 hover:underline">
                  Fuente: <span translate="no">Google Maps</span> ↗
                </a>
              )}
              {c.precio_promedio != null && c.fuente_url && (
                <p className="mt-1 text-[12px] text-tinta-suave">Precio estimado según el nivel de precios de Google Maps.</p>
              )}
            </article>
          ))}
        </section>
      </div>
    </div>
  );
}

export default function Pagina() {
  return <AppShell titulo="Radar" rol="emprendedor"><ConAnalisis>{(a) => <Radar a={a} />}</ConAnalisis></AppShell>;
}
