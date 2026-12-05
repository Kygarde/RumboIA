"use client";

// 21_crear_anuncio · HU-022 (crear con vista previa en vivo; RN-02 mínimo S/ 20 por semana) + mis anuncios con métricas
import { useCallback, useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { TarjetaPatrocinada } from "@/components/marketplace/Patrocinado";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { Etiqueta } from "@/components/ui/Modal";
import { api, ErrorApi } from "@/lib/api";
import { CATEGORIAS, ctr, ESTADO_ANUNCIO, erroresAnuncio, fechaCorta, MINIMO_SEMANAL, minimoAnuncio, PUBLICOS, type Anuncio, type Panel } from "@/lib/marketplace";

const SELECT = "h-12 w-full rounded-control border border-arena bg-white px-4 text-[15px] outline-none focus:border-indigo";

function Contenido() {
  const [nombre, setNombre] = useState("Tu negocio");
  const [titulo, setTitulo] = useState("");
  const [categoria, setCategoria] = useState("fotografia");
  const [publico, setPublico] = useState("Lima Norte");
  const [semanas, setSemanas] = useState(1);
  const [presupuesto, setPresupuesto] = useState("50");
  const [tocado, setTocado] = useState(false);
  const [err, setErr] = useState<ErrorApi | null>(null);
  const [ok, setOk] = useState<string>();
  const [mios, setMios] = useState<Anuncio[]>([]);

  const cargar = useCallback(() => { api<Anuncio[]>("/anuncios/mios").then(setMios).catch(() => undefined); }, []);
  useEffect(() => {
    cargar();
    api<Panel>("/aliado/panel").then((p) => setNombre(p.aliado)).catch(() => undefined);
  }, [cargar]);

  const locales = erroresAnuncio(titulo, semanas, Number(presupuesto));
  const error = (c: string) => (tocado ? locales[c] : undefined) ?? err?.delCampo(c);

  async function guardar(enviar: boolean) {
    setTocado(true); setErr(null); setOk(undefined);
    if (Object.keys(locales).length) return;   // HU-022 esc. 3: no se crea
    try {
      const x = await api<Anuncio>("/anuncios", { method: "POST", json: { titulo, categoria, distrito: publico, semanas, presupuesto: Number(presupuesto), enviar } });
      setOk(x.estado === "borrador" ? "Borrador guardado." : "Tu anuncio quedó «En revisión». Se publica cuando el admin lo apruebe.");
      setTitulo(""); setTocado(false); cargar();
    } catch (x) { setErr(x as ErrorApi); }
  }
  async function enviarBorrador(id: string) {
    try { await api(`/anuncios/${id}/enviar`, { method: "POST" }); cargar(); } catch (x) { setErr(x as ErrorApi); }
  }

  return (
    <div className="space-y-6">
      <h2 className="text-[36px] font-bold">Crear anuncio</h2>
      {ok && <Aviso tipo="exito">{ok}</Aviso>}
      {err && !err.problema.errores && <Aviso>{err.message}</Aviso>}
      <div className="grid gap-6 xl:grid-cols-2">
        <section className="space-y-5 rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <Campo etiqueta="Título del anuncio" id="titulo" maxLength={80} value={titulo} placeholder="Ej.: Fotos de producto profesionales"
            onChange={(e) => setTitulo(e.target.value)} error={error("titulo")} />
          <div className="grid gap-5 sm:grid-cols-2">
            <div className="space-y-1.5"><label htmlFor="categoria" className="block text-[13px] font-medium">Servicio</label>
              <select id="categoria" className={SELECT} value={categoria} onChange={(e) => setCategoria(e.target.value)}>
                {CATEGORIAS.map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select></div>
            <div className="space-y-1.5"><label htmlFor="publico" className="block text-[13px] font-medium">Público</label>
              <select id="publico" className={SELECT} value={publico} onChange={(e) => setPublico(e.target.value)}>
                {PUBLICOS.map((d) => <option key={d} value={d}>Repostería · {d}</option>)}</select></div>
          </div>
          <div className="grid gap-5 sm:grid-cols-2">
            <div className="space-y-1.5"><label htmlFor="semanas" className="block text-[13px] font-medium">Duración</label>
              <select id="semanas" className={SELECT} value={semanas} onChange={(e) => setSemanas(Number(e.target.value))}>
                {[1, 2, 3, 4, 6, 8].map((n) => <option key={n} value={n}>{n * 7} días</option>)}</select>
              {error("semanas") && <p role="alert" className="text-[13px] text-rojo">{error("semanas")}</p>}</div>
            <Campo etiqueta="Presupuesto (S/)" id="presupuesto" type="number" min={0} step="0.01" value={presupuesto}
              onChange={(e) => setPresupuesto(e.target.value)} error={error("presupuesto")}
              ayuda={<p className="text-[12px] text-tinta-suave">Mínimo S/ {minimoAnuncio(semanas)} (S/ {MINIMO_SEMANAL} por semana)</p>} />
          </div>
        </section>
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <h3 className="text-[24px] font-bold">Vista previa</h3>
          <div className="mt-5 rounded-tarjeta bg-crema p-6">   {/* HU-022 esc. 2: tal como se mostrará */}
            <TarjetaPatrocinada titulo={titulo || "Título de tu anuncio"} aliado={nombre} categoria={categoria} />
          </div>
          <p className="mt-4 text-[13px] text-tinta-suave">Siempre lleva la etiqueta «Patrocinado» y nunca cambia el análisis ni el plan del emprendedor.</p>
        </section>
      </div>
      <div className="flex flex-wrap items-center justify-end gap-3">
        <p className="mr-auto text-[13px] text-tinta-suave">Demo: no hay pasarela de pago; el cobro se registra al aprobarse el anuncio.</p>
        <Boton variante="secundario" onClick={() => guardar(false)}>Guardar borrador</Boton>
        <Boton onClick={() => guardar(true)}>Pagar y publicar</Boton>
      </div>

      <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
        <h3 className="text-[20px] font-bold">Mis anuncios</h3>
        {!mios.length ? <p className="mt-3 text-tinta-suave">Aún no creaste anuncios.</p> : (
          <ul className="mt-3 divide-y divide-arena">
            {mios.map((x) => {
              const [txt, clase] = ESTADO_ANUNCIO[x.estado];
              return (
                <li key={x.id} className="flex flex-wrap items-center gap-3 py-4">
                  <span className="mr-auto"><strong className="block">{x.titulo}</strong>
                    <span className="text-[13px] text-tinta-suave">{x.distrito} · {x.semanas * 7} días · S/ {x.presupuesto}
                      {x.termina_at && ` · hasta el ${fechaCorta(x.termina_at)}`}</span>
                    {x.motivo_rechazo && <span className="block text-[13px] text-rojo">Motivo: {x.motivo_rechazo}</span>}</span>
                  <span className="text-[14px] text-tinta-suave">{x.impresiones} impr. · {x.clics} clics · CTR {ctr(x.impresiones, x.clics)}</span>
                  <Etiqueta texto={txt} clase={clase} />
                  {x.estado === "borrador" && <button onClick={() => enviarBorrador(x.id)} className="font-semibold text-indigo underline">Enviar a revisión</button>}
                </li>
              );
            })}
          </ul>
        )}
      </section>
    </div>
  );
}

export default function CrearAnuncio() {
  return <AppShell titulo="Anuncios" rol="aliado"><Contenido /></AppShell>;
}
