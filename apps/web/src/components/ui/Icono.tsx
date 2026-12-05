// Íconos de línea estilo Lucide (trazo 1.6, esquinas redondeadas) — guía de estilo v1
const P: Record<string, string> = {
  inicio: "M3 10.5 12 3l9 7.5M5 9.5V20h14V9.5M10 20v-6h4v6",
  radar: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM12 12l6-6",
  grafico: "M3 3v18h18M7 15l4-5 3 3 5-6",
  rejilla: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  documento: "M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM14 3v6h6M8 13h8M8 17h6",
  billetera: "M3 5h18v14H3zM3 10h18",
  etiqueta: "M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z",
  usuarios: "M9 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21v-1a6 6 0 0 1 12 0v1M16 3.5a4 4 0 0 1 0 8M22 21v-1a6 6 0 0 0-4-5.6",
  barras: "M4 20V10M10 20V4M16 20v-7M21 20H3",
  ajustes: "M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1",
  buscar: "M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-3.5-3.5",
  campana: "M6 8a6 6 0 1 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.9 1.9 0 0 0 3.4 0",
  candado: "M4 11h16v10H4zM8 11V7a4 4 0 0 1 8 0v4",
  alerta: "M12 9v4M12 17h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z",
  check: "m5 12 5 5 9-10",
  salir: "M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9",
  descarga: "M12 3v12M7 10l5 5 5-5M4 21h16",
  tienda: "M3 9l1-5h16l1 5M4 9v11h16V9M9 20v-6h6v6",
  info: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 16v-5M12 8h.01",
  mas: "M12 5v14M5 12h14",
  lapiz: "M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4",
  basura: "M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3",
  pin: "M12 21s7-7.2 7-12a7 7 0 0 0-14 0c0 4.8 7 12 7 12zM12 11.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
  tendencia: "M3 17l6-6 4 4 8-8M15 7h6v6",
  chispa: "M12 3c.6 4.6 2.4 6.4 7 7-4.6.6-6.4 2.4-7 7-.6-4.6-2.4-6.4-7-7 4.6-.6 6.4-2.4 7-7z",
  caja: "M4 4h16v16H4zM4 9h16M9 4v5",
  camion: "M2 6h12v10H2zM14 10h4l3 3v3h-7M6.5 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM17.5 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z",
  subir: "M12 15V3M7 8l5-5 5 5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4",
  cerrar: "M6 6l12 12M18 6 6 18",
  reloj: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2",
  refrescar: "M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7",
  camara: "M4 8h3l2-3h6l2 3h3v12H4zM12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8z",
};

export type NombreIcono = keyof typeof P;

export function Icono({ nombre, tam = 20, className = "" }: { nombre: NombreIcono; tam?: number; className?: string }) {
  return (
    <svg width={tam} height={tam} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.6}
      strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden="true">
      <path d={P[nombre]} />
    </svg>
  );
}

export function Logo({ claro = false }: { claro?: boolean }) {
  return (
    <span className={`flex items-center gap-2.5 font-titulo text-[26px] font-bold tracking-tight ${claro ? "text-white" : "text-indigo"}`}>
      <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#E0562A" strokeWidth={2} aria-hidden="true">
        <circle cx="12" cy="12" r="10" />
        <path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z" />
      </svg>
      Rumbo
    </span>
  );
}
