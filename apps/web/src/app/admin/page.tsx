"use client";

// 22_panel_admin · HU-025 (KPI, embudo, salud técnica y exportación CSV) + HU-024 (últimos usuarios y anuncios por aprobar)
import { useEffect, useState } from "react";
import { AnunciosPorAprobar, Usuarios } from "@/components/admin/Moderacion";
import { AppShell } from "@/components/app/AppShell";
import { Aviso } from "@/components/ui/Controles";
import { Icono } from "@/components/ui/Icono";
import { api, ErrorApi } from "@/lib/api";

type Kpi = { id: string; nombre: string; valor: number | null; meta: string; cumple: boolean | null };
type Metricas = { desde: string; hasta: string; kpis: Kpi[]; embudo: { paso: string; usuarios: number }[];
  total_eventos: number; total_requests: number };

function formato(k: Kpi) {
  if (k.valor === null) return "Sin datos aún";  // QA-025-3
  if (k.id === "A-09") return `${k.valor} ms`;
  if (k.id === "A-02") return `${k.valor} min`;
  if (k.id === "A-10") return `${k.valor} s`;
  if (k.id === "A-04") return `${k.valor} por plan`;
  if (k.id === "A-07") return `S/ ${k.valor.toLocaleString("es-PE", { maximumFractionDigits: 2 })}`;
  return `${k.valor}%`;
}

function Contenido() {
  const [m, setM] = useState<Metricas | null>(null);
  const [err, setErr] = useState<ErrorApi | null>(null);
  useEffect(() => { api<Metricas>("/admin/metricas").then(setM).catch(setErr); }, []);

  if (err) return <Aviso>{err.message}</Aviso>;
  if (!m) return <p className="text-tinta-suave">Cargando métricas…</p>;
  const max = Math.max(1, ...m.embudo.map((e) => e.usuarios));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-tinta-suave">Del {m.desde} al {m.hasta} · {m.total_eventos} eventos · {m.total_requests} requests</p>
        <a href="/api/v1/admin/metricas.csv" className="inline-flex h-11 items-center gap-2 rounded-control border-[1.5px] border-indigo px-5 font-semibold text-indigo">
          <Icono nombre="descarga" tam={18} />Exportar CSV
        </a>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {m.kpis.map((k) => (
          <div key={k.id} className="rounded-tarjeta border border-arena bg-white p-5 shadow-tarjeta">
            <p className="text-sm text-tinta-suave">{k.id} · {k.nombre}</p>
            <p className={`mt-3 text-2xl font-semibold ${k.cumple === false ? "text-rojo" : k.cumple ? "text-menta-texto" : "text-indigo"}`}>{formato(k)}</p>
            <p className="mt-1 text-xs text-tinta-suave">{k.meta === "Informativo" ? "Indicador informativo" : k.meta.startsWith("Informativo") ? k.meta : `Meta ${k.meta}`}</p>
          </div>
        ))}
      </div>
      <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
        <h3 className="text-lg font-bold">Embudo</h3>
        <ul className="mt-4 space-y-3">
          {m.embudo.map((e) => (
            <li key={e.paso} className="grid grid-cols-[190px_1fr_48px] items-center gap-3 text-sm">
              <span>{e.paso}</span>
              <span className="h-3 rounded-full bg-indigo-suave">
                <span className="block h-3 rounded-full bg-indigo" style={{ width: `${(e.usuarios / max) * 100}%` }} />
              </span>
              <span className="text-right font-semibold">{e.usuarios}</span>
            </li>
          ))}
        </ul>
      </section>
      <div className="grid gap-6 xl:grid-cols-2">
        <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
          <h3 className="text-[22px] font-bold">Últimos usuarios</h3><Usuarios limite={6} />
        </section>
        <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
          <h3 className="text-[22px] font-bold">Anuncios por aprobar</h3><AnunciosPorAprobar limite={5} />
        </section>
      </div>
    </div>
  );
}

export default function PanelAdmin() {
  return <AppShell titulo="Resumen" rol="admin"><Contenido /></AppShell>;
}
