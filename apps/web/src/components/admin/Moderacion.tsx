"use client";

// HU-024: aprobar o rechazar anuncios (el rechazo exige motivo) y activar o desactivar usuarios
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Aviso, Boton } from "@/components/ui/Controles";
import { AreaTexto, Etiqueta, Modal } from "@/components/ui/Modal";
import { api, ErrorApi } from "@/lib/api";
import { nombreCategoria, type Anuncio } from "@/lib/marketplace";

export type UsuarioAdmin = { id: string; nombre: string; rol: "emprendedor" | "aliado" | "admin"; estado: "activo" | "bloqueado" };
const ROL: Record<UsuarioAdmin["rol"], string> = { emprendedor: "Emprendedor", aliado: "Aliado", admin: "Admin" };

export function AnunciosPorAprobar({ limite }: { limite?: number }) {
  const [lista, setLista] = useState<Anuncio[] | null>(null);
  const [rechazo, setRechazo] = useState<Anuncio | null>(null);
  const [motivo, setMotivo] = useState("");
  const [errMotivo, setErrMotivo] = useState<string>();
  const [aviso, setAviso] = useState<{ t: "exito" | "error"; m: string }>();
  const cargar = useCallback(() => api<Anuncio[]>("/admin/anuncios?estado=en_revision").then(setLista).catch(() => setLista([])), []);
  useEffect(() => { cargar(); }, [cargar]);

  async function aprobar(x: Anuncio) {
    try { await api(`/admin/anuncios/${x.id}/aprobar`, { method: "POST" }); setAviso({ t: "exito", m: `«${x.titulo}» aprobado: ya se muestra.` }); cargar(); }
    catch (e) { setAviso({ t: "error", m: (e as Error).message }); }
  }
  async function rechazar(e: FormEvent) {
    e.preventDefault();
    if (!motivo.trim()) { setErrMotivo("Escribe el motivo del rechazo"); return; }   // HU-024 esc. 2
    try {
      await api(`/admin/anuncios/${rechazo!.id}/rechazar`, { method: "POST", json: { motivo } });
      setAviso({ t: "exito", m: `«${rechazo!.titulo}» rechazado. El aliado verá el motivo.` });
      setRechazo(null); setMotivo(""); cargar();
    } catch (x) { setErrMotivo((x as ErrorApi).delCampo("motivo") ?? (x as Error).message); }
  }

  if (!lista) return <p className="text-tinta-suave">Cargando…</p>;
  const filas = limite ? lista.slice(0, limite) : lista;
  return (
    <div className="space-y-3">
      {aviso && <Aviso tipo={aviso.t}>{aviso.m}</Aviso>}
      {!filas.length ? <p className="py-6 text-center text-tinta-suave">No hay anuncios por aprobar.</p> : (
        <ul className="divide-y divide-arena">
          {filas.map((x) => (
            <li key={x.id} className="flex flex-wrap items-center gap-3 py-4">
              <span className="mr-auto"><strong className="block text-[16px]">{x.titulo}</strong>
                <span className="text-[13px] text-tinta-suave">{x.aliado} · {nombreCategoria(x.categoria)} · {x.distrito} · {x.semanas * 7} días · S/ {x.presupuesto}</span></span>
              <Boton variante="indigo" className="h-11" onClick={() => aprobar(x)}>Aprobar</Boton>
              <button onClick={() => { setRechazo(x); setErrMotivo(undefined); }}
                className="h-11 rounded-control border-[1.5px] border-rojo px-5 font-semibold text-rojo hover:bg-rojo/5">Rechazar</button>
            </li>
          ))}
        </ul>
      )}
      {rechazo && (
        <Modal titulo={`Rechazar «${rechazo.titulo}»`} alCerrar={() => setRechazo(null)}>
          <form onSubmit={rechazar} className="space-y-5" noValidate>
            <AreaTexto etiqueta="Motivo (lo verá el aliado)" id="motivo" value={motivo} maxLength={500}
              onChange={(e) => { setMotivo(e.target.value); setErrMotivo(undefined); }} error={errMotivo} />
            <div className="flex justify-end gap-3"><Boton type="button" variante="secundario" onClick={() => setRechazo(null)}>Cancelar</Boton>
              <Boton type="submit">Confirmar rechazo</Boton></div>
          </form>
        </Modal>
      )}
    </div>
  );
}

export function Usuarios({ limite = 20, conFiltro = false }: { limite?: number; conFiltro?: boolean }) {
  const [rol, setRol] = useState("");
  const [lista, setLista] = useState<UsuarioAdmin[] | null>(null);
  const [aviso, setAviso] = useState<string>();
  const cargar = useCallback(() => api<UsuarioAdmin[]>(`/admin/usuarios?limite=${limite}${rol ? `&rol=${rol}` : ""}`).then(setLista).catch(() => setLista([])), [limite, rol]);
  useEffect(() => { cargar(); }, [cargar]);

  async function cambiar(u: UsuarioAdmin) {
    const estado = u.estado === "activo" ? "bloqueado" : "activo";
    try { await api(`/admin/usuarios/${u.id}`, { method: "PATCH", json: { estado } }); cargar(); }
    catch (e) { setAviso((e as Error).message); }
  }
  return (
    <div className="space-y-3">
      {conFiltro && (
        <div className="flex gap-2">{([["", "Todos"], ["emprendedor", "Emprendedores"], ["aliado", "Aliados"]] as const).map(([k, t]) => (
          <button key={k} onClick={() => setRol(k)} aria-pressed={rol === k}
            className={`h-10 rounded-full px-4 ${rol === k ? "bg-indigo text-white" : "bg-indigo-suave text-tinta-suave"}`}>{t}</button>))}</div>
      )}
      {aviso && <Aviso>{aviso}</Aviso>}
      {!lista ? <p className="text-tinta-suave">Cargando…</p> : (
        <ul className="divide-y divide-arena">
          {lista.map((u) => (
            <li key={u.id} className="flex flex-wrap items-center gap-3 py-4">
              <span className={`mr-auto text-[16px] ${u.estado === "bloqueado" ? "text-tinta-suave line-through" : ""}`}>{u.nombre}</span>
              <Etiqueta texto={ROL[u.rol]} clase="bg-indigo-suave text-tinta-suave" />
              {u.rol !== "admin" && (
                <button onClick={() => cambiar(u)} className={`h-10 rounded-control border-[1.5px] px-4 text-[14px] font-semibold
                  ${u.estado === "activo" ? "border-rojo text-rojo hover:bg-rojo/5" : "border-menta text-menta-texto hover:bg-menta-fondo"}`}>
                  {u.estado === "activo" ? "Desactivar" : "Activar"}</button>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
