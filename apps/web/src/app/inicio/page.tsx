"use client";

// 24_estado_vacio_sin_plan + 09_dashboard_emprendedor · HU-005 (entrada al onboarding) y HU-009 a HU-012 (resumen del análisis)
// y HU-013 (acciones del plan y aviso de «plan listo» si se pidió en la pantalla 13).
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell, useUsuario } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { CUADRANTE, EN_CURSO, type EstadoAnalisis, type Posicionamiento } from "@/lib/analisis";
import { OBJETIVOS, soles, type Negocio } from "@/lib/onboarding";
import { CLAVE_AVISO, type Plan } from "@/lib/plan";
import { Aviso } from "@/components/ui/Controles";
import { Icono, type NombreIcono } from "@/components/ui/Icono";
import { ErrorAnalisis, SinCompetidores } from "@/components/analisis/Estados";
import { Matriz } from "@/components/analisis/Matriz";
import { Patrocinados } from "@/components/marketplace/Patrocinado";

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

function Kpi({ titulo, valor, icono, color = "text-indigo", nota }: { titulo: string; valor: string; icono: NombreIcono; color?: string; nota?: string }) {
  return (
    <div className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <div className="flex items-start justify-between gap-3">
        <span className="text-[17px] text-tinta-suave">{titulo}</span>
        <span className="grid h-12 w-12 place-items-center rounded-control bg-indigo-suave text-indigo"><Icono nombre={icono} tam={22} /></span>
      </div>
      <p className={`mt-3 font-titulo text-[34px] font-bold leading-tight ${color}`}>{valor}</p>
      {nota && <p className="mt-1 text-[13px] text-tinta-suave">{nota}</p>}
    </div>
  );
}

function AvisoPlanListo({ plan }: { plan: Plan | null }) {
  const [ver, setVer] = useState(false);
  useEffect(() => {
    try {
      if (plan && plan.version > 0 && !plan.generando && localStorage.getItem(CLAVE_AVISO) === plan.id) {
        setVer(true);
        localStorage.removeItem(CLAVE_AVISO);
      }
    } catch { /* sin almacenamiento */ }
  }, [plan]);
  if (!ver) return null;
  return (
    <section role="status" className="flex flex-wrap items-center gap-4 rounded-tarjeta border border-menta bg-menta-fondo p-5">
      <Icono nombre="campana" tam={22} className="text-menta-texto" />
      <p className="mr-auto font-semibold text-menta-texto">Tu plan estratégico está listo.</p>
      <Link href="/plan" className="font-semibold text-indigo hover:underline">Ver mi plan</Link>
    </section>
  );
}

function Panel({ n, a }: { n: Negocio; a: EstadoAnalisis }) {
  const [p, setP] = useState<Posicionamiento | null>(null);
  const [plan, setPlan] = useState<Plan | null>(null);
  useEffect(() => { api<Posicionamiento>(`/analisis/${a.id}/posicionamiento`).then(setP).catch(() => undefined); }, [a.id]);
  useEffect(() => { api<Plan>("/planes/actual").then(setPlan).catch(() => undefined); }, [a.id]);
  const conPlan = plan && plan.version > 0;
  const objetivo = OBJETIVOS.find(([v]) => v === n.finanzas?.objetivo)?.[1] ?? "—";
  return (
    <div className="space-y-6">
      <AvisoPlanListo plan={plan} />
      <Patrocinados />
      <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-4">
        <Kpi titulo="Posición en tu zona" valor={p ? CUADRANTE[p.cuadrante].gama : "…"} icono="radar" />
        <Kpi titulo="Competidores cercanos" valor={`${a.competidores_encontrados}`} icono="usuarios" nota={`En ${String(a.radio_km).replace(".", ",")} km`} />
        <Kpi titulo="Acciones del plan" valor={conPlan ? `${plan.acciones.length}` : "—"} icono="documento"
          color={conPlan ? "text-indigo" : "text-tinta-suave"}
          nota={conPlan ? `En 4 semanas · plan ${plan.estado === "aprobado" ? "aprobado" : "en borrador"}` : "Tu plan se está generando"} />
        <Kpi titulo="Tu presupuesto mensual" valor={n.finanzas ? `${soles(n.finanzas.presupuesto_mensual)}/mes` : "—"} icono="billetera" nota={`Meta: ${objetivo}`} />
      </div>
      <div className="grid gap-6 xl:grid-cols-[1.4fr_1fr]">
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <h3 className="text-[24px] font-bold">Tu posicionamiento</h3>
          <div className="mx-auto mt-4 max-w-[560px]">{p ? <Matriz p={p} compacta /> : <p className="text-tinta-suave">Cargando…</p>}</div>
        </section>
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <h3 className="text-[24px] font-bold">Revisa tu análisis</h3>
          <ul className="mt-4 divide-y divide-arena">
            {([["documento", "Plan estratégico", "/plan", "Qué hacer cada semana y cuánto invertir"],
              ["radar", "Radar de competencia", "/radar", "Quién compite contigo y qué tan cerca está"],
              ["grafico", "Posicionamiento", "/posicionamiento", "Tu precio y calidad frente a la zona"],
              ["rejilla", "Análisis 4P", "/analisis-4p", "Qué mejorar primero, con evidencia"]] as [NombreIcono, string, string, string][]).map(([i, t, h, d]) => (
              <li key={h}>
                <Link href={h} className="flex items-center gap-4 py-4 hover:text-indigo">
                  <span className="text-indigo"><Icono nombre={i} tam={22} /></span>
                  <span className="mr-auto"><strong className="block text-[17px]">{t}</strong><span className="text-[14px] text-tinta-suave">{d}</span></span>
                  <span aria-hidden="true">›</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}

function ConNegocio({ n }: { n: Negocio }) {
  const [a, setA] = useState<EstadoAnalisis | null | "sin">(null);
  useEffect(() => {
    api<EstadoAnalisis>("/analisis/actual").then(setA).catch((e: ErrorApi) => setA(e?.status === 404 ? "sin" : null));
  }, []);
  if (a === null) return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  if (a === "sin" || EN_CURSO.has(a.estado)) {
    return (
      <section className="flex flex-wrap items-center gap-4 rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
        <span className="grid h-11 w-11 place-items-center rounded-full bg-indigo-suave text-indigo"><Icono nombre="radar" tam={24} /></span>
        <div className="mr-auto">
          <h3 className="text-2xl font-bold">Tu análisis está en curso</h3>
          <p className="text-tinta-suave">Estamos buscando a tu competencia y armando tu diagnóstico.</p>
        </div>
        <Link href="/analisis" className="inline-flex h-12 items-center rounded-control bg-terracota px-6 font-semibold text-white">Ver avance</Link>
      </section>
    );
  }
  if (a.estado === "fallido") return <ErrorAnalisis a={a} />;
  if (a.competidores_encontrados === 0) return <SinCompetidores a={a} />;
  return <Panel n={n} a={a} />;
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
        <p className="mt-1 text-tinta-suave">{n?.onboarding_completado ? `${n.nombre} · ${n.distrito}` : "Aquí verás tu plan de marketing."}</p>
      </div>
      {error && <Aviso>{error}</Aviso>}
      {!n && !error && <p className="text-tinta-suave" aria-busy="true">Cargando…</p>}
      {n && (n.onboarding_completado ? <ConNegocio n={n} /> : <SinPlan n={n} />)}
    </div>
  );
}

export default function Inicio() {
  return <AppShell titulo="Inicio" rol="emprendedor"><Contenido /></AppShell>;
}
