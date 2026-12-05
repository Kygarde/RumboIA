"use client";

// HU-021: el aliado responde con precio y fecha, y cierra el trabajo aceptado con su monto (comisión RN-01).
import { useState, type FormEvent } from "react";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { AreaTexto, Etiqueta, Modal } from "@/components/ui/Modal";
import { api, ErrorApi } from "@/lib/api";
import { COMISION_PCT, comision, ESTADO_SOLICITUD, fechaCorta, hoyLima, type Cierre, type Solicitud } from "@/lib/marketplace";

const soles = (x: number) => `S/ ${x.toLocaleString("es-PE", { minimumFractionDigits: 0, maximumFractionDigits: 2 })}`;

function Responder({ s, alCerrar, alListo }: { s: Solicitud; alCerrar: () => void; alListo: () => void }) {
  const [precio, setPrecio] = useState(s.respuesta ? String(s.respuesta.precio) : s.presupuesto ? String(s.presupuesto) : "");
  const [fecha, setFecha] = useState(s.respuesta?.fecha_propuesta ?? s.fecha_deseada ?? "");
  const [mensaje, setMensaje] = useState(s.respuesta?.mensaje ?? "");
  const [err, setErr] = useState<ErrorApi | null>(null);
  async function enviar(e: FormEvent) {
    e.preventDefault();
    try {
      await api(`/solicitudes/${s.id}/respuesta`, { method: "POST", json: { precio: Number(precio), fecha_propuesta: fecha || null, mensaje: mensaje || null } });
      alListo();
    } catch (x) { setErr(x as ErrorApi); }
  }
  return (
    <Modal titulo={`Responder a ${s.cliente}`} alCerrar={alCerrar}>
      <p className="mb-5 rounded-control bg-crema p-3 text-[14px]">«{s.detalle}»{s.presupuesto !== null && ` · presupuesto ${soles(s.presupuesto)}`}</p>
      <form onSubmit={enviar} className="space-y-5">
        <Campo etiqueta="Tu precio (S/)" id="precio" type="number" min={0} step="0.01" required value={precio}
          onChange={(e) => setPrecio(e.target.value)} error={err?.delCampo("precio")} />
        <Campo etiqueta="Fecha propuesta" id="fecha" type="date" min={hoyLima()} value={fecha} onChange={(e) => setFecha(e.target.value)} />
        <AreaTexto etiqueta="Mensaje (opcional)" id="mensaje" value={mensaje} maxLength={1000} onChange={(e) => setMensaje(e.target.value)} />
        {err && !err.problema.errores && <Aviso>{err.message}</Aviso>}
        <div className="flex justify-end gap-3"><Boton type="button" variante="secundario" onClick={alCerrar}>Cancelar</Boton><Boton type="submit">Enviar respuesta</Boton></div>
      </form>
    </Modal>
  );
}

function Cerrar({ s, alCerrar, alListo }: { s: Solicitud; alCerrar: () => void; alListo: (c: Cierre) => void }) {
  const [monto, setMonto] = useState(s.respuesta ? String(s.respuesta.precio) : "");
  const [err, setErr] = useState<ErrorApi | null>(null);
  const m = Number(monto);
  async function enviar(e: FormEvent) {
    e.preventDefault();
    try { alListo(await api<Cierre>(`/solicitudes/${s.id}/cerrar`, { method: "POST", json: { monto: m } })); }
    catch (x) { setErr(x as ErrorApi); }
  }
  return (
    <Modal titulo="Marcar trabajo como cerrado" alCerrar={alCerrar}>
      <form onSubmit={enviar} className="space-y-5">
        <Campo etiqueta="Monto cobrado (S/)" id="monto" type="number" min={0} step="0.01" required value={monto}
          onChange={(e) => setMonto(e.target.value)} error={err?.delCampo("monto")} />
        {m > 0 && <p className="text-[14px] text-tinta-suave">Comisión Rumbo ({COMISION_PCT}%): <strong className="text-tinta">{soles(comision(m))}</strong></p>}
        {err && !err.problema.errores && <Aviso>{err.message}</Aviso>}
        <div className="flex justify-end gap-3"><Boton type="button" variante="secundario" onClick={alCerrar}>Cancelar</Boton><Boton type="submit">Cerrar trabajo</Boton></div>
      </form>
    </Modal>
  );
}

export function SolicitudesAliado({ lista, alCambiar, limite }: { lista: Solicitud[]; alCambiar: () => void; limite?: number }) {
  const [resp, setResp] = useState<Solicitud | null>(null);
  const [cierre, setCierre] = useState<Solicitud | null>(null);
  const [aviso, setAviso] = useState<string>();
  const filas = limite ? lista.slice(0, limite) : lista;
  if (!lista.length) return <p className="py-8 text-center text-tinta-suave">Aún no tienes solicitudes. Un anuncio aprobado te ayuda a aparecer.</p>;
  return (
    <>
      {aviso && <div className="mb-4"><Aviso tipo="exito">{aviso}</Aviso></div>}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-[15px]">
          <thead className="bg-crema text-[13px] text-tinta-suave">
            <tr><th className="px-4 py-3">Cliente</th><th className="px-4 py-3">Servicio</th><th className="px-4 py-3">Fecha</th><th className="px-4 py-3">Estado</th><th className="px-4 py-3" /></tr>
          </thead>
          <tbody className="divide-y divide-arena">
            {filas.map((s) => {
              const [txt, clase] = ESTADO_SOLICITUD[s.estado];
              return (
                <tr key={s.id}>
                  <td className="px-4 py-4">{s.cliente}</td>
                  <td className="max-w-[260px] truncate px-4 py-4" title={s.detalle}>{s.detalle}</td>
                  <td className="px-4 py-4">{fechaCorta(s.fecha_deseada)}</td>
                  <td className="px-4 py-4"><Etiqueta texto={txt} clase={clase} />
                    {s.monto_cerrado !== null && <span className="ml-2 text-[13px] text-tinta-suave">{soles(s.monto_cerrado)}</span>}</td>
                  <td className="px-4 py-4 text-right">
                    {(s.estado === "pendiente" || s.estado === "respondida") &&
                      <button onClick={() => setResp(s)} className="h-10 rounded-control border-[1.5px] border-indigo px-4 font-semibold text-indigo hover:bg-indigo-suave">
                        {s.estado === "pendiente" ? "Responder" : "Editar respuesta"}</button>}
                    {s.estado === "aceptada" &&
                      <button onClick={() => setCierre(s)} className="h-10 rounded-control bg-indigo px-4 font-semibold text-white">Marcar cerrado</button>}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {resp && <Responder s={resp} alCerrar={() => setResp(null)} alListo={() => { setResp(null); setAviso("Respuesta enviada. El emprendedor la verá en su panel."); alCambiar(); }} />}
      {cierre && <Cerrar s={cierre} alCerrar={() => setCierre(null)}
        alListo={(c) => { setCierre(null); setAviso(`Trabajo cerrado por ${soles(c.monto)}. Comisión Rumbo (${c.comision_pct}%): ${soles(c.comision_monto)}.`); alCambiar(); }} />}
    </>
  );
}
