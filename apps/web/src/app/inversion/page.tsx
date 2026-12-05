"use client";

// 15_recomendacion_inversion · HU-015 (RN-03: tope del 20% del capital)
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { soles } from "@/lib/onboarding";
import { arco, pct, segmentos, type Inversion, type Plan } from "@/lib/plan";

import { Icono } from "@/components/ui/Icono";
import { ConAnalisis } from "@/components/analisis/Estados";
import { ConPlan } from "@/components/plan/Estados";
import { EstadoError } from "@/components/ui/EstadoError";

function Dona({ inv }: { inv: Inversion }) {
  const seg = segmentos(inv.distribucion);
  return (
    <div className="flex flex-wrap items-center gap-8">
      <svg width="260" height="260" viewBox="0 0 260 260" role="img" aria-label={`Reparto de ${soles(inv.monto_total)} por canal`}>
        <circle cx="130" cy="130" r="100" fill="none" stroke="#ECEBFA" strokeWidth="52" />
        {seg.map((s) => <path key={s.canal} d={arco(s.desde, s.hasta, 130, 100)} fill="none" stroke={s.color} strokeWidth="52" />)}
        <text x="130" y="140" textAnchor="middle" className="font-titulo" fontSize="30" fontWeight="700" fill="#1C1B29">{soles(inv.monto_total)}</text>
      </svg>
      <ul className="space-y-3">
        {seg.map((s) => (
          <li key={s.canal} className="flex items-center gap-3 text-[18px]">
            <span className="h-3.5 w-3.5 rounded-sm" style={{ background: s.color }} aria-hidden="true" />
            {s.canal} · {soles(s.monto)}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Retorno({ inv }: { inv: Inversion }) {
  const max = Math.max(...inv.retorno_por_semana, 1);
  const tonos = ["#A3A1C2", "#807DAA", "#5A578F", "#2D2A6E"];
  return (
    <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <h3 className="text-[24px] font-bold">Retorno estimado</h3>
      <p className="mt-4 text-[26px] font-bold text-menta-texto">{soles(inv.retorno_min)} – {soles(inv.retorno_max)} en ventas adicionales</p>
      <div className="mt-8 flex h-48 items-end gap-6 border-b border-arena" role="img"
        aria-label={`Ventas adicionales estimadas por semana: ${inv.retorno_por_semana.map((v) => soles(v)).join(", ")}`}>
        {inv.retorno_por_semana.map((v, i) => (
          <div key={i} className="flex flex-1 flex-col items-center justify-end gap-1">
            <span className="text-[13px] text-tinta-suave">{soles(v)}</span>
            <div className="w-full rounded-t-md" style={{ height: `${Math.max(4, (v / max) * 150)}px`, background: tonos[i] }} />
          </div>
        ))}
      </div>
      <div className="mt-2 flex gap-6">{[1, 2, 3, 4].map((s) => <span key={s} className="flex-1 text-center text-[14px] text-tinta-suave">Semana {s}</span>)}</div>
    </section>
  );
}

function Vista({ plan }: { plan: Plan }) {
  const [inv, setInv] = useState<Inversion | null>(null);
  const [error, setError] = useState<ErrorApi | null>(null);
  useEffect(() => {
    api<Inversion>(`/planes/${plan.id}/inversion`).then(setInv).catch((e: ErrorApi) => setError(e));
  }, [plan.id, plan.version, plan.inversion_total]);

  if (error) return <EstadoError error={error} />;
  if (!inv) return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  return (
    <div className="space-y-6">
      <h2 className="text-[32px] font-bold sm:text-[40px]">Recomendación de inversión</h2>
      <section className="flex flex-wrap items-center gap-6 rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
        <div className="mr-auto">
          <p className="text-[32px] font-bold sm:text-[40px]">Invierte {soles(inv.monto_total)} este mes</p>
          <p className="mt-1 text-[17px] text-tinta-suave">{pct(inv.pct_capital)} de tu capital disponible</p>
        </div>
        <div className="w-full max-w-[360px]">
          <div className="relative h-2.5 rounded-full bg-indigo-suave" role="meter" aria-valuemin={0} aria-valuemax={100}
            aria-valuenow={inv.pct_capital} aria-label="Porcentaje de tu capital">
            <div className="h-full rounded-full bg-menta" style={{ width: `${Math.min(100, inv.pct_capital)}%` }} />
            <span className="absolute -top-1 w-0.5 bg-terracota" style={{ left: "20%", height: "18px" }} aria-hidden="true" />
          </div>
          <p className="mt-2 text-[13px] text-tinta-suave">Tope del mes: {soles(inv.tope)} (el menor entre tu presupuesto y el 20% de tu capital)</p>
        </div>
      </section>
      <div className="grid gap-6 xl:grid-cols-[1.25fr_1fr]">
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          {inv.monto_total > 0
            ? <Dona inv={inv} />
            : <p className="text-tinta-suave">Tu plan usa acciones sin costo porque tu presupuesto mensual es S/ 0. <Link href="/plan" className="font-semibold text-indigo">Ver el plan</Link></p>}
        </section>
        <Retorno inv={inv} />
      </div>
      <div role="note" className="flex items-center gap-3 rounded-control bg-ambar/15 px-5 py-4 text-[17px] text-[#9A5B00]">
        <Icono nombre="alerta" tam={22} />{inv.aviso}
      </div>
    </div>
  );
}

export default function Pagina() {
  return (
    <AppShell titulo="Inversión" rol="emprendedor">
      <ConAnalisis>{(a) => <ConPlan a={a}>{(p) => <Vista plan={p} />}</ConPlan>}</ConAnalisis>
    </AppShell>
  );
}
