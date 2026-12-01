"use client";

// 04–07 · Onboarding en 4 pasos · HU-005, HU-006, HU-007, HU-008
// Cada paso se guarda en el servidor al pulsar «Continuar»: si se cierra el navegador se retoma donde quedó (HU-005 esc. 3).
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import { api, ErrorApi, type Usuario } from "@/lib/api";
import { rutaInicio } from "@/lib/reglas";
import {
  ANTIGUEDADES, CANALES, DISTRITOS, MONTO_INVALIDO, OBJETIVOS, PASOS, RADIO_MAX, RADIO_MIN,
  leerMonto, limitarRadio, margenPct, pasoParaRetomar, soles, validarFinanzas, validarPerfil,
  type ErroresCampo, type Negocio, type Objetivo, type Producto,
} from "@/lib/onboarding";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { Icono, Logo, type NombreIcono } from "@/components/ui/Icono";
import { MapaZona } from "@/components/onboarding/MapaZona";

// ------------------------------------------------------------------ utilidades de UI
function erroresDe(x: unknown): ErroresCampo {
  const e = x as ErrorApi;
  const out: ErroresCampo = {};
  e?.problema?.errores?.forEach((it) => { out[it.campo] = out[it.campo] ?? it.mensaje; });
  return out;
}

function mensajeGeneral(x: unknown): string | null {
  const e = x as ErrorApi;
  if (!e?.problema) return "Ocurrió un problema. Intenta de nuevo.";
  return e.problema.errores?.length ? null : e.message;
}

function Etiqueta({ htmlFor, children }: { htmlFor?: string; children: ReactNode }) {
  return <label htmlFor={htmlFor} className="block text-[15px] font-semibold text-tinta">{children}</label>;
}

function ErrorCampo({ id, texto }: { id: string; texto?: string }) {
  return texto ? <p id={`${id}-error`} role="alert" className="mt-1.5 text-[13px] text-rojo">{texto}</p> : null;
}

function Selector({ id, valor, onCambio, opciones, vacio, error }: {
  id: string; valor: string; onCambio: (v: string) => void; opciones: [string, string][]; vacio: string; error?: string;
}) {
  return (
    <>
      <div className="relative">
        <select id={id} value={valor} onChange={(e) => onCambio(e.target.value)} aria-invalid={!!error}
          aria-describedby={error ? `${id}-error` : undefined}
          className={`h-14 w-full appearance-none rounded-control border bg-white px-4 pr-10 text-[16px] outline-none focus:border-indigo
            ${error ? "border-rojo" : "border-arena"} ${valor ? "text-tinta" : "text-tinta-suave"}`}>
          <option value="">{vacio}</option>
          {opciones.map(([v, t]) => <option key={v} value={v}>{t}</option>)}
        </select>
        <svg className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2" width="14" height="14" viewBox="0 0 24 24"
          fill="none" stroke="currentColor" strokeWidth={2} aria-hidden="true"><path d="m6 9 6 6 6-6" /></svg>
      </div>
      <ErrorCampo id={id} texto={error} />
    </>
  );
}

function Pie({ onAtras, principal, enviando, textoPrincipal = "Continuar" }: {
  onAtras: () => void; principal?: () => void; enviando: boolean; textoPrincipal?: string;
}) {
  return (
    <div className="flex items-center justify-between gap-4 pt-2">
      <Boton type="button" variante="secundario" onClick={onAtras} className="min-w-[94px]">Atrás</Boton>
      <Boton type={principal ? "button" : "submit"} onClick={principal} disabled={enviando} className="min-w-[134px]">
        {enviando ? "Guardando…" : textoPrincipal}
      </Boton>
    </div>
  );
}

function Tarjeta({ ancho, children }: { ancho: string; children: ReactNode }) {
  return <div className={`mx-auto w-full ${ancho} rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta sm:p-9`}>{children}</div>;
}

function Progreso({ paso }: { paso: number }) {
  return (
    <div className="text-center">
      <h1 className="text-[28px] font-bold leading-tight sm:text-[40px]">Paso {paso} de 4 · {PASOS[paso - 1]}</h1>
      <div className="mt-5 flex justify-center gap-2" role="progressbar" aria-valuemin={1} aria-valuemax={4} aria-valuenow={paso}
        aria-label={`Paso ${paso} de 4`}>
        {[1, 2, 3, 4].map((i) => (
          <span key={i} className={`h-1.5 w-16 rounded-full sm:w-[100px] ${i < paso ? "bg-menta" : i === paso ? "bg-terracota" : "bg-arena"}`} />
        ))}
      </div>
    </div>
  );
}

type PropsPaso = { negocio: Negocio; onGuardado: (n: Negocio, siguiente: number) => void; onAtras: () => void };

// ------------------------------------------------------------------ 04 · Paso 1 · HU-005
function PasoPerfil({ negocio, onGuardado, onAtras }: PropsPaso) {
  const [f, setF] = useState({
    nombre: negocio.nombre ?? "", distrito: negocio.distrito ?? "", antiguedad: negocio.antiguedad ?? "", canales: negocio.canales,
  });
  const [err, setErr] = useState<ErroresCampo>({});
  const [general, setGeneral] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  function alternar(c: string) {
    setF({ ...f, canales: f.canales.includes(c) ? f.canales.filter((x) => x !== c) : [...f.canales, c] });
  }

  async function enviar(e: FormEvent) {
    e.preventDefault();
    const locales = validarPerfil(f);
    setErr(locales);
    setGeneral(null);
    if (Object.keys(locales).length) return;  // esc. 2: no avanza
    setEnviando(true);
    try {
      const n = await api<Negocio>("/negocio", { method: "PUT", json: f });
      onGuardado(n, 2);
    } catch (x) {
      setErr(erroresDe(x));
      setGeneral(mensajeGeneral(x));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Tarjeta ancho="max-w-[700px]">
      <form onSubmit={enviar} noValidate className="space-y-6">
        {general && <Aviso>{general}</Aviso>}
        <div className="space-y-2.5">
          <Etiqueta htmlFor="nombre">¿Cómo se llama tu negocio?</Etiqueta>
          <input id="nombre" value={f.nombre} maxLength={120} placeholder="Ej.: Dulce Mía Repostería" autoComplete="organization"
            onChange={(e) => setF({ ...f, nombre: e.target.value })} aria-invalid={!!err.nombre}
            aria-describedby={err.nombre ? "nombre-error" : undefined}
            className={`h-14 w-full rounded-control border bg-white px-4 text-[16px] outline-none focus:border-indigo ${err.nombre ? "border-rojo" : "border-arena"}`} />
          <ErrorCampo id="nombre" texto={err.nombre} />
        </div>
        <div className="space-y-2.5">
          <span className="block text-[15px] font-semibold">Rubro</span>
          <span className="inline-flex rounded-full bg-terracota/10 px-4 py-2 text-[14px] font-semibold text-terracota">Repostería</span>
        </div>
        <div className="grid gap-6 sm:grid-cols-2">
          <div className="space-y-2.5">
            <Etiqueta htmlFor="distrito">Distrito</Etiqueta>
            <Selector id="distrito" valor={f.distrito} onCambio={(v) => setF({ ...f, distrito: v })} vacio="Elige tu distrito"
              opciones={DISTRITOS.map((d) => [d, d])} error={err.distrito} />
          </div>
          <div className="space-y-2.5">
            <Etiqueta htmlFor="antiguedad">¿Desde cuándo vendes?</Etiqueta>
            <Selector id="antiguedad" valor={f.antiguedad} onCambio={(v) => setF({ ...f, antiguedad: v })} vacio="Elige una opción"
              opciones={ANTIGUEDADES} error={err.antiguedad} />
          </div>
        </div>
        <fieldset>
          <legend className="text-[15px] font-semibold">¿Dónde vendes hoy?</legend>
          <div className="mt-3.5 flex flex-wrap gap-3">
            {CANALES.map(([v, t]) => {
              const activo = f.canales.includes(v);
              return (
                <button key={v} type="button" onClick={() => alternar(v)} aria-pressed={activo}
                  className={`h-10 rounded-full border px-4 text-[15px] transition
                    ${activo ? "border-indigo bg-indigo-suave text-indigo" : "border-transparent bg-indigo-suave/60 text-tinta-suave hover:border-indigo/40"}`}>
                  {t}
                </button>
              );
            })}
          </div>
          <ErrorCampo id="canales" texto={err.canales} />
        </fieldset>
        <Pie onAtras={onAtras} enviando={enviando} />
      </form>
    </Tarjeta>
  );
}

// ------------------------------------------------------------------ 05 · Paso 2 · HU-006
function Margen({ pct }: { pct: number | null }) {
  if (pct === null) return <span className="text-tinta-suave">—</span>;
  const perdida = pct < 0;
  return (
    <span className={`inline-flex rounded-full px-3.5 py-1.5 text-[14px] font-medium ${perdida ? "bg-rojo/10 text-rojo" : "bg-menta-fondo text-menta-texto"}`}>
      {Math.round(pct)}%
    </span>
  );
}

function Miniatura({ p }: { p: Pick<Producto, "nombre" | "foto_url"> }) {
  if (p.foto_url) {
    // eslint-disable-next-line @next/next/no-img-element
    return <img src={p.foto_url} alt="" className="h-14 w-20 shrink-0 rounded-control object-cover" referrerPolicy="no-referrer" />;
  }
  return (
    <span className="grid h-14 w-20 shrink-0 place-items-center rounded-control bg-terracota/10 font-titulo text-xl font-bold text-terracota" aria-hidden="true">
      {p.nombre.trim().charAt(0).toUpperCase() || "?"}
    </span>
  );
}

type Borrador = { id: string | null; nombre: string; costo: string; precio: string; foto_url: string };
const VACIO: Borrador = { id: null, nombre: "", costo: "", precio: "", foto_url: "" };

function FormProducto({ inicial, onListo, onCancelar }: { inicial: Borrador; onListo: () => void; onCancelar: () => void }) {
  const [b, setB] = useState(inicial);
  const [err, setErr] = useState<ErroresCampo>({});
  const [general, setGeneral] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const costo = leerMonto(b.costo);
  const precio = leerMonto(b.precio);
  const pct = costo !== null && precio !== null ? margenPct(costo, precio) : null;

  function blurMonto(campo: "costo" | "precio") {
    const v = leerMonto(b[campo]);
    setErr({ ...err, [campo]: b[campo] && (v === null || (campo === "precio" && v === 0)) ? MONTO_INVALIDO : undefined });
  }

  async function guardar(e: FormEvent) {
    e.preventDefault();
    const locales: ErroresCampo = {};
    if (!b.nombre.trim()) locales.nombre = "Este dato es obligatorio";
    if (costo === null) locales.costo = MONTO_INVALIDO;
    if (precio === null || precio === 0) locales.precio = MONTO_INVALIDO;
    setErr(locales);
    if (Object.keys(locales).length) return;
    setEnviando(true);
    setGeneral(null);
    const json = { nombre: b.nombre, costo, precio, foto_url: b.foto_url.trim() || null };
    try {
      if (b.id) await api(`/negocio/productos/${b.id}`, { method: "PUT", json });
      else await api("/negocio/productos", { method: "POST", json });
      onListo();
    } catch (x) {
      setErr(erroresDe(x));
      setGeneral(mensajeGeneral(x));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={guardar} noValidate className="space-y-4 rounded-tarjeta border border-indigo/30 bg-indigo-suave/30 p-5">
      {general && <Aviso>{general}</Aviso>}
      <div className="grid gap-4 sm:grid-cols-[2fr_1fr_1fr]">
        <Campo id="p-nombre" etiqueta="Producto" value={b.nombre} maxLength={120} placeholder="Ej.: Torta de chocolate" autoFocus
          onChange={(e) => setB({ ...b, nombre: e.target.value })} error={err.nombre} />
        <Campo id="p-costo" etiqueta="Costo (S/)" inputMode="decimal" value={b.costo} placeholder="38"
          onChange={(e) => setB({ ...b, costo: e.target.value })} onBlur={() => blurMonto("costo")} error={err.costo} />
        <Campo id="p-precio" etiqueta="Precio (S/)" inputMode="decimal" value={b.precio} placeholder="65"
          onChange={(e) => setB({ ...b, precio: e.target.value })} onBlur={() => blurMonto("precio")} error={err.precio} />
      </div>
      <Campo id="p-foto" etiqueta="Enlace de la foto (opcional)" type="url" value={b.foto_url} placeholder="https://…"
        onChange={(e) => setB({ ...b, foto_url: e.target.value })} error={err.foto_url} />
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="flex items-center gap-2 text-[14px]" aria-live="polite">
          Margen: <Margen pct={pct} />
          {pct !== null && pct < 0 && <strong className="text-rojo">Estás vendiendo a pérdida</strong>}
        </p>
        <div className="flex gap-3">
          <Boton type="button" variante="secundario" className="!h-10" onClick={onCancelar}>Cancelar</Boton>
          <Boton type="submit" variante="indigo" className="!h-10" disabled={enviando}>{enviando ? "Guardando…" : "Guardar producto"}</Boton>
        </div>
      </div>
    </form>
  );
}

function PasoCatalogo({ onGuardado, onAtras }: PropsPaso) {
  const [productos, setProductos] = useState<Producto[] | null>(null);
  const [editando, setEditando] = useState<Borrador | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  async function cargar() {
    const lista = await api<Producto[]>("/negocio/productos").catch(() => [] as Producto[]);
    setProductos(lista);
    if (lista.length === 0) setEditando(VACIO);
  }
  useEffect(() => { void cargar(); }, []);

  async function eliminar(p: Producto) {
    if (!window.confirm(`¿Eliminar «${p.nombre}» de tu catálogo?`)) return;
    await api(`/negocio/productos/${p.id}`, { method: "DELETE" }).catch(() => undefined);
    void cargar();
  }

  async function continuar() {
    if (!productos?.length) { setAviso("Agrega al menos 1 producto"); return; }  // esc. 3
    const n = await api<Negocio>("/negocio");
    onGuardado(n, 3);
  }

  return (
    <Tarjeta ancho="max-w-[1060px]">
      <div className="space-y-6">
        {aviso && <Aviso>{aviso}</Aviso>}
        <div className="overflow-x-auto">
          <table className="w-full min-w-[560px] text-left">
            <thead>
              <tr className="bg-crema text-[14px] text-tinta-suave">
                <th className="rounded-l-control px-4 py-4 font-semibold">Producto</th>
                <th className="px-4 py-4 font-semibold">Costo</th>
                <th className="px-4 py-4 font-semibold">Precio</th>
                <th className="px-4 py-4 font-semibold">Margen</th>
                <th className="rounded-r-control px-4 py-4"><span className="sr-only">Acciones</span></th>
              </tr>
            </thead>
            <tbody>
              {productos === null && <tr><td colSpan={5} className="px-4 py-8 text-center text-tinta-suave">Cargando…</td></tr>}
              {productos?.map((p) => (
                <tr key={p.id} className="border-b border-arena last:border-0">
                  <td className="px-4 py-3.5">
                    <span className="flex items-center gap-5 text-[16px]"><Miniatura p={p} />{p.nombre}</span>
                  </td>
                  <td className="px-4 py-3.5 text-[16px]">{soles(p.costo)}</td>
                  <td className="px-4 py-3.5 text-[16px]">{soles(p.precio)}</td>
                  <td className="px-4 py-3.5">
                    <Margen pct={p.margen_pct} />
                    {p.a_perdida && <span className="ml-2 text-[13px] font-semibold text-rojo">Estás vendiendo a pérdida</span>}
                  </td>
                  <td className="px-4 py-3.5 text-right">
                    <span className="inline-flex gap-1">
                      <button type="button" title="Editar" aria-label={`Editar ${p.nombre}`}
                        onClick={() => setEditando({ id: p.id, nombre: p.nombre, costo: String(p.costo), precio: String(p.precio), foto_url: p.foto_url ?? "" })}
                        className="grid h-9 w-9 place-items-center rounded-control text-tinta-suave hover:bg-crema hover:text-indigo">
                        <Icono nombre="lapiz" tam={18} />
                      </button>
                      <button type="button" title="Eliminar" aria-label={`Eliminar ${p.nombre}`} onClick={() => eliminar(p)}
                        className="grid h-9 w-9 place-items-center rounded-control text-tinta-suave hover:bg-rojo/10 hover:text-rojo">
                        <Icono nombre="basura" tam={18} />
                      </button>
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {editando ? (
          <FormProducto key={editando.id ?? "nuevo"} inicial={editando}
            onListo={() => { setEditando(null); setAviso(null); void cargar(); }}
            onCancelar={() => setEditando(null)} />
        ) : (
          <button type="button" onClick={() => setEditando(VACIO)}
            className="flex items-center gap-1.5 text-[17px] font-semibold text-indigo hover:underline">
            <Icono nombre="mas" tam={18} />Agregar producto
          </button>
        )}
        <p className="flex items-center gap-2 rounded-control border border-dashed border-arena px-4 py-3 text-[14px] text-tinta-suave">
          <Icono nombre="info" tam={18} />
          El margen se calcula solo: (precio − costo) ÷ precio. Lo usamos para ver si tu precio compite en tu zona.
        </p>
        <Pie onAtras={onAtras} principal={continuar} enviando={false} />
      </div>
    </Tarjeta>
  );
}

// ------------------------------------------------------------------ 06 · Paso 3 · HU-007
const ICONO_OBJETIVO: Record<Objetivo, NombreIcono> = { primeras_ventas: "inicio", clientes_frecuentes: "usuarios", subir_precio: "tendencia" };

function PasoCapital({ negocio, onGuardado, onAtras }: PropsPaso) {
  const f0 = negocio.finanzas;
  const [capital, setCapital] = useState(f0 ? String(f0.capital) : "");
  const [presupuesto, setPresupuesto] = useState(f0?.presupuesto_mensual ?? 0);
  const [objetivo, setObjetivo] = useState<Objetivo | "">(f0?.objetivo ?? "");
  const [err, setErr] = useState<ErroresCampo>({});
  const [general, setGeneral] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const cap = leerMonto(capital);
  const maximo = Math.max(cap ?? 0, presupuesto);
  const paso = maximo > 2000 ? 50 : 10;

  async function enviar(e: FormEvent) {
    e.preventDefault();
    const locales = validarFinanzas(capital, presupuesto, objetivo);
    setErr(locales);
    setGeneral(null);
    if (Object.keys(locales).length) return;
    setEnviando(true);
    try {
      await api("/negocio/finanzas", { method: "PUT", json: { capital: cap, presupuesto_mensual: presupuesto, objetivo } });
      onGuardado(await api<Negocio>("/negocio"), 4);
    } catch (x) {
      setErr(erroresDe(x));
      setGeneral(mensajeGeneral(x));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Tarjeta ancho="max-w-[900px]">
      <form onSubmit={enviar} noValidate className="space-y-7">
        {general && <Aviso>{general}</Aviso>}
        <div className="space-y-2.5">
          <Etiqueta htmlFor="capital">Capital disponible para invertir</Etiqueta>
          <div className={`flex h-14 items-center rounded-control border bg-white px-4 focus-within:border-indigo ${err.capital ? "border-rojo" : "border-arena"}`}>
            <span className="mr-2 text-[16px] text-tinta-suave">S/</span>
            <input id="capital" inputMode="decimal" value={capital} placeholder="1,500" aria-invalid={!!err.capital}
              aria-describedby={err.capital ? "capital-error" : undefined}
              onChange={(e) => setCapital(e.target.value)}
              onBlur={() => setErr({ ...err, capital: capital && leerMonto(capital) === null ? MONTO_INVALIDO : undefined })}
              className="h-full w-full bg-transparent text-[16px] outline-none" />
          </div>
          <ErrorCampo id="capital" texto={err.capital} />
        </div>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <Etiqueta htmlFor="presupuesto">Presupuesto mensual para marketing</Etiqueta>
            <span className="text-[17px] font-bold text-indigo">{soles(presupuesto)}</span>
          </div>
          <input id="presupuesto" type="range" min={0} max={maximo || 100} step={paso} value={presupuesto} disabled={!cap}
            onChange={(e) => setPresupuesto(Number(e.target.value))} aria-valuetext={soles(presupuesto)}
            className="w-full accent-indigo disabled:opacity-40" />
          {!cap && <p className="text-[13px] text-tinta-suave">Primero escribe tu capital.</p>}
          <ErrorCampo id="presupuesto_mensual" texto={err.presupuesto_mensual} />
        </div>
        <fieldset>
          <legend className="text-[20px] font-bold">¿Qué quieres lograr primero?</legend>
          <div className="mt-4 grid gap-4 sm:grid-cols-3">
            {OBJETIVOS.map(([v, t]) => {
              const activo = objetivo === v;
              return (
                <button key={v} type="button" onClick={() => setObjetivo(v)} aria-pressed={activo}
                  className={`flex flex-col items-center gap-3 rounded-tarjeta border-[1.5px] px-4 py-6 text-[16px] font-semibold transition
                    ${activo ? "border-terracota bg-terracota/5" : "border-arena hover:border-indigo/40"}`}>
                  <span className={activo ? "text-terracota" : "text-indigo"}><Icono nombre={ICONO_OBJETIVO[v]} tam={32} /></span>
                  {t}
                </button>
              );
            })}
          </div>
          <ErrorCampo id="objetivo" texto={err.objetivo} />
        </fieldset>
        <p className="flex items-center gap-3 rounded-control bg-indigo-suave px-5 py-4 text-[16px] text-indigo">
          <Icono nombre="info" tam={22} />Usamos estos datos solo para calcular cuánto te conviene invertir.
        </p>
        <Pie onAtras={onAtras} enviando={enviando} />
      </form>
    </Tarjeta>
  );
}

// ------------------------------------------------------------------ 07 · Paso 4 · HU-008
function PasoZona({ negocio, onGuardado, onAtras }: PropsPaso) {
  const router = useRouter();
  const z0 = negocio.zona;
  const [radio, setRadio] = useState(z0?.radio_km ?? 2);
  const [punto, setPunto] = useState<[number, number] | null>(z0?.lat != null && z0?.lng != null ? [z0.lat, z0.lng] : null);
  const [sinMapa, setSinMapa] = useState(false);
  const [distrito, setDistrito] = useState(z0?.distrito_respaldo ?? negocio.distrito ?? "");
  const [err, setErr] = useState<ErroresCampo>({});
  const [general, setGeneral] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function generar() {
    setGeneral(null);
    const locales: ErroresCampo = {};
    if (sinMapa && !distrito) locales.distrito_respaldo = "Elige tu distrito";
    if (!sinMapa && !punto) locales.mapa = "Toca el mapa para ubicar tu negocio";
    setErr(locales);
    if (Object.keys(locales).length) return;
    setEnviando(true);
    try {
      const zona = sinMapa ? { radio_km: radio, distrito_respaldo: distrito } : { radio_km: radio, lat: punto![0], lng: punto![1] };
      await api("/negocio/zona", { method: "PUT", json: zona });
      const r = await api<{ analisis_id: string }>("/negocio/onboarding/completar", { method: "POST" });
      onGuardado(await api<Negocio>("/negocio"), 5);
      router.replace(`/inicio?analisis=${r.analisis_id}`);
    } catch (x) {
      setErr(erroresDe(x));
      setGeneral(mensajeGeneral(x));
      setEnviando(false);
    }
  }

  const etiquetaRadio = `${radio.toString().replace(".", ",")} km`;
  return (
    <div className="mx-auto w-full max-w-[1100px] space-y-5">
      {general && <Aviso>{general}</Aviso>}
      <div className="grid gap-6 lg:grid-cols-[1fr_300px]">
        <div className="space-y-3">
          {sinMapa ? (
            <div className="space-y-4 rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
              <Aviso tipo="info">El mapa no está disponible. Escribe tu distrito y usaremos su centro para buscar competidores.</Aviso>
              <div className="space-y-2.5">
                <Etiqueta htmlFor="distrito_respaldo">Distrito de tu negocio</Etiqueta>
                <Selector id="distrito_respaldo" valor={distrito} onCambio={setDistrito} vacio="Elige tu distrito"
                  opciones={DISTRITOS.map((d) => [d, d])} error={err.distrito_respaldo} />
              </div>
              <button type="button" onClick={() => setSinMapa(false)} className="text-[14px] font-semibold text-indigo hover:underline">
                Intentar con el mapa otra vez
              </button>
            </div>
          ) : (
            <>
              <MapaZona punto={punto} radioKm={radio} onPunto={(p) => { setPunto(p); setErr({}); }} onNoDisponible={() => setSinMapa(true)} />
              <div className="flex flex-wrap items-center justify-between gap-2 text-[14px] text-tinta-suave">
                <span className="flex items-center gap-1.5">
                  <Icono nombre="pin" tam={16} />
                  {punto ? "Arrastra el pin si quieres ajustarlo." : "Toca el mapa para ubicar tu negocio."}
                </span>
                <button type="button" onClick={() => setSinMapa(true)} className="font-semibold text-indigo hover:underline">
                  Prefiero escribir mi distrito
                </button>
              </div>
              <ErrorCampo id="mapa" texto={err.mapa ?? err.lat} />
            </>
          )}
        </div>
        <aside className="h-fit rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
          <h2 className="text-[24px] font-bold">¿Qué analizamos?</h2>
          <label htmlFor="radio" className="mt-5 block text-[17px] font-bold">{etiquetaRadio}</label>
          <input id="radio" type="range" min={RADIO_MIN} max={RADIO_MAX} step={0.5} value={radio}
            onChange={(e) => setRadio(limitarRadio(Number(e.target.value)))} aria-valuetext={`Radio de búsqueda: ${etiquetaRadio}`}
            className="mt-2 w-full accent-terracota" />
          <div className="flex justify-between text-[12px] text-tinta-suave"><span>0,5 km</span><span>10 km</span></div>
          <ErrorCampo id="radio_km" texto={err.radio_km} />
          <ul className="mt-5 space-y-3.5 border-t border-arena pt-5 text-[16px]">
            {[["Negocios en mapas", "bg-terracota"], ["Reseñas públicas", "bg-terracota"], ["Precios publicados", "bg-indigo"]].map(([t, c]) => (
              <li key={t} className="flex items-center gap-3">
                <span className={`grid h-6 w-6 place-items-center rounded-md text-white ${c}`}><Icono nombre="check" tam={16} /></span>{t}
              </li>
            ))}
          </ul>
        </aside>
      </div>
      <div className="flex items-center justify-between border-t border-arena pt-5">
        <Boton type="button" variante="secundario" onClick={onAtras} className="min-w-[94px]">Atrás</Boton>
        <Boton type="button" onClick={generar} disabled={enviando} className="min-w-[170px]">
          {enviando ? "Generando…" : "Generar mi plan"}
        </Boton>
      </div>
    </div>
  );
}

// ------------------------------------------------------------------ página
export default function Onboarding() {
  const router = useRouter();
  const [negocio, setNegocio] = useState<Negocio | null>(null);
  const [paso, setPaso] = useState(1);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Usuario>("/auth/me")
      .then((u) => {
        if (u.rol !== "emprendedor") { router.replace(rutaInicio(u.rol)); return; }
        return api<Negocio>("/negocio").then((n) => {
          if (n.onboarding_completado) { router.replace("/inicio"); return; }
          setNegocio(n);
          setPaso(pasoParaRetomar(n));  // HU-005 esc. 3
        });
      })
      .catch((e: ErrorApi) => {
        if (e?.status === 401) router.replace("/login");
        else setError(e?.message ?? "No pudimos cargar tu información.");
      });
  }, [router]);

  function guardado(n: Negocio, siguiente: number) {
    setNegocio(n);
    if (siguiente <= 4) {
      setPaso(siguiente);
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  const atras = () => (paso === 1 ? router.push("/inicio") : setPaso(paso - 1));
  const props = negocio ? { negocio, onGuardado: guardado, onAtras: atras } : null;

  return (
    <div className="min-h-screen bg-crema">
      <header className="flex h-[96px] items-center border-b border-arena bg-white px-6 sm:px-16">
        <Link href="/inicio" aria-label="Ir al inicio"><Logo /></Link>
      </header>
      <main className="space-y-9 px-4 py-10 sm:py-16">
        {error && <div className="mx-auto max-w-[700px]"><Aviso>{error}</Aviso></div>}
        {!props && !error && <p className="text-center text-tinta-suave" aria-busy="true">Cargando…</p>}
        {props && (
          <>
            <Progreso paso={paso} />
            {paso === 1 && <PasoPerfil {...props} />}
            {paso === 2 && <PasoCatalogo {...props} />}
            {paso === 3 && <PasoCapital {...props} />}
            {paso === 4 && <PasoZona {...props} />}
          </>
        )}
      </main>
    </div>
  );
}
