"use client";

// 23_configuracion · HU-027: editar perfil y negocio (sugiere regenerar el plan) y eliminar la cuenta
import { useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { AppShell, useCambiarUsuario, useUsuario } from "@/components/app/AppShell";
import { Aviso, Boton, Campo } from "@/components/ui/Controles";
import { EstadoError } from "@/components/ui/EstadoError";
import { Modal } from "@/components/ui/Modal";
import { api, ErrorApi, type Usuario } from "@/lib/api";
import { cambiosNegocio, confirmacionValida, formDesdeNegocio, validarNegocio, validarNombre, type FormNegocio } from "@/lib/configuracion";
import { mensajeError } from "@/lib/errores";
import { DISTRITOS, leerMonto, type ErroresCampo, type Negocio } from "@/lib/onboarding";

const SELECT = "h-12 w-full rounded-control border bg-white px-4 text-[15px] outline-none focus:border-indigo";
type Pestana = "perfil" | "negocio" | "privacidad";

function Contenido() {
  const u = useUsuario();
  const [pestana, setPestana] = useState<Pestana>("perfil");
  const pestanas: [Pestana, string][] = [
    ["perfil", "Perfil"], ...(u.rol === "emprendedor" ? [["negocio", "Mi negocio"] as [Pestana, string]] : []), ["privacidad", "Privacidad"],
  ];
  return (
    <div className="mx-auto max-w-[760px]">
      <div role="tablist" aria-label="Secciones de configuración" className="flex gap-2 border-b border-arena">
        {pestanas.map(([id, texto]) => (
          <button key={id} role="tab" id={`tab-${id}`} aria-selected={pestana === id} aria-controls={`panel-${id}`}
            onClick={() => setPestana(id)}
            className={`-mb-px h-12 border-b-2 px-4 text-[15px] font-medium transition
              ${pestana === id ? "border-terracota text-tinta" : "border-transparent text-tinta-suave hover:text-tinta"}`}>
            {texto}
          </button>
        ))}
      </div>
      <section role="tabpanel" id={`panel-${pestana}`} aria-labelledby={`tab-${pestana}`}
        className="mt-6 rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta md:p-8">
        {pestana === "perfil" && <Perfil />}
        {pestana === "negocio" && <MiNegocio />}
        {pestana === "privacidad" && <Privacidad />}
      </section>
    </div>
  );
}

function Perfil() {
  const u = useUsuario();
  const cambiar = useCambiarUsuario();
  const [nombre, setNombre] = useState(u.nombre);
  const [error, setError] = useState<string>();
  const [ok, setOk] = useState(false);
  const [enviando, setEnviando] = useState(false);

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setOk(false);
    const v = validarNombre(nombre);
    if (v) return setError(v);
    setEnviando(true);
    try {
      const nuevo = await api<Usuario>("/cuenta", { method: "PATCH", json: { nombre: nombre.trim() } });
      cambiar(nuevo);
      setError(undefined);
      setOk(true);
    } catch (x) {
      const ea = x as ErrorApi;
      setError(ea.delCampo?.("nombre") ?? mensajeError(ea));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={guardar} noValidate className="space-y-5">
      <h2 className="text-[20px] font-bold">Tu perfil</h2>
      {ok && <Aviso tipo="exito">Guardamos tu nombre.</Aviso>}
      <Campo id="nombre" etiqueta="Nombre" value={nombre} onChange={(e) => setNombre(e.target.value)} error={error} autoComplete="name" />
      <Campo id="email" etiqueta="Correo" value={u.email} readOnly disabled
        ayuda={<p className="text-[13px] text-tinta-suave">El correo no se puede cambiar en esta versión.</p>} />
      <Boton type="submit" disabled={enviando || nombre.trim() === u.nombre}>{enviando ? "Guardando…" : "Guardar cambios"}</Boton>
    </form>
  );
}

function MiNegocio() {
  const router = useRouter();
  const [negocio, setNegocio] = useState<Negocio | null>(null);
  const [errCarga, setErrCarga] = useState<ErrorApi>();
  const [f, setF] = useState<FormNegocio>({ nombre: "", distrito: "", capital: "" });
  const [err, setErr] = useState<ErroresCampo>({});
  const [general, setGeneral] = useState<string>();
  const [sugerir, setSugerir] = useState(false);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    api<Negocio>("/negocio").then((n) => { setNegocio(n); setF(formDesdeNegocio(n)); }).catch(setErrCarga);
  }, []);

  if (errCarga) return <EstadoError error={errCarga} />;
  if (!negocio) return <p className="text-tinta-suave" aria-busy="true">Cargando…</p>;
  if (!negocio.onboarding_completado) {
    return (
      <div className="space-y-4">
        <h2 className="text-[20px] font-bold">Mi negocio</h2>
        <Aviso tipo="info">Primero termina de registrar tu negocio. Luego podrás editarlo aquí.</Aviso>
        <Boton onClick={() => router.push("/onboarding")}>Continuar registro</Boton>
      </div>
    );
  }
  const n = negocio;

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setGeneral(undefined);
    const v = validarNegocio(f, n.finanzas?.presupuesto_mensual ?? 0);
    setErr(v);
    if (Object.keys(v).length) return;
    const { perfil, finanzas } = cambiosNegocio(n, f);
    if (!perfil && !finanzas) return setGeneral("No hay cambios por guardar.");
    setEnviando(true);
    try {
      let nuevo = n;
      if (perfil) {
        nuevo = await api<Negocio>("/negocio", { method: "PUT",
          json: { nombre: f.nombre.trim(), distrito: f.distrito, antiguedad: n.antiguedad, canales: n.canales } });
      }
      if (finanzas && n.finanzas) {
        const fin = await api<Negocio["finanzas"]>("/negocio/finanzas", { method: "PUT",
          json: { capital: leerMonto(f.capital), presupuesto_mensual: n.finanzas.presupuesto_mensual, objetivo: n.finanzas.objetivo } });
        nuevo = { ...nuevo, finanzas: fin };
      }
      setNegocio(nuevo);
      setF(formDesdeNegocio(nuevo));
      setSugerir(true); // HU-027 esc. 1
    } catch (x) {
      const ea = x as ErrorApi;
      setErr({ nombre: ea.delCampo?.("nombre"), distrito: ea.delCampo?.("distrito"), capital: ea.delCampo?.("capital") });
      setGeneral(mensajeError(ea));
    } finally {
      setEnviando(false);
    }
  }

  async function regenerar() {
    setEnviando(true);
    try {
      await api("/negocio/reanalizar", { method: "POST" });
      router.push("/analisis");
    } catch (x) {
      setGeneral(mensajeError(x as ErrorApi));
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={guardar} noValidate className="space-y-5">
      <h2 className="text-[20px] font-bold">Mi negocio</h2>
      {sugerir && (
        <div className="rounded-control border border-indigo/30 bg-indigo-suave p-4" role="status">
          <p className="font-semibold">Guardamos los cambios.</p>
          <p className="mt-1 text-sm text-tinta-suave">Tus datos cambiaron. Se sugiere regenerar el plan para que use la información nueva.</p>
          <div className="mt-3 flex flex-wrap gap-3">
            <Boton type="button" variante="indigo" onClick={regenerar} disabled={enviando}>Regenerar análisis y plan</Boton>
            <Boton type="button" variante="secundario" onClick={() => setSugerir(false)}>Ahora no</Boton>
          </div>
        </div>
      )}
      {general && <Aviso>{general}</Aviso>}
      <Campo id="neg-nombre" etiqueta="Nombre del negocio" value={f.nombre} onChange={(e) => setF({ ...f, nombre: e.target.value })} error={err.nombre} />
      <div className="space-y-1.5">
        <label htmlFor="neg-distrito" className="block text-[13px] font-medium">Distrito</label>
        <select id="neg-distrito" value={f.distrito} onChange={(e) => setF({ ...f, distrito: e.target.value })}
          aria-invalid={!!err.distrito} className={`${SELECT} ${err.distrito ? "border-rojo" : "border-arena"}`}>
          <option value="">Elige tu distrito</option>
          {DISTRITOS.map((d) => <option key={d} value={d}>{d}</option>)}
        </select>
        {err.distrito && <p role="alert" className="text-[13px] text-rojo">{err.distrito}</p>}
      </div>
      <Campo id="neg-capital" etiqueta="Capital disponible (S/)" inputMode="decimal" value={f.capital}
        onChange={(e) => setF({ ...f, capital: e.target.value })} error={err.capital}
        ayuda={<p className="text-[13px] text-tinta-suave">Presupuesto mensual actual: S/ {n.finanzas?.presupuesto_mensual ?? 0}</p>} />
      <Boton type="submit" disabled={enviando}>{enviando ? "Guardando…" : "Guardar cambios"}</Boton>
    </form>
  );
}

function Privacidad() {
  const u = useUsuario();
  const router = useRouter();
  const [abierto, setAbierto] = useState(false);
  const [escrito, setEscrito] = useState("");
  const [error, setError] = useState<string>();
  const [enviando, setEnviando] = useState(false);

  async function eliminar(e: FormEvent) {
    e.preventDefault();
    if (!confirmacionValida(escrito, u.email)) return setError("El correo no coincide"); // HU-027 esc. 3
    setEnviando(true);
    try {
      await api("/cuenta", { method: "DELETE", json: { confirmacion_email: escrito.trim() } });
      router.replace("/login?motivo=eliminada");
    } catch (x) {
      const ea = x as ErrorApi;
      setError(ea.delCampo?.("confirmacion_email") ?? mensajeError(ea));
      setEnviando(false);
    }
  }

  const cerrar = () => { setAbierto(false); setEscrito(""); setError(undefined); };

  return (
    <div className="space-y-4">
      <h2 className="text-[20px] font-bold">Privacidad</h2>
      <p className="text-tinta-suave">Puedes eliminar tu cuenta cuando quieras. Se borran tu negocio, tus análisis, tus planes y tus megaprompts.
        No podrás volver a entrar con este correo.</p>
      <div className="rounded-control border border-rojo/30 bg-rojo/5 p-4">
        <p className="font-semibold text-rojo">Zona de riesgo</p>
        <p className="mt-1 text-sm">Esta acción no se puede deshacer.</p>
        <Boton type="button" className="mt-3 !bg-rojo" onClick={() => setAbierto(true)}>Eliminar cuenta</Boton>
      </div>
      {abierto && (
        <Modal titulo="¿Eliminar tu cuenta?" alCerrar={cerrar}>
          <form onSubmit={eliminar} noValidate className="space-y-5">
            <p className="text-tinta-suave">Para confirmar, escribe tu correo: <strong className="text-tinta">{u.email}</strong></p>
            <Campo id="confirmacion" etiqueta="Tu correo" type="email" value={escrito} autoComplete="off"
              onChange={(e) => { setEscrito(e.target.value); setError(undefined); }} error={error} />
            <div className="flex flex-wrap justify-end gap-3">
              <Boton type="button" variante="secundario" onClick={cerrar}>Cancelar</Boton>
              <Boton type="submit" className="!bg-rojo" disabled={enviando || !escrito.trim()}>
                {enviando ? "Eliminando…" : "Eliminar definitivamente"}
              </Boton>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}

export default function PaginaConfiguracion() {
  return <AppShell titulo="Configuración"><Contenido /></AppShell>;
}
