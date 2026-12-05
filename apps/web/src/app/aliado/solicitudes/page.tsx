"use client";

// HU-021: todas las solicitudes del aliado (responder y cerrar)
import { useCallback, useEffect, useState } from "react";
import { AppShell } from "@/components/app/AppShell";
import { SolicitudesAliado } from "@/components/marketplace/SolicitudesAliado";
import { Aviso } from "@/components/ui/Controles";
import { api } from "@/lib/api";
import type { Solicitud } from "@/lib/marketplace";

function Contenido() {
  const [sols, setSols] = useState<Solicitud[] | null>(null);
  const [err, setErr] = useState<string>();
  const cargar = useCallback(() => api<Solicitud[]>("/solicitudes").then(setSols).catch((e: Error) => setErr(e.message)), []);
  useEffect(() => { cargar(); }, [cargar]);
  return (
    <div className="space-y-6">
      <h2 className="text-[36px] font-bold">Solicitudes</h2>
      {err ? <Aviso>{err}</Aviso> : !sols ? <p className="text-tinta-suave">Cargando…</p> : (
        <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta"><SolicitudesAliado lista={sols} alCambiar={cargar} /></section>
      )}
    </div>
  );
}

export default function Solicitudes() {
  return <AppShell titulo="Solicitudes" rol="aliado"><Contenido /></AppShell>;
}
