"use client";

// 20_panel_aliado (estructura) · las solicitudes y anuncios llegan en la Iteración 4
import { AppShell, useUsuario } from "@/components/app/AppShell";

function Contenido() {
  const u = useUsuario();
  return (
    <div className="space-y-6">
      <h2 className="text-3xl font-bold">Hola, {u.nombre}</h2>
      <div className="grid gap-4 md:grid-cols-4">
        {["Solicitudes nuevas", "Trabajos cerrados", "Ingresos del mes", "Comisión Rumbo"].map((k) => (
          <div key={k} className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta">
            <p className="text-tinta-suave">{k}</p><p className="mt-3 text-3xl font-semibold text-indigo">—</p>
          </div>
        ))}
      </div>
      <p className="text-sm text-tinta-suave">El marketplace (solicitudes, comisiones y anuncios) se habilita en la Iteración 4.</p>
    </div>
  );
}

export default function PanelAliado() {
  return <AppShell titulo="Inicio" rol="aliado"><Contenido /></AppShell>;
}
