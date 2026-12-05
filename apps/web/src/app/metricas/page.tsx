"use client";

// 19_seguimiento_metricas · HU-019
import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { AppShell } from "@/components/app/AppShell";
import { api, ErrorApi } from "@/lib/api";
import { soles, type Producto } from "@/lib/onboarding";
import { ejeY, fechaCorta, puntos, validarMonto, type Seguimiento } from "@/lib/seguimiento";
import { Aviso, Boton } from "@/components/ui/Controles";
import { Icono, type NombreIcono } from "@/components/ui/Icono";
import { EstadoError } from "@/components/ui/EstadoError";

function Kpi({ titulo, valor, icono, color = "text-indigo", nota }: { titulo: string; valor: string; icono: NombreIcono; color?: string; nota?: string }) {
  return (
    <div className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <div className="flex items-start justify-between gap-3">
        <span className="text-[17px] text-tinta-suave">{titulo}</span>
        <span className="grid h-12 w-12 place-items-center rounded-control bg-indigo-suave text-indigo"><Icono nombre={icono} tam={22} /></span>
      </div>
      <p className={`mt-3 font-titulo text-[36px] font-bold leading-tight ${color}`}>{valor}</p>
      {nota && <p className="mt-1 text-[13px] text-tinta-suave">{nota}</p>}
    </div>
  );
}

function Grafico({ s }: { s: Seguimiento }) {
  const W = 680, H = 300;
  const { tope, marcas } = ejeY(Math.max(s.pedidos_meta, ...s.serie.map((x) => x.real ?? 0)));
  const meta = puntos(s.serie.map((x) => x.meta), W, H, tope);
  const real = puntos(s.serie.map((x) => x.real), W, H, tope);
  const linea = (p: [number, number][]) => p.map(([x, y]) => `${x},${y}`).join(" ");
  return (
    <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <div className="flex justify-end gap-5 text-[15px]">
        <span className="flex items-center gap-2 text-indigo"><span className="h-0.5 w-5 bg-indigo" />Real</span>
        <span className="flex items-center gap-2 text-tinta-suave"><span className="w-5 border-t-2 border-dashed border-tinta-suave" />Meta</span>
      </div>
      <svg viewBox={`-50 -10 ${W + 60} ${H + 50}`} className="mt-2 w-full" role="img"
        aria-label={`Pedidos reales contra meta por semana: ${s.serie.map((x) => `semana ${x.semana} ${x.real ?? "sin datos"} de ${x.meta}`).join(", ")}`}>
        {marcas.map((v) => {
          const y = H - (v / tope) * H;
          return (
            <g key={v}>
              <line x1={0} x2={W} y1={y} y2={y} stroke="#E4E2DA" />
              <text x={-14} y={y + 5} textAnchor="end" fontSize="15" fill="#5E5C6E">{v}</text>
            </g>
          );
        })}
        <polyline points={linea(meta)} fill="none" stroke="#9A98A8" strokeWidth="3" strokeDasharray="9 8" />
        {real.length > 1 && <polyline points={linea(real)} fill="none" stroke="#2D2A6E" strokeWidth="3.5" />}
        {real.map(([x, y], i) => <circle key={i} cx={x} cy={y} r="6.5" fill="#2D2A6E" />)}
        {s.serie.map((x, i) => (
          <text key={x.semana} x={meta[i][0]} y={H + 38} textAnchor="middle" fontSize="16" fill="#5E5C6E">Semana {x.semana}</text>
        ))}
      </svg>
    </section>
  );
}

function Registrar({ s, productos, alGuardar }: { s: Seguimiento; productos: Producto[]; alGuardar: (s: Seguimiento) => void }) {
  const hoy = new Date(Date.now() - 5 * 3600 * 1000).toISOString().slice(0, 10);   // fecha de Lima
  const [producto, setProducto] = useState("");
  const [monto, setMonto] = useState("");
  const [fecha, setFecha] = useState(hoy);
  const [errores, setErrores] = useState<Record<string, string | undefined>>({});
  const [ok, setOk] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setOk(null);
    const err = validarMonto(monto);
    if (err) return setErrores({ monto: err });
    setEnviando(true);
    try {
      const r = await api<Seguimiento>("/negocio/ventas", { method: "POST",
        json: { monto: monto.trim().replace(",", "."), producto_id: producto || null, fecha: fecha === hoy ? null : fecha } });
      alGuardar(r);
      setOk(`Venta de ${soles(Number(monto.replace(",", ".")))} registrada.`);
      setMonto("");
      setErrores({});
    } catch (x) {
      const a = x as ErrorApi;
      setErrores({ monto: a.delCampo("monto"), producto: a.delCampo("producto_id"), fecha: a.delCampo("fecha"),
        general: a.problema?.errores?.length ? undefined : a.message });
    }
    setEnviando(false);
  }
  return (
    <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <h3 className="text-[26px] font-bold">Registrar venta</h3>
      <form onSubmit={guardar} className="mt-5 space-y-4" noValidate>
        <div className="space-y-1.5">
          <label htmlFor="producto" className="block text-[15px] font-semibold">Producto</label>
          <select id="producto" value={producto} onChange={(e) => setProducto(e.target.value)}
            className="h-12 w-full rounded-control border border-arena bg-white px-4 text-[15px] outline-none focus:border-indigo">
            <option value="">Sin especificar</option>
            {productos.map((p) => <option key={p.id} value={p.id}>{p.nombre} · {soles(p.precio)}</option>)}
          </select>
          {errores.producto && <p role="alert" className="text-[13px] text-rojo">{errores.producto}</p>}
        </div>
        <div className="space-y-1.5">
          <label htmlFor="monto" className="block text-[15px] font-semibold">Monto</label>
          <div className={`flex h-12 items-center rounded-control border bg-white px-4 focus-within:border-indigo ${errores.monto ? "border-rojo" : "border-arena"}`}>
            <span className="mr-2 text-tinta-suave">S/</span>
            <input id="monto" inputMode="decimal" value={monto} onChange={(e) => setMonto(e.target.value)} aria-invalid={!!errores.monto}
              aria-describedby={errores.monto ? "monto-error" : undefined} className="h-full w-full bg-transparent text-[15px] outline-none" />
          </div>
          {errores.monto && <p id="monto-error" role="alert" className="text-[13px] text-rojo">{errores.monto}</p>}
        </div>
        <div className="space-y-1.5">
          <label htmlFor="fecha" className="block text-[15px] font-semibold">Fecha</label>
          <input id="fecha" type="date" value={fecha} min={s.inicio} max={hoy} onChange={(e) => setFecha(e.target.value)}
            className="h-12 w-full rounded-control border border-arena bg-white px-4 text-[15px] outline-none focus:border-indigo" />
          {errores.fecha && <p role="alert" className="text-[13px] text-rojo">{errores.fecha}</p>}
        </div>
        {errores.general && <Aviso>{errores.general}</Aviso>}
        {ok && <Aviso tipo="exito">{ok}</Aviso>}
        <Boton variante="indigo" ancho type="submit" disabled={enviando}>{enviando ? "Guardando…" : "Guardar"}</Boton>
      </form>
    </section>
  );
}

function Vista({ s, productos, cambiar }: { s: Seguimiento; productos: Producto[]; cambiar: (s: Seguimiento) => void }) {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-[32px] font-bold sm:text-[40px]">Seguimiento de resultados</h2>
        <p className="mt-1 text-[15px] text-tinta-suave">
          {s.terminado ? "Tu plan de 4 semanas terminó" : `Semana ${s.semana_actual} de 4`} · del {fechaCorta(s.inicio)} al {fechaCorta(s.fin)} ·
          vas al {String(s.avance_pct).replace(".", ",")}% de tu meta
        </p>
      </div>
      <div className="grid gap-6 md:grid-cols-3">
        <Kpi titulo="Pedidos" valor={`${s.pedidos} / ${s.pedidos_meta}`} icono="caja" />
        <Kpi titulo="Ventas" valor={soles(s.ventas_total)} icono="grafico" color="text-menta-texto" />
        <Kpi titulo="Inversión a la fecha" valor={`${soles(s.inversion_usada)} / ${soles(s.inversion_total)}`} icono="billetera"
          nota="Según tu cronograma hasta esta semana" />
      </div>
      <div className="grid gap-6 xl:grid-cols-[1.6fr_1fr]">
        <Grafico s={s} />
        <Registrar s={s} productos={productos} alGuardar={cambiar} />
      </div>
      {s.sugerencia && (
        <div role="status" className="flex flex-wrap items-center gap-3 rounded-tarjeta bg-menta-fondo px-6 py-5 text-[18px] text-menta-texto">
          <Icono nombre="chispa" tam={24} />
          <span className="mr-auto">{s.sugerencia}</span>
          <Link href="/plan?ajustar=1" className="inline-flex h-11 items-center rounded-control bg-white px-5 text-[15px] font-semibold text-indigo hover:bg-indigo-suave">
            Ajustar mi plan
          </Link>
        </div>
      )}
      {s.recientes.length > 0 && (
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <h3 className="text-[20px] font-bold">Últimas ventas</h3>
          <ul className="mt-3 divide-y divide-arena">
            {s.recientes.map((v) => (
              <li key={v.id} className="flex justify-between py-3 text-[15px]">
                <span>{v.producto ?? "Venta"} <span className="text-tinta-suave">· {fechaCorta(v.fecha)}</span></span>
                <strong>{soles(v.monto)}</strong>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

function Contenido() {
  const [s, setS] = useState<Seguimiento | null | "sin">(null);
  const [productos, setProductos] = useState<Producto[]>([]);
  const [error, setError] = useState<ErrorApi | null>(null);
  useEffect(() => {
    api<Seguimiento>("/negocio/seguimiento").then(setS)
      .catch((e: ErrorApi) => (e?.status === 404 ? setS("sin") : setError(e)));
    api<Producto[]>("/negocio/productos").then(setProductos).catch(() => undefined);
  }, []);
  if (error) return <EstadoError error={error} />;
  if (s === null) return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  if (s === "sin") {
    return (
      <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-16 text-center shadow-tarjeta">
        <span className="grid h-16 w-16 place-items-center rounded-full bg-indigo-suave text-indigo"><Icono nombre="barras" tam={30} /></span>
        <h3 className="mt-5 text-2xl font-bold">Aprueba tu plan para medir tus resultados</h3>
        <p className="mt-2 max-w-md text-tinta-suave">Cuando apruebes tu plan, aquí registrarás tus ventas y verás tu avance contra la meta.</p>
        <Link href="/plan" className="mt-6 inline-flex h-12 items-center rounded-control bg-terracota px-8 font-semibold text-white">Ir a mi plan</Link>
      </section>
    );
  }
  return <Vista s={s} productos={productos} cambiar={setS} />;
}

export default function Pagina() {
  return <AppShell titulo="Métricas" rol="emprendedor"><Contenido /></AppShell>;
}
