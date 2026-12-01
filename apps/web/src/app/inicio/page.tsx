"use client";

// 24_estado_vacio_sin_plan + 09_dashboard_emprendedor (estructura) · HU-005 (punto de entrada del onboarding)
// El análisis y el plan llegan en las Iteraciones 3B–3C.
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell, useUsuario } from "@/components/app/AppShell";
import { api } from "@/lib/api";
import { OBJETIVOS, soles, type Negocio } from "@/lib/onboarding";
import { Aviso } from "@/components/ui/Controles";
import { Icono } from "@/components/ui/Icono";

function Brujula() {
  return (
    <svg width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="#2D2A6E" strokeWidth={0.8} aria-hidden="true">
      <circle cx="12" cy="12" r="10" /><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z" stroke="#C2410C" />
    </svg>
  );
}

function SinPlan({ n }: { n: Negocio }) {
  const empezado = n.onboarding_paso > 0;
  return (
    <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-16 text-center shadow-tarjeta">
      <Brujula />
      <h3 className="mt-4 text-2xl font-bold">Aún no tienes un plan</h3>
      <p className="mt-2 max-w-md text-tinta-suave">Completa 4 pasos y en minutos tendrás tu plan estratégico.</p>
      <Link href="/onboarding" className="mt-6 inline-flex h-12 items-center rounded-control bg-terracota px-8 font-semibold text-white hover:brightness-95">
        {empezado ? "Continuar donde lo dejé" : "Empezar ahora"}
      </Link>
      <p className="mt-3 text-sm text-tinta-suave">Llevas {n.onboarding_paso} de 4 pasos</p>
      <div className="mt-4 flex gap-1.5" aria-hidden="true">
        {[1, 2, 3, 4].map((i) => <span key={i} className={`h-1.5 w-10 rounded-full ${i <= n.onboarding_paso ? "bg-menta" : "bg-arena"}`} />)}
      </div>
    </section>
  );
}

function EnPreparacion({ n }: { n: Negocio }) {
  const objetivo = OBJETIVOS.find(([v]) => v === n.finanzas?.objetivo)?.[1] ?? "—";
  const zona = n.zona?.lat != null ? `${n.zona.radio_km} km alrededor de tu pin` : `${n.zona?.radio_km ?? "—"} km desde el centro de ${n.zona?.distrito_respaldo ?? n.distrito}`;
  const datos: [string, string][] = [
    ["Negocio", `${n.nombre} · ${n.distrito}`],
    ["Productos", `${n.productos}`],
    ["Capital", n.finanzas ? soles(n.finanzas.capital) : "—"],
    ["Presupuesto mensual", n.finanzas ? soles(n.finanzas.presupuesto_mensual) : "—"],
    ["Meta", objetivo],
    ["Zona de competencia", zona],
  ];
  return (
    <section className="space-y-5 rounded-tarjeta border border-arena bg-white p-8 shadow-tarjeta">
      <div className="flex items-center gap-3">
        <span className="grid h-11 w-11 place-items-center rounded-full bg-menta-fondo text-menta-texto"><Icono nombre="check" tam={24} /></span>
        <div>
          <h3 className="text-2xl font-bold">Onboarding completo</h3>
          <p className="text-tinta-suave">Recibimos tus datos. Con ellos se escanea tu competencia y se arma tu plan.</p>
        </div>
      </div>
      <dl className="grid gap-x-8 gap-y-4 sm:grid-cols-2 lg:grid-cols-3">
        {datos.map(([k, v]) => (
          <div key={k} className="rounded-control bg-crema px-4 py-3">
            <dt className="text-[13px] text-tinta-suave">{k}</dt>
            <dd className="mt-0.5 font-semibold">{v}</dd>
          </div>
        ))}
      </dl>
      <Aviso tipo="info">El escaneo de competencia y tu plan se habilitan en la Iteración 3B.</Aviso>
    </section>
  );
}

function Contenido() {
  const u = useUsuario();
  const [n, setN] = useState<Negocio | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Negocio>("/negocio").then(setN).catch((e: Error) => setError(e.message));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold">Hola, {u.nombre}</h2>
        <p className="mt-1 text-tinta-suave">Aquí verás tu plan de marketing.</p>
      </div>
      {error && <Aviso>{error}</Aviso>}
      {!n && !error && <p className="text-tinta-suave" aria-busy="true">Cargando…</p>}
      {n && (n.onboarding_completado ? <EnPreparacion n={n} /> : <SinPlan n={n} />)}
    </div>
  );
}

export default function Inicio() {
  return <AppShell titulo="Inicio" rol="emprendedor"><Contenido /></AppShell>;
}
