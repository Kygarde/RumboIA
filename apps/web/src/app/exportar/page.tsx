"use client";

// 26_exportar_plan_megaprompt · HU-017 (exportar) y HU-018 (exportaciones anteriores)
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { IAS, lineas, nombreArchivo, nombreIA, palabrasTexto, SECCIONES, TAREAS, type Megaprompt } from "@/lib/megaprompt";
import { fechaCorta } from "@/lib/seguimiento";
import type { Plan } from "@/lib/plan";
import { Aviso, Boton } from "@/components/ui/Controles";
import { Icono } from "@/components/ui/Icono";
import { usePlan } from "@/components/plan/Estados";
import { mensajeError } from "@/lib/errores";

async function copiar(texto: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(texto);
    return true;
  } catch {
    const t = document.createElement("textarea");
    t.value = texto;
    document.body.appendChild(t);
    t.select();
    const ok = document.execCommand("copy");
    t.remove();
    return ok;
  }
}

function descargar(m: Megaprompt) {
  const url = URL.createObjectURL(new Blob([m.contenido_md], { type: "text/markdown;charset=utf-8" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = nombreArchivo(m.created_at);
  a.click();
  URL.revokeObjectURL(url);
}

function Historial({ alCerrar }: { alCerrar: () => void }) {
  const [xs, setXs] = useState<Megaprompt[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copiado, setCopiado] = useState<string | null>(null);
  useEffect(() => { api<Megaprompt[]>("/megaprompts").then(setXs).catch((e: ErrorApi) => setError(mensajeError(e))); }, []);
  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-tinta/40" onClick={alCerrar}>
      <aside role="dialog" aria-modal="true" aria-labelledby="titulo-historial" onClick={(e) => e.stopPropagation()}
        className="flex h-full w-full max-w-[480px] flex-col overflow-y-auto bg-white p-7 shadow-tarjeta">
        <div className="flex items-center justify-between">
          <h2 id="titulo-historial" className="text-[24px] font-bold">Exportaciones anteriores</h2>
          <button onClick={alCerrar} aria-label="Cerrar" className="text-tinta-suave hover:text-tinta"><Icono nombre="cerrar" tam={22} /></button>
        </div>
        {error && <div className="mt-4"><Aviso>{error}</Aviso></div>}
        {!xs && !error && <p className="mt-6 text-tinta-suave" aria-busy="true">Cargando…</p>}
        {xs && xs.length === 0 && <p className="mt-8 text-center text-[17px] text-tinta-suave">Aún no exportaste ningún plan</p>}
        <ul className="mt-6 space-y-3">
          {xs?.map((m) => (
            <li key={m.id} className="rounded-control border border-arena p-4">
              <p className="font-semibold">{m.tarea}</p>
              <p className="text-[14px] text-tinta-suave">
                {m.created_at ? fechaCorta(m.created_at) : ""} · {nombreIA(m.ia_destino)} · {palabrasTexto(m.palabras)}
              </p>
              <div className="mt-3 flex gap-2">
                <button onClick={async () => { if (await copiar(m.contenido_md)) setCopiado(m.id); }}
                  className="inline-flex h-9 items-center gap-1.5 rounded-control border border-indigo px-3 text-[14px] font-semibold text-indigo hover:bg-indigo-suave">
                  <Icono nombre={copiado === m.id ? "check" : "documento"} tam={16} />{copiado === m.id ? "Copiado" : "Copiar"}
                </button>
                <button onClick={() => descargar(m)}
                  className="inline-flex h-9 items-center gap-1.5 rounded-control border border-arena px-3 text-[14px] text-tinta hover:bg-crema">
                  <Icono nombre="descarga" tam={16} />.md
                </button>
              </div>
            </li>
          ))}
        </ul>
      </aside>
    </div>
  );
}

function Vista({ plan }: { plan: Plan }) {
  const [ia, setIa] = useState("generico");
  const [secciones, setSecciones] = useState<string[]>(SECCIONES.map(([c]) => c));
  const [tarea, setTarea] = useState("calendario");
  const [vista, setVista] = useState<Megaprompt | null>(null);
  const [generado, setGenerado] = useState<Megaprompt | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [copiado, setCopiado] = useState(false);
  const [historial, setHistorial] = useState(false);
  const pedido = useRef(0);

  // Vista previa en vivo: no guarda nada (?vista_previa=true). Cambiar una opción invalida lo generado.
  useEffect(() => {
    setGenerado(null);
    setCopiado(false);
    if (!secciones.length) { setVista(null); return; }
    const n = ++pedido.current;
    const t = setTimeout(() => {
      api<Megaprompt>(`/planes/${plan.id}/megaprompt?vista_previa=true`, { method: "POST", json: { ia_destino: ia, secciones, tarea } })
        .then((m) => { if (n === pedido.current) { setVista(m); setError(null); } })
        .catch((e: ErrorApi) => n === pedido.current && setError(e.message));
    }, 250);
    return () => clearTimeout(t);
  }, [plan.id, ia, secciones, tarea]);

  async function generar() {
    setEnviando(true);
    setError(null);
    try {
      const m = await api<Megaprompt>(`/planes/${plan.id}/megaprompt`, { method: "POST", json: { ia_destino: ia, secciones, tarea } });
      setGenerado(m);
      setVista(m);
    } catch (e) {
      setError((e as ErrorApi).message);
    }
    setEnviando(false);
  }
  const alternar = (c: string) => setSecciones(secciones.includes(c) ? secciones.filter((x) => x !== c) : [...secciones, c]);
  const actual = generado ?? vista;

  return (
    <div className="space-y-6 pb-28">
      <section className="flex flex-wrap items-center gap-4 rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
        <div className="mr-auto">
          <h2 className="text-[32px] font-bold sm:text-[40px]">Exportar como megaprompt</h2>
          <p className="mt-1 text-[17px] text-tinta-suave">Lleva tu plan a cualquier IA para crear contenido, anuncios o un plan de acción detallado</p>
        </div>
        <span className="inline-flex items-center gap-2 rounded-full bg-menta-fondo px-4 py-2 font-semibold text-menta-texto">
          <Icono nombre="check" tam={18} />Plan aprobado
        </span>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1fr_1.7fr]">
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <h3 className="text-[14px] font-semibold uppercase tracking-wide text-tinta-suave">IA de destino</h3>
          <div className="mt-3 flex flex-wrap gap-2" role="radiogroup" aria-label="IA de destino">
            {IAS.map(([c, t]) => (
              <button key={c} role="radio" aria-checked={ia === c} onClick={() => setIa(c)}
                className={`rounded-full border px-5 py-2.5 text-[16px] transition ${ia === c ? "border-indigo bg-indigo text-white" : "border-arena bg-white hover:border-indigo"}`}>
                {t}
              </button>
            ))}
          </div>
          <h3 className="mt-7 text-[14px] font-semibold uppercase tracking-wide text-tinta-suave">Secciones a incluir</h3>
          <ul className="mt-2 divide-y divide-arena">
            {SECCIONES.map(([c, t]) => (
              <li key={c}>
                <label className="flex cursor-pointer items-center gap-3 py-3 text-[17px]">
                  <input type="checkbox" checked={secciones.includes(c)} onChange={() => alternar(c)} className="h-5 w-5 accent-[#2D2A6E]" />
                  {t}
                </label>
              </li>
            ))}
          </ul>
          {!secciones.length && <p role="alert" className="text-[13px] text-rojo">Marca al menos una sección</p>}
          <label htmlFor="tarea" className="mt-7 block text-[14px] font-semibold uppercase tracking-wide text-tinta-suave">¿Qué le pedirás a la IA?</label>
          <select id="tarea" value={tarea} onChange={(e) => setTarea(e.target.value)}
            className="mt-3 h-12 w-full rounded-control border border-arena bg-white px-4 text-[16px] outline-none focus:border-indigo">
            {TAREAS.map(([c, t]) => <option key={c} value={c}>{t}</option>)}
          </select>
          <p className="mt-6 flex gap-3 rounded-control bg-indigo-suave px-4 py-3 text-[14px] text-indigo">
            <Icono nombre="candado" tam={18} />No incluimos datos personales ni de contacto en el megaprompt.
          </p>
        </section>

        <section className="flex min-h-[420px] flex-col rounded-tarjeta bg-tinta p-7 text-white shadow-tarjeta">
          <div className="flex items-center gap-3 border-b border-white/15 pb-4">
            <Icono nombre="chispa" tam={20} className="text-[#F08A5D]" />
            <h3 className="mr-auto text-[20px] font-semibold">{generado ? "Megaprompt generado" : "Vista previa"}</h3>
            {actual && <span className="rounded-full bg-white/10 px-3 py-1 text-[14px]">{palabrasTexto(actual.palabras)}</span>}
          </div>
          <pre className="mt-4 max-h-[520px] flex-1 overflow-auto whitespace-pre-wrap font-mono text-[14px] leading-relaxed" aria-live="polite">
            {actual
              ? lineas(actual.contenido_md).map((l, i) => (
                  <span key={i} className={l.titulo ? "font-bold text-[#F08A5D]" : "text-white/90"}>{l.texto}{"\n"}</span>))
              : <span className="text-white/60">{secciones.length ? "Armando la vista previa…" : "Marca al menos una sección."}</span>}
          </pre>
        </section>
      </div>
      {error && <Aviso>{error}</Aviso>}
      {generado && <Aviso tipo="exito">Listo: tu megaprompt quedó guardado en tus exportaciones. Cópialo o descárgalo.</Aviso>}

      <div className="fixed inset-x-0 bottom-0 z-20 border-t border-arena bg-white md:left-[248px]">
        <div className="flex flex-wrap items-center gap-3 px-6 py-4 md:px-8">
          <button onClick={() => setHistorial(true)} className="mr-auto inline-flex items-center gap-2 text-[17px] font-semibold text-indigo underline">
            <Icono nombre="reloj" tam={18} />Ver exportaciones anteriores
          </button>
          <Boton variante="secundario" disabled={!generado} title={generado ? undefined : "Genera tu megaprompt para copiarlo"}
            onClick={async () => generado && setCopiado(await copiar(generado.contenido_md))}>
            <Icono nombre={copiado ? "check" : "documento"} tam={18} />{copiado ? "Copiado" : "Copiar al portapapeles"}
          </Boton>
          <Boton variante="secundario" disabled={!generado} onClick={() => generado && descargar(generado)}>
            <Icono nombre="descarga" tam={18} />Descargar .md
          </Boton>
          <Boton onClick={generar} disabled={enviando || !secciones.length || !!generado}>
            <Icono nombre="chispa" tam={18} />{enviando ? "Generando…" : generado ? "Generado" : "Generar megaprompt"}
          </Boton>
        </div>
      </div>
      {historial && <Historial alCerrar={() => setHistorial(false)} />}
    </div>
  );
}

function Contenido() {
  const [c] = usePlan();
  if (c.tipo === "cargando") return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  if (c.tipo === "error") return <Aviso>{c.mensaje}</Aviso>;
  if (c.tipo === "ok" && c.plan.estado === "aprobado" && !c.plan.generando) return <Vista plan={c.plan} />;
  return (   // HU-017 esc. 3
    <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-16 text-center shadow-tarjeta">
      <span className="grid h-16 w-16 place-items-center rounded-full bg-ambar/15 text-[#9A5B00]"><Icono nombre="candado" tam={30} /></span>
      <h3 className="mt-5 text-2xl font-bold">Aprueba tu plan para exportarlo</h3>
      <p className="mt-2 max-w-md text-tinta-suave">El megaprompt se arma con tu plan aprobado: objetivo, estrategias, cronograma y presupuesto.</p>
      <Link href="/plan" className="mt-6 inline-flex h-12 items-center rounded-control bg-terracota px-8 font-semibold text-white">Ir a mi plan</Link>
    </section>
  );
}

export default function Pagina() {
  return <AppShell titulo="Exportar megaprompt" rol="emprendedor"><Contenido /></AppShell>;
}
