"use client";

// 22_panel_admin · HU-024: activar o desactivar usuarios (un aliado desactivado deja de aparecer en el marketplace)
import { AppShell } from "@/components/app/AppShell";
import { Usuarios } from "@/components/admin/Moderacion";

export default function AdminUsuarios() {
  return (
    <AppShell titulo="Usuarios" rol="admin">
      <div className="space-y-6">
        <h2 className="text-[36px] font-bold">Usuarios</h2>
        <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta"><Usuarios limite={100} conFiltro /></section>
      </div>
    </AppShell>
  );
}
