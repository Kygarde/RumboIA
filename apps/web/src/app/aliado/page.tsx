"use client";

// 20_panel_aliado · HU-021 (KPI, solicitudes) + aviso de la revisión de su anuncio (HU-024 esc. 1)
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { SolicitudesAliado } from "@/components/marketplace/SolicitudesAliado";
import { Aviso } from "@/components/ui/Controles";
import { Icono, type NombreIcono } from "@/components/ui/Icono";
import { api, ErrorApi } from "@/lib/api";
import { ctr, type Panel, type Solicitud } from "@/lib/marketplace";

const soles = (x: number) => `S/ ${x.toLocaleString("es-PE", { maximumFractionDigits: 2 })}`;

function Kpi({ t, v, i, color = "text-indigo" }: { t: string; v: string; i: NombreIcono; color?: string }) {
  return (
    <div className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
      <div className="flex items-start justify-between"><p className="text-[17px] text-tinta-suave">{t}</p>
        <span className="grid h-12 w-12 place-items-center rounded-control bg-indigo-suave text-indigo"><Icono nombre={i} tam={22} /></span></div>
      <p className={`mt-3 text-[38px] font-bold ${color}`}>{v}</p>
    </div>
  );
}

function Contenido() {
  const [p, setP] = useState<Panel | null>(null);
  const [sols, setSols] = useState<Solicitud[]>([]);
  const [err, setErr] = useState<ErrorApi | null>(null);
  const cargar = useCallback(() => {
    api<Panel>("/aliado/panel").then(setP).catch(setErr);
    api<Solicitud[]>("/solicitudes").then(setSols).catch(() => undefined);
  }, []);
  useEffect(() => { cargar(); }, [cargar]);

  if (err) return <Aviso tipo={err.problema?.codigo === "MKT-SIN-PERFIL" ? "info" : "error"}>
    {err.problema?.codigo === "MKT-SIN-PERFIL" ? "Estamos preparando tu perfil de aliado. Vuelve a cargar en unos segundos." : err.message}</Aviso>;
  if (!p) return <p className="text-tinta-suave">Cargando panel…</p>;
  const a = p.anuncio_activo;
  return (
    <div className="space-y-6">
      <h2 className="text-[36px] font-bold">Panel del aliado</h2>
      {p.avisos.map((t) => <Aviso key={t} tipo={t.includes("rechazado") ? "error" : "exito"}>{t}</Aviso>)}
      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        <Kpi t="Solicitudes nuevas" v={`${p.solicitudes_nuevas}`} i="documento" />
        <Kpi t="Trabajos cerrados" v={`${p.trabajos_cerrados}`} i="check" color="text-menta-texto" />
        <Kpi t="Ingresos del mes" v={soles(p.ingresos_mes)} i="billetera" color="text-menta-texto" />
        <Kpi t="Comisión Rumbo" v={soles(p.comision_mes)} i="billetera" />
      </div>
      <div className="grid gap-6 xl:grid-cols-[1.9fr_1fr]">
        <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
          <div className="mb-3 flex items-center justify-between"><h3 className="text-[20px] font-bold">Solicitudes recientes</h3>
            <Link href="/aliado/solicitudes" className="text-[15px] font-semibold text-indigo">Ver todas</Link></div>
          <SolicitudesAliado lista={sols} alCambiar={cargar} limite={5} />
        </section>
        <section className="rounded-tarjeta border border-arena bg-white p-7 shadow-tarjeta">
          <h3 className="text-[24px] font-bold">Tu anuncio</h3>
          {a ? (<>
            <p className="mt-2 text-tinta-suave">«{a.titulo}»</p>
            <p className="mt-5 text-[26px] font-bold text-indigo">{a.impresiones.toLocaleString("es-PE")} impresiones</p>
            <p className="mt-3 text-[26px] font-bold text-menta-texto">{a.clics.toLocaleString("es-PE")} clics</p>
            <p className="mt-1 text-[14px] text-tinta-suave">CTR {ctr(a.impresiones, a.clics)}</p>
          </>) : <p className="mt-4 text-tinta-suave">No tienes un anuncio activo. Aparece ante emprendedores de tu zona desde S/ 20 por semana.</p>}
          <Link href="/aliado/anuncios" className="mt-6 flex h-12 items-center justify-center rounded-control bg-terracota font-semibold text-white">Crear anuncio</Link>
        </section>
      </div>
    </div>
  );
}

export default function PanelAliado() {
  return <AppShell titulo="Panel del aliado" rol="aliado"><Contenido /></AppShell>;
}
