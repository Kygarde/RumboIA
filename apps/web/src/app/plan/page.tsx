"use client";

// 13_plan_estrategico + 14_ajuste_plan · HU-013, HU-014 y el acceso a la exportación (HU-017)
import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import type { EstadoAnalisis, P } from "@/lib/analisis";
import { soles } from "@/lib/onboarding";
import { AJUSTES, cronograma, generadoTexto, mesDe, P_PLAN, textoRestantes, type Plan } from "@/lib/plan";
import { Aviso, Boton } from "@/components/ui/Controles";
import { Icono, type NombreIcono } from "@/components/ui/Icono";
import { ConAnalisis, OrigenIA } from "@/components/analisis/Estados";
import { ConPlan } from "@/components/plan/Estados";

const ICONO: Record<P, NombreIcono> = { producto: "caja", precio: "etiqueta", plaza: "camion", promocion: "chispa" };
const ORIGEN: Record<string, string> = { generado: "", ajustado: " · ajustada", regenerado: " · regenerada" };

function Encabezado({ plan, a }: { plan: Plan; a: EstadoAnalisis }) {
  const aprobado = plan.estado === "aprobado";
  return (
    <section className="flex flex-wrap items-center gap-4 rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <div className="mr-auto">
        <h2 className="text-[30px] font-bold sm:text-[40px]">Plan estratégico · {mesDe(plan.generado_at)}</h2>
        <p className="mt-1 text-[14px] text-tinta-suave">Versión {plan.version}{ORIGEN[plan.origen ?? "generado"]}</p>
      </div>
      <OrigenIA a={a} />
      <div className="flex flex-col items-end gap-1">
        {plan.puede_exportar && !plan.generando ? (
          <Link href="/exportar" className="inline-flex h-12 items-center gap-2 rounded-control border-[1.5px] border-indigo bg-white px-5 font-semibold text-indigo transition hover:bg-indigo-suave">
            <Icono nombre="subir" tam={18} />Exportar megaprompt
          </Link>
        ) : (
          <>
            <button disabled title="Aprueba tu plan para exportarlo"
              className="inline-flex h-12 cursor-not-allowed items-center gap-2 rounded-control border-[1.5px] border-indigo bg-white px-5 font-semibold text-indigo opacity-50">
              <Icono nombre="subir" tam={18} />Exportar megaprompt
            </button>
            <span className="text-[13px] text-tinta-suave">Aprueba tu plan para exportarlo</span>
          </>
        )}
      </div>
      <span className={`rounded-full px-4 py-1.5 text-[15px] font-medium ${aprobado ? "bg-menta-fondo text-menta-texto" : "bg-ambar/15 text-[#9A5B00]"}`}>
        {aprobado ? "Aprobado" : "Borrador"}
      </span>
      <span className="text-[17px] text-tinta-suave">{generadoTexto(plan.generado_at)}</span>
    </section>
  );
}

function Cronograma({ plan }: { plan: Plan }) {
  const [detalle, setDetalle] = useState(false);
  const filas = cronograma(plan);
  return (
    <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[640px] border-separate border-spacing-x-3 border-spacing-y-2">
          <caption className="sr-only">Cronograma de 4 semanas por estrategia</caption>
          <thead>
            <tr>
              <th className="w-40" />
              {[1, 2, 3, 4].map((s) => <th key={s} scope="col" className="pb-2 text-[17px] font-semibold">Semana {s}</th>)}
            </tr>
          </thead>
          <tbody>
            {filas.map((f) => (
              <tr key={f.p}>
                <th scope="row" className="text-left text-[17px] font-normal text-tinta-suave">{f.nombre}</th>
                {f.semanas.map((acc, i) => (
                  <td key={i} title={acc.map((x) => x.descripcion).join("\n") || "Sin acciones"}>
                    <div className={`h-6 rounded-md ${acc.length ? P_PLAN[f.p].barra : "bg-crema"}`}
                      aria-label={`${f.nombre}, semana ${i + 1}: ${acc.length ? `${acc.length} acción(es)` : "sin acciones"}`} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <button onClick={() => setDetalle(!detalle)} aria-expanded={detalle} className="mt-4 text-[15px] font-semibold text-indigo hover:underline">
        {detalle ? "Ocultar acciones" : `Ver las ${plan.acciones.length} acciones por semana`}
      </button>
      {detalle && (
        <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {[1, 2, 3, 4].map((s) => (
            <div key={s} className="rounded-control bg-crema p-4">
              <h4 className="font-semibold">Semana {s}</h4>
              <ul className="mt-2 space-y-3">
                {plan.acciones.filter((x) => x.semana === s).map((x) => (
                  <li key={x.id} className="flex gap-2 text-[14px]">
                    <span className="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: P_PLAN[x.p].color }} aria-hidden="true" />
                    <span>{x.descripcion}<span className="block text-tinta-suave">{x.costo_estimado ? `${soles(x.costo_estimado)} · ${x.canal}` : "Sin costo"}</span></span>
                  </li>
                ))}
                {!plan.acciones.some((x) => x.semana === s) && <li className="text-[14px] text-tinta-suave">Sin acciones</li>}
              </ul>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

function PanelAjuste({ plan, alCerrar, alEnviar }: { plan: Plan; alCerrar: () => void; alEnviar: (p: Plan) => void }) {
  const [elegidos, setElegidos] = useState<string[]>([]);
  const [comentario, setComentario] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && alCerrar();
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, [alCerrar]);
  const alternar = (v: string) => setElegidos(elegidos.includes(v) ? elegidos.filter((x) => x !== v) : [...elegidos, v]);
  async function aplicar() {
    setEnviando(true);
    setErr(null);
    try {
      alEnviar(await api<Plan>(`/planes/${plan.id}/ajustar`, { method: "POST", json: { ajustes_rapidos: elegidos, comentario: comentario.trim() || null } }));
    } catch (e) {
      const x = e as ErrorApi;
      setErr(x.delCampo("comentario") ?? x.message);
      setEnviando(false);
    }
  }
  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-tinta/40" onClick={alCerrar}>
      <aside role="dialog" aria-modal="true" aria-labelledby="titulo-ajuste" onClick={(e) => e.stopPropagation()}
        className="flex h-full w-full max-w-[450px] flex-col bg-white p-7 shadow-tarjeta">
        <div className="flex items-center justify-between">
          <h2 id="titulo-ajuste" className="text-[26px] font-bold">Ajustar mi plan</h2>
          <button onClick={alCerrar} aria-label="Cerrar" className="text-tinta-suave hover:text-tinta"><Icono nombre="cerrar" tam={22} /></button>
        </div>
        <div className="mt-6 flex flex-wrap gap-2.5" role="group" aria-label="Ajustes rápidos">
          {AJUSTES.map(([v, t]) => {
            const activo = elegidos.includes(v);
            return (
              <button key={v} onClick={() => alternar(v)} aria-pressed={activo}
                className={`rounded-full border px-4 py-2 text-[15px] transition ${activo ? "border-indigo bg-indigo-suave text-indigo" : "border-transparent bg-indigo-suave/70 text-tinta-suave hover:text-indigo"}`}>
                {t}
              </button>
            );
          })}
        </div>
        <label htmlFor="comentario" className="mt-8 block text-[15px] font-semibold">Cuéntanos qué cambiarías</label>
        <textarea id="comentario" value={comentario} onChange={(e) => setComentario(e.target.value)} maxLength={500} rows={6}
          placeholder="Ej.: Prefiero enfocarme en ferias, no en delivery"
          className="mt-2 w-full rounded-control border border-arena p-4 text-[16px] outline-none focus:border-indigo" />
        <p className="mt-1 text-right text-[13px] text-tinta-suave">{comentario.length}/500</p>
        <p className="mt-2 text-[14px] text-tinta-suave">{textoRestantes(plan.regeneraciones_restantes_hoy)}. Tu versión actual se guarda.</p>
        {err && <div className="mt-4"><Aviso>{err}</Aviso></div>}
        <div className="mt-auto flex justify-between gap-4 pt-6">
          <Boton variante="secundario" onClick={alCerrar}>Cancelar</Boton>
          <Boton onClick={aplicar} disabled={enviando || (!elegidos.length && !comentario.trim()) || plan.regeneraciones_restantes_hoy === 0}>
            {enviando ? "Aplicando…" : "Aplicar cambios"}
          </Boton>
        </div>
      </aside>
    </div>
  );
}

function Vista({ plan, a, cambiar }: { plan: Plan; a: EstadoAnalisis; cambiar: (p: Plan) => void }) {
  const [ajustando, setAjustando] = useState(false);
  const [enviando, setEnviando] = useState<"aprobar" | "regenerar" | null>(null);
  // «Ajustar mi plan» desde Métricas (HU-019 esc. 2) llega con ?ajustar=1
  useEffect(() => {
    if (new URLSearchParams(window.location.search).get("ajustar") === "1" && plan.regeneraciones_restantes_hoy > 0) setAjustando(true);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const [err, setErr] = useState<string | null>(null);
  const sinCambios = plan.regeneraciones_restantes_hoy === 0;
  const ocupado = plan.generando || enviando !== null;

  async function accion(tipo: "aprobar" | "regenerar") {
    setEnviando(tipo);
    setErr(null);
    try {
      cambiar(await api<Plan>(`/planes/${plan.id}/${tipo}`, { method: "POST" }));
    } catch (e) {
      setErr((e as ErrorApi).message);
    }
    setEnviando(null);
  }

  return (
    <div className="space-y-6 pb-28">
      <Encabezado plan={plan} a={a} />
      {plan.generando && <Aviso tipo="info">Aplicando tus cambios… tu plan se actualiza en unos segundos.</Aviso>}
      {!plan.generando && plan.error_codigo && <Aviso>No pudimos aplicar los cambios. Tu plan anterior sigue igual. Intenta de nuevo.</Aviso>}
      {plan.motivo_ajuste && plan.origen === "ajustado" && (
        <p className="text-[14px] text-tinta-suave">Ajustado según: {plan.motivo_ajuste}</p>
      )}
      <section className="rounded-tarjeta border border-l-4 border-arena border-l-terracota bg-white px-7 py-6 shadow-tarjeta">
        <h3 className="text-[24px] font-bold">Objetivo: {plan.objetivo.charAt(0).toLowerCase() + plan.objetivo.slice(1)}</h3>
      </section>
      <div className="grid gap-6 lg:grid-cols-3">
        {plan.estrategias.map((e) => (
          <section key={e.p} className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
            <span className="grid h-12 w-12 place-items-center rounded-control bg-indigo-suave" style={{ color: P_PLAN[e.p].color }}>
              <Icono nombre={ICONO[e.p]} tam={22} />
            </span>
            <p className="mt-5 text-[19px] leading-relaxed"><strong>{P_PLAN[e.p].nombre}:</strong> {e.descripcion}</p>
          </section>
        ))}
      </div>
      <Cronograma plan={plan} />
      <p className="text-[14px] text-tinta-suave">
        Inversión del plan: {soles(plan.inversion_total)} de tu presupuesto de {soles(plan.presupuesto_mensual)}.{" "}
        <Link href="/inversion" className="font-semibold text-indigo hover:underline">Ver cómo repartirla</Link> ·{" "}
        <Link href="/promociones" className="font-semibold text-indigo hover:underline">Agregar promociones</Link>
      </p>
      {err && <Aviso>{err}</Aviso>}

      <div className="fixed inset-x-0 bottom-0 z-20 border-t border-arena bg-white md:left-[248px]">
        <div className="flex flex-wrap items-center gap-3 px-6 py-4 md:px-8">
          <div className="mr-auto">
            <p className="text-[20px] font-semibold">{plan.estado === "aprobado" ? "Tu plan está aprobado" : "¿Te parece este plan?"}</p>
            <p className={`text-[13px] ${sinCambios ? "text-rojo" : "text-tinta-suave"}`}>{textoRestantes(plan.regeneraciones_restantes_hoy)}</p>
          </div>
          <Boton variante="secundario" onClick={() => setAjustando(true)} disabled={ocupado || sinCambios}>Ajustar</Boton>
          <Boton variante="secundario" onClick={() => accion("regenerar")} disabled={ocupado || sinCambios}>
            {enviando === "regenerar" ? "Regenerando…" : "Regenerar"}
          </Boton>
          {plan.estado === "aprobado"
            ? <span className="inline-flex h-12 items-center gap-2 rounded-control bg-menta-fondo px-6 font-semibold text-menta-texto"><Icono nombre="check" tam={18} />Aprobado</span>
            : <Boton onClick={() => accion("aprobar")} disabled={ocupado}>{enviando === "aprobar" ? "Aprobando…" : "Sí, aprobar plan"}</Boton>}
        </div>
      </div>
      {ajustando && <PanelAjuste plan={plan} alCerrar={() => setAjustando(false)} alEnviar={(p) => { setAjustando(false); cambiar(p); }} />}
    </div>
  );
}

export default function Pagina() {
  return (
    <AppShell titulo="Plan estratégico" rol="emprendedor">
      <ConAnalisis>{(a) => <ConPlan a={a}>{(p, cambiar) => <Vista plan={p} a={a} cambiar={cambiar} />}</ConPlan>}</ConAnalisis>
    </AppShell>
  );
}
