"use client";

// 09_dashboard_emprendedor (estructura) + 24_estado_vacio_sin_plan · el contenido del plan llega en las Iteraciones 3A–3C
import { AppShell, useUsuario } from "@/components/app/AppShell";

function Contenido() {
  const u = useUsuario();
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold">Hola, {u.nombre}</h2>
        <p className="mt-1 text-tinta-suave">Aquí verás tu plan de marketing.</p>
      </div>
      <section className="grid place-items-center rounded-tarjeta border border-arena bg-white px-6 py-16 text-center shadow-tarjeta">
        <svg width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="#2D2A6E" strokeWidth={0.8} aria-hidden="true">
          <circle cx="12" cy="12" r="10" /><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z" stroke="#C2410C" />
        </svg>
        <h3 className="mt-4 text-2xl font-bold">Aún no tienes un plan</h3>
        <p className="mt-2 max-w-md text-tinta-suave">Completa 4 pasos y en minutos tendrás tu plan estratégico.</p>
        <button disabled className="mt-6 h-12 rounded-control bg-terracota px-8 font-semibold text-white opacity-50"
          title="El onboarding se habilita en la Iteración 3A">Empezar ahora</button>
        <p className="mt-3 text-sm text-tinta-suave">Llevas 0 de 4 pasos · el onboarding se habilita en la Iteración 3A</p>
      </section>
    </div>
  );
}

export default function Inicio() {
  return <AppShell titulo="Inicio" rol="emprendedor"><Contenido /></AppShell>;
}
