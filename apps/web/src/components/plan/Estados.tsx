"use client";

// Estados del plan (HU-013): sin plan todavía, generando (con aviso de demora > 60 s) y error con «Reintentar».
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ErrorApi } from "@/lib/api";
import type { EstadoAnalisis } from "@/lib/analisis";
import { CLAVE_AVISO, ERRORES_PLAN, type Plan } from "@/lib/plan";
import { Aviso, Boton } from "@/components/ui/Controles";
import { Icono } from "@/components/ui/Icono";
import { MapaBrujula } from "@/components/analisis/Ilustracion";
import { EstadoError } from "@/components/ui/EstadoError";

export type CargaPlan = { tipo: "cargando" } | { tipo: "sin" } | { tipo: "error"; mensaje: string; e?: ErrorApi } | { tipo: "ok"; plan: Plan };

/** Lee el plan vigente y hace polling cada 1,5 s mientras se genera una versión (202 + polling, RNF-04). */
export function usePlan(): [CargaPlan, (p: Plan) => void] {
  const [c, setC] = useState<CargaPlan>({ tipo: "cargando" });
  const cargar = useCallback(() => {
    api<Plan>("/planes/actual")
      .then((plan) => setC({ tipo: "ok", plan }))
      .catch((e: ErrorApi) => setC(e?.status === 404 ? { tipo: "sin" } : { tipo: "error", mensaje: e?.message ?? "Error", e }));
  }, []);
  useEffect(() => { cargar(); }, [cargar]);
  const generando = c.tipo === "ok" && c.plan.generando;
  useEffect(() => {
    if (!generando) return;
    const t = setInterval(cargar, 1500);
    return () => clearInterval(t);
  }, [generando, cargar]);
  const fijar = useCallback((plan: Plan) => setC({ tipo: "ok", plan }), []);
  return [c, fijar];
}

function Tarjeta({ children }: { children: ReactNode }) {
  return <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-14 text-center shadow-tarjeta">{children}</section>;
}

/** Recién terminado el análisis, el worker tarda unos segundos en crear el plan: se espera hasta 15 s antes de ofrecer el botón. */
function SinPlan({ a, alCrear }: { a: EstadoAnalisis; alCrear: (p: Plan) => void }) {
  const [esperando, setEsperando] = useState(true);
  const [enviando, setEnviando] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    let vueltas = 0;
    const t = setInterval(() => {
      vueltas += 1;
      api<Plan>("/planes/actual").then((p) => { clearInterval(t); alCrear(p); }).catch(() => {
        if (vueltas >= 7) { clearInterval(t); setEsperando(false); }
      });
    }, 2000);
    return () => clearInterval(t);
  }, [alCrear]);

  async function generar() {
    setEnviando(true);
    setErr(null);
    try {
      alCrear(await api<Plan>("/planes", { method: "POST", json: { analisis_id: a.id } }));
    } catch (e) {
      setErr((e as ErrorApi).message);
      setEnviando(false);
    }
  }
  if (esperando) return <Generando />;
  return (
    <Tarjeta>
      <MapaBrujula tam={240} />
      <h3 className="mt-6 text-2xl font-bold">Tu análisis está listo. Falta tu plan.</h3>
      <p className="mt-2 max-w-md text-tinta-suave">Con tu diagnóstico 4P y tu capital armamos un plan de 4 semanas con cuánto invertir.</p>
      {err && <div className="mt-4"><Aviso>{err}</Aviso></div>}
      <Boton className="mt-6" onClick={generar} disabled={enviando}>{enviando ? "Generando…" : "Generar mi plan estratégico"}</Boton>
    </Tarjeta>
  );
}

export function Generando({ plan }: { plan?: Plan }) {
  const [avisar, setAvisar] = useState(false);
  useEffect(() => {
    try { setAvisar(!!plan && localStorage.getItem(CLAVE_AVISO) === plan.id); } catch { /* sin almacenamiento */ }
  }, [plan]);
  function pedirAviso() {
    try { if (plan) localStorage.setItem(CLAVE_AVISO, plan.id); } catch { /* sin almacenamiento */ }
    setAvisar(true);
  }
  return (
    <Tarjeta>
      <span className="grid h-16 w-16 animate-pulse place-items-center rounded-full bg-indigo-suave text-indigo"><Icono nombre="documento" tam={30} /></span>
      <h3 className="mt-5 text-2xl font-bold">Estamos armando tu plan estratégico</h3>
      <p className="mt-2 max-w-md text-tinta-suave">Usamos tu diagnóstico 4P, tu capital y tu competencia. Suele tardar unos segundos.</p>
      {plan?.demorado && (
        <div className="mt-6 w-full max-w-lg space-y-3">
          <Aviso tipo="info">Está tardando más de lo normal. Seguimos trabajando en segundo plano.</Aviso>
          {avisar
            ? <p className="text-[14px] text-menta-texto">Listo: te avisaremos en Inicio cuando tu plan esté listo.</p>
            : <Boton variante="secundario" onClick={pedirAviso}><Icono nombre="campana" tam={18} />Avisarme cuando esté listo</Boton>}
        </div>
      )}
    </Tarjeta>
  );
}

function ErrorPlan({ plan, alCambiar }: { plan: Plan; alCambiar: (p: Plan) => void }) {
  const [enviando, setEnviando] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  async function reintentar() {
    setEnviando(true);
    try {
      alCambiar(await api<Plan>(`/planes/${plan.id}/regenerar`, { method: "POST" }));
    } catch (e) {
      setErr((e as ErrorApi).message);
      setEnviando(false);
    }
  }
  return (
    <Tarjeta>
      <MapaBrujula error tam={240} />
      <h3 className="mt-6 text-2xl font-bold">No pudimos armar tu plan</h3>
      <p className="mt-2 text-tinta-suave">{ERRORES_PLAN[plan.error_codigo ?? ""] ?? ERRORES_PLAN["PLN-500"]} Tu análisis está guardado.</p>
      {err && <div className="mt-4"><Aviso>{err}</Aviso></div>}
      <Boton className="mt-6" onClick={reintentar} disabled={enviando}>{enviando ? "Reintentando…" : "Reintentar"}</Boton>
      <p className="mt-4 text-[14px] text-tinta-suave">Código de error: {plan.error_codigo}</p>
    </Tarjeta>
  );
}

/** Envoltura de Plan e Inversión: resuelve los estados y solo dibuja cuando hay una versión del plan. */
export function ConPlan({ a, children }: { a: EstadoAnalisis; children: (p: Plan, cambiar: (p: Plan) => void) => ReactNode }) {
  const [c, setPlan] = usePlan();
  if (c.tipo === "cargando") return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  if (c.tipo === "error") return <EstadoError error={c.e ?? c.mensaje} />;
  if (c.tipo === "sin") return <SinPlan a={a} alCrear={setPlan} />;
  const p = c.plan;
  if (p.version === 0) return p.generando ? <Generando plan={p} /> : <ErrorPlan plan={p} alCambiar={setPlan} />;
  return <>{children(p, setPlan)}</>;
}
