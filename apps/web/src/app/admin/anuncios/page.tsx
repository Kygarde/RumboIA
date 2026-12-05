"use client";

// 22_panel_admin · HU-024: anuncios por aprobar
import { AppShell } from "@/components/app/AppShell";
import { AnunciosPorAprobar } from "@/components/admin/Moderacion";

export default function AdminAnuncios() {
  return (
    <AppShell titulo="Anuncios" rol="admin">
      <div className="space-y-6">
        <h2 className="text-[36px] font-bold">Anuncios por aprobar</h2>
        <section className="rounded-tarjeta border border-arena bg-white p-6 shadow-tarjeta"><AnunciosPorAprobar /></section>
      </div>
    </AppShell>
  );
}
