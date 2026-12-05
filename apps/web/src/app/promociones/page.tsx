"use client";

// 16_promociones_sugeridas · HU-016
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import type { EstadoAnalisis } from "@/lib/analisis";
import { soles } from "@/lib/onboarding";
import { TIPOS, type Plan, type Promocion, type TipoPromocion } from "@/lib/plan";
import { Aviso } from "@/components/ui/Controles";
import { Icono } from "@/components/ui/Icono";
import { ConAnalisis, OrigenIA } from "@/components/analisis/Estados";
import { usePlan } from "@/components/plan/Estados";
import { IlustracionPromo } from "@/components/plan/Ilustraciones";
import { EstadoError } from "@/components/ui/EstadoError";

function Tarjeta({ p, plan, alAgregar }: { p: Promocion; plan: Plan | null; alAgregar: (p: Plan, id: string) => void }) {
  const [enviando, setEnviando] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  async function agregar() {
    if (!plan) return;
    setEnviando(true);
    setErr(null);
    try {
      alAgregar(await api<Plan>(`/planes/${plan.id}/acciones`, { method: "POST", json: { promocion_id: p.id } }), p.id);
    } catch (e) {
      const x = e as ErrorApi;
      setErr(x.delCampo("promocion_id") ?? x.message);
    }
    setEnviando(false);
  }
  const listo = plan && plan.version > 0 && !plan.generando;
  return (
    <section className="flex flex-col overflow-hidden rounded-tarjeta border border-arena bg-white shadow-tarjeta">
      <IlustracionPromo tipo={p.tipo} />
      <div className="flex flex-1 flex-col p-7">
        <h3 className="text-[24px] font-bold leading-tight">{p.titulo}</h3>
        <p className="mt-3 text-[17px] text-tinta-suave">{p.justificacion}</p>
        <p className="mt-4 text-[17px] font-semibold text-menta-texto">Costo: {soles(p.costo_estimado)}</p>
        {err && <div className="mt-3"><Aviso>{err}</Aviso></div>}
        <div className="mt-auto pt-6">
          {p.en_plan ? (
            <Link href="/plan" className="flex h-12 w-full items-center justify-center gap-2 rounded-control bg-menta-fondo font-semibold text-menta-texto">
              <Icono nombre="check" tam={18} />En tu plan · ver cronograma
            </Link>
          ) : (
            <button onClick={agregar} disabled={!listo || enviando}
              title={listo ? undefined : "Tu plan todavía se está generando"}
              className="h-12 w-full rounded-control bg-terracota font-semibold text-white transition hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-50">
              {enviando ? "Agregando…" : "Agregar al plan"}
            </button>
          )}
        </div>
      </div>
    </section>
  );
}

function Vista({ a }: { a: EstadoAnalisis }) {
  const [carga] = usePlan();
  const [plan, setPlan] = useState<Plan | null>(null);
  const [ps, setPs] = useState<Promocion[] | null>(null);
  const [error, setError] = useState<ErrorApi | null>(null);
  const [tab, setTab] = useState<TipoPromocion | "todas">("todas");
  const [agregada, setAgregada] = useState<string | null>(null);

  useEffect(() => { if (carga.tipo === "ok") setPlan(carga.plan); }, [carga]);
  // Las promociones se crean junto con el plan: se vuelven a consultar cuando cambia la versión del plan
  const version = plan?.version;
  useEffect(() => {
    api<Promocion[]>(`/analisis/${a.id}/promociones`).then(setPs).catch((e: ErrorApi) => setError(e));
  }, [a.id, version]);

  function alAgregar(p: Plan, id: string) {
    setPlan(p);
    setAgregada(ps?.find((x) => x.id === id)?.titulo ?? null);
    setPs((prev) => prev?.map((x) => (x.id === id ? { ...x, en_plan: true } : x)) ?? null);
  }

  const visibles = (ps ?? []).filter((p) => tab === "todas" || p.tipo === tab);
  const sinResenas = !!ps?.length && ps.every((p) => !p.basada_en_resenas);
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end gap-3">
        <h2 className="mr-auto text-[32px] font-bold sm:text-[40px]">Promociones sugeridas</h2>
        <OrigenIA a={a} />
      </div>
      <div className="flex gap-2 overflow-x-auto border-b border-arena" role="tablist" aria-label="Filtrar promociones">
        {TIPOS.map(([v, t]) => (
          <button key={v} role="tab" aria-selected={tab === v} onClick={() => setTab(v)}
            className={`whitespace-nowrap border-b-[3px] px-2 pb-3 pt-1 text-[18px] transition sm:px-4
              ${tab === v ? "border-indigo font-semibold text-indigo" : "border-transparent text-tinta-suave hover:text-indigo"}`}>
            {t}
          </button>
        ))}
      </div>
      {sinResenas && <Aviso tipo="info">No encontramos reseñas públicas en tu zona: estas promociones se basan solo en precios y en tu catálogo.</Aviso>}
      {agregada && <Aviso tipo="exito">«{agregada}» se agregó a tu cronograma. <Link href="/plan" className="font-semibold underline">Ver plan</Link></Aviso>}
      {error && <EstadoError error={error} />}
      {!ps && !error && <p className="text-tinta-suave" aria-busy="true">Cargando…</p>}
      {ps && ps.length === 0 && (
        <section className="rounded-tarjeta border border-arena bg-white p-10 text-center shadow-tarjeta">
          <h3 className="text-2xl font-bold">Tus promociones se generan con tu plan</h3>
          <p className="mt-2 text-tinta-suave">Abre tu plan estratégico; cuando esté listo, vuelve aquí.</p>
          <Link href="/plan" className="mt-5 inline-flex h-12 items-center rounded-control bg-terracota px-6 font-semibold text-white">Ir a mi plan</Link>
        </section>
      )}
      <div className="grid gap-6 lg:grid-cols-2 xl:grid-cols-3">
        {visibles.map((p) => <Tarjeta key={p.id} p={p} plan={plan} alAgregar={alAgregar} />)}
      </div>
      {ps && ps.length > 0 && !visibles.length && <p className="text-tinta-suave">No hay promociones de este tipo.</p>}
      {ps && ps.length > 0 && (
        <p className="text-[14px] text-tinta-suave">
          {sinResenas ? "Sugerencias generadas con IA a partir de precios y de tu catálogo." : "Sugerencias generadas con IA a partir de reseñas públicas."}
          {" "}El costo se descuenta de tu tope de inversión del mes.
        </p>
      )}
    </div>
  );
}

export default function Pagina() {
  return <AppShell titulo="Promociones" rol="emprendedor"><ConAnalisis>{(a) => <Vista a={a} />}</ConAnalisis></AppShell>;
}
