"use client";

// 17_marketplace_aliados + 18_solicitud_cotizacion · HU-020 (buscar y cotizar), HU-021 esc. 2 (ver la respuesta) y HU-023 (patrocinados)
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { AppShell } from "@/components/app/AppShell";
import { Patrocinados } from "@/components/marketplace/Patrocinado";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { Icono } from "@/components/ui/Icono";
import { AreaTexto, Etiqueta, Modal } from "@/components/ui/Modal";
import { api, ErrorApi } from "@/lib/api";
import { CATEGORIAS, ESTADO_SOLICITUD, fechaCorta, hoyLima, iconoCategoria, nombreCategoria, type Aliado, type Solicitud } from "@/lib/marketplace";

const soles = (x: number) => `S/ ${x.toLocaleString("es-PE", { maximumFractionDigits: 2 })}`;

function Solicitar({ aliado, alCerrar, alEnviar, alNoDisponible }:
  { aliado: Aliado; alCerrar: () => void; alEnviar: (s: Solicitud) => void; alNoDisponible: () => void }) {
  const [detalle, setDetalle] = useState("");
  const [fecha, setFecha] = useState("");
  const [presupuesto, setPresupuesto] = useState("");
  const [err, setErr] = useState<ErrorApi | null>(null);
  const [errDetalle, setErrDetalle] = useState<string>();
  const [enviando, setEnviando] = useState(false);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    if (!detalle.trim()) { setErrDetalle("Describe lo que necesitas"); return; }   // HU-020 esc. 2: no se envía
    setEnviando(true); setErr(null);
    try {
      const s = await api<Solicitud>("/solicitudes", { method: "POST", json: {
        aliado_id: aliado.id, detalle, fecha_deseada: fecha || null, presupuesto: presupuesto ? Number(presupuesto) : null } });
      alEnviar(s);
    } catch (x) {
      if ((x as ErrorApi).problema?.codigo === "MKT-NO-DISP") return alNoDisponible();   // HU-020 esc. 3
      setErr(x as ErrorApi);
    } finally { setEnviando(false); }
  }

  return (
    <Modal titulo={`Solicitar cotización a ${aliado.nombre_comercial}`} alCerrar={alCerrar}>
      <form onSubmit={enviar} className="space-y-5" noValidate>
        <AreaTexto etiqueta="¿Qué necesitas?" id="detalle" value={detalle} maxLength={1000} placeholder="Ej.: Sesión de fotos para 8 productos"
          onChange={(e) => { setDetalle(e.target.value); setErrDetalle(undefined); }} error={errDetalle ?? err?.delCampo("detalle")} />
        <Campo etiqueta="Fecha deseada" id="fecha" type="date" min={hoyLima()} value={fecha} onChange={(e) => setFecha(e.target.value)}
          error={err?.delCampo("fecha_deseada")} />
        <Campo etiqueta="Presupuesto aproximado (S/)" id="presupuesto" type="number" min={0} step="0.01" inputMode="decimal"
          value={presupuesto} onChange={(e) => setPresupuesto(e.target.value)} error={err?.delCampo("presupuesto")} />
        {err && !err.problema.errores && <Aviso>{err.message}</Aviso>}
        <div className="flex justify-end gap-3 border-t border-arena pt-5">
          <Boton type="button" variante="secundario" onClick={alCerrar}>Cancelar</Boton>
          <Boton type="submit" disabled={enviando}>{enviando ? "Enviando…" : "Enviar solicitud"}</Boton>
        </div>
      </form>
    </Modal>
  );
}

function TarjetaAliado({ a, alSolicitar }: { a: Aliado; alSolicitar: () => void }) {
  return (
    <article className="flex flex-col rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
      <div className="flex items-center gap-4">
        <span className="grid h-14 w-14 place-items-center rounded-full bg-indigo-suave text-indigo"><Icono nombre={iconoCategoria(a.categoria)} tam={24} /></span>
        <div className="min-w-0">
          <h3 className="truncate text-[20px] font-bold">{a.nombre_comercial}</h3>
          <p className="text-[14px] text-tinta-suave">{nombreCategoria(a.categoria)} · {a.distrito}</p>
        </div>
      </div>
      <div className="mt-5 flex items-center justify-between">
        <strong className="text-[17px]">{a.precio_desde !== null ? `Desde ${soles(a.precio_desde)}` : "Precio a cotizar"}</strong>
        {a.calificacion !== null && <span className="text-[#8A5A00]">{a.calificacion.toFixed(1)} ★</span>}
      </div>
      {a.descripcion && <p className="mt-2 text-[12px] text-tinta-suave">{a.descripcion}</p>}
      <button onClick={alSolicitar} className="mt-5 h-12 rounded-control border-[1.5px] border-indigo font-semibold text-indigo hover:bg-indigo-suave">
        Solicitar cotización
      </button>
    </article>
  );
}

function MisSolicitudes({ recarga }: { recarga: number }) {
  const [lista, setLista] = useState<Solicitud[] | null>(null);
  const [err, setErr] = useState<string>();
  const cargar = useCallback(() => api<Solicitud[]>("/solicitudes").then(setLista).catch((e: Error) => setErr(e.message)), []);
  useEffect(() => { cargar(); }, [cargar, recarga]);

  async function aceptar(id: string) {
    try { await api(`/solicitudes/${id}/aceptar`, { method: "POST" }); cargar(); } catch (e) { setErr((e as Error).message); }
  }
  if (err) return <Aviso>{err}</Aviso>;
  if (!lista) return <p className="text-tinta-suave">Cargando…</p>;
  if (!lista.length) return <p className="rounded-tarjeta border border-dashed border-arena bg-white p-8 text-center text-tinta-suave">Aún no pediste cotizaciones.</p>;
  return (
    <ul className="space-y-3">
      {lista.map((s) => {
        const [txt, clase] = ESTADO_SOLICITUD[s.estado];
        return (
          <li key={s.id} className="rounded-tarjeta border border-arena bg-white p-5 shadow-tarjeta">
            <div className="flex flex-wrap items-center gap-3">
              <strong className="mr-auto text-[17px]">{s.aliado}</strong>
              <Etiqueta texto={txt} clase={clase} />
            </div>
            <p className="mt-1 text-[14px] text-tinta-suave">{s.detalle} · para el {fechaCorta(s.fecha_deseada)}</p>
            {s.respuesta && (
              <div className="mt-3 flex flex-wrap items-center gap-3 rounded-control bg-crema p-3 text-[14px]">
                <span className="mr-auto"><strong>Respuesta: {soles(s.respuesta.precio)}</strong>
                  {s.respuesta.fecha_propuesta && ` · ${fechaCorta(s.respuesta.fecha_propuesta)}`}{s.respuesta.mensaje && ` · ${s.respuesta.mensaje}`}</span>
                {s.estado === "respondida" && <Boton variante="indigo" className="h-10" onClick={() => aceptar(s.id)}>Aceptar</Boton>}
              </div>
            )}
          </li>
        );
      })}
    </ul>
  );
}

function Contenido() {
  const [pestana, setPestana] = useState<"buscar" | "mias">("buscar");
  const [categoria, setCategoria] = useState<string | null>(null);
  const [texto, setTexto] = useState("");
  const [aliados, setAliados] = useState<Aliado[] | null>(null);
  const [elegido, setElegido] = useState<Aliado | null>(null);
  const [aviso, setAviso] = useState<{ tipo: "exito" | "error"; texto: string; sugerencias?: Aliado[] } | null>(null);
  const [recarga, setRecarga] = useState(0);

  useEffect(() => {
    const q = new URLSearchParams({ ...(categoria ? { categoria } : {}), ...(texto.trim() ? { q: texto.trim() } : {}) });
    const t = setTimeout(() => api<Aliado[]>(`/aliados?${q}`).then(setAliados).catch(() => setAliados([])), 250);
    return () => clearTimeout(t);
  }, [categoria, texto]);

  const abrir = useCallback(async (id: string) => {
    try {
      const a = await api<Aliado>(`/aliados/${id}`);
      if (!a.disponible) return noDisponible(a);
      setElegido(a);
    } catch { setAviso({ tipo: "error", texto: "Este aliado no está disponible" }); }
  }, []);
  useEffect(() => {   // «Ver aliado» desde un anuncio del inicio
    const id = new URLSearchParams(window.location.search).get("aliado");
    if (id) abrir(id);
  }, [abrir]);

  async function noDisponible(a: Aliado) {   // HU-020 esc. 3: aviso y sugerencias de la misma categoría
    const misma = await api<Aliado[]>(`/aliados?categoria=${a.categoria}`).catch(() => []);
    setElegido(null);
    setAviso({ tipo: "error", texto: "Este aliado no está disponible", sugerencias: misma.filter((x) => x.id !== a.id).slice(0, 3) });
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h2 className="text-[36px] font-bold">Marketplace de aliados</h2>
        <div role="tablist" className="flex rounded-control border border-arena bg-white p-1">
          {([["buscar", "Buscar aliados"], ["mias", "Mis solicitudes"]] as const).map(([k, t]) => (
            <button key={k} role="tab" aria-selected={pestana === k} onClick={() => setPestana(k)}
              className={`h-10 rounded-control px-4 text-[15px] font-semibold ${pestana === k ? "bg-indigo text-white" : "text-tinta-suave"}`}>{t}</button>
          ))}
        </div>
      </div>

      {aviso && (
        <Aviso tipo={aviso.tipo}>
          {aviso.texto}
          {aviso.sugerencias && aviso.sugerencias.length > 0 && (
            <span className="mt-2 block">Prueba con: {aviso.sugerencias.map((s, i) => (
              <button key={s.id} onClick={() => { setAviso(null); setElegido(s); }} className="font-semibold underline">
                {i > 0 && ", "}{s.nombre_comercial}
              </button>))}
            </span>
          )}
        </Aviso>
      )}

      {pestana === "mias" ? <MisSolicitudes recarga={recarga} /> : (
        <>
          <div className="flex flex-wrap items-center gap-3">
            <label className="flex h-12 w-full max-w-[380px] items-center gap-2 rounded-control border border-arena bg-white px-4">
              <Icono nombre="buscar" tam={18} className="text-tinta-suave" />
              <input value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Busca un servicio o aliado" aria-label="Buscar aliado"
                className="w-full bg-transparent outline-none" />
            </label>
            {CATEGORIAS.filter(([k]) => k !== "otros").map(([k, t]) => (
              <button key={k} onClick={() => setCategoria(categoria === k ? null : k)} aria-pressed={categoria === k}
                className={`h-10 rounded-full px-4 text-[15px] ${categoria === k ? "bg-indigo text-white" : "bg-indigo-suave text-tinta-suave"}`}>{t}</button>
            ))}
          </div>
          <Patrocinados alElegir={abrir} />
          {!aliados ? <p className="text-tinta-suave">Cargando aliados…</p> : aliados.length === 0
            ? <p className="rounded-tarjeta border border-dashed border-arena bg-white p-8 text-center text-tinta-suave">No hay aliados con ese filtro.</p>
            : <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
                {aliados.map((a) => <TarjetaAliado key={a.id} a={a} alSolicitar={() => { setAviso(null); setElegido(a); }} />)}
              </div>}
          <p className="text-[12px] text-tinta-suave">Los aliados de la demo son negocios ficticios. Los anuncios patrocinados no cambian tu análisis ni tu plan.</p>
        </>
      )}

      {elegido && (
        <Solicitar aliado={elegido} alCerrar={() => setElegido(null)} alNoDisponible={() => noDisponible(elegido)}
          alEnviar={(s) => {
            setElegido(null); setRecarga((n) => n + 1);
            setAviso({ tipo: "exito", texto: `Solicitud enviada a ${s.aliado}. Te avisaremos cuando responda.` });
          }} />
      )}
    </div>
  );
}

export default function Aliados() {
  return <AppShell titulo="Aliados" rol="emprendedor"><Contenido /></AppShell>;
}
