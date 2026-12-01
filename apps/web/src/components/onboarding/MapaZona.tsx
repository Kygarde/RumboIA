"use client";

// 07_onboarding_competencia_zona · HU-008. Leaflet + OpenStreetMap cargados en tiempo de ejecución (sin dependencia npm).
// Si el mapa no carga en 8 s (sin internet, CDN caído) se avisa con onNoDisponible() → el paso usa el distrito (esc. 3).
import { useEffect, useRef } from "react";
import { CENTRO_LIMA } from "@/lib/onboarding";

const LEAFLET = "https://unpkg.com/leaflet@1.9.4/dist";
const SRI_JS = "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=";
const SRI_CSS = "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type L = any;
declare global {
  interface Window { L?: L; __leaflet?: Promise<L> }
}

function cargarLeaflet(): Promise<L> {
  if (window.L) return Promise.resolve(window.L);
  if (window.__leaflet) return window.__leaflet;
  window.__leaflet = new Promise<L>((ok, falla) => {
    const css = document.createElement("link");
    Object.assign(css, { rel: "stylesheet", href: `${LEAFLET}/leaflet.css`, integrity: SRI_CSS, crossOrigin: "" });
    document.head.appendChild(css);
    const js = document.createElement("script");
    Object.assign(js, { src: `${LEAFLET}/leaflet.js`, integrity: SRI_JS, crossOrigin: "", async: true });
    js.onload = () => (window.L ? ok(window.L) : falla(new Error("Leaflet no disponible")));
    js.onerror = () => falla(new Error("No cargó el mapa"));
    document.head.appendChild(js);
    setTimeout(() => falla(new Error("Tiempo agotado")), 8000);
  });
  window.__leaflet.catch(() => { window.__leaflet = undefined; });
  return window.__leaflet;
}

type Props = {
  punto: [number, number] | null;
  radioKm: number;
  onPunto: (p: [number, number]) => void;
  onNoDisponible: () => void;
};

export function MapaZona({ punto, radioKm, onPunto, onNoDisponible }: Props) {
  const div = useRef<HTMLDivElement>(null);
  const mapa = useRef<L>(null);
  const pin = useRef<L>(null);
  const circulo = useRef<L>(null);
  const cb = useRef({ onPunto, onNoDisponible });
  cb.current = { onPunto, onNoDisponible };

  // Crear el mapa una sola vez
  useEffect(() => {
    let vivo = true;
    cargarLeaflet()
      .then((Lf) => {
        if (!vivo || !div.current || mapa.current) return;
        const m = Lf.map(div.current, { zoomControl: true, attributionControl: true }).setView(punto ?? CENTRO_LIMA, punto ? 14 : 12);
        Lf.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
          maxZoom: 19,
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        }).addTo(m);
        m.on("click", (e: L) => cb.current.onPunto([e.latlng.lat, e.latlng.lng]));
        mapa.current = m;
        setTimeout(() => m.invalidateSize(), 50);
      })
      .catch(() => vivo && cb.current.onNoDisponible());
    return () => {
      vivo = false;
      mapa.current?.remove();
      mapa.current = pin.current = circulo.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Pin y círculo siguen al estado
  useEffect(() => {
    const Lf = window.L;
    const m = mapa.current;
    if (!Lf || !m || !punto) return;
    const icono = Lf.divIcon({
      className: "",
      html: '<svg width="36" height="44" viewBox="0 0 24 30" aria-hidden="true"><path d="M12 29s9-9.2 9-16A9 9 0 0 0 3 13c0 6.8 9 16 9 16z" fill="#C2410C"/><circle cx="12" cy="12.5" r="3.4" fill="#fff"/></svg>',
      iconSize: [36, 44],
      iconAnchor: [18, 43],
    });
    if (!pin.current) {
      pin.current = Lf.marker(punto, { draggable: true, icon: icono, title: "Tu negocio", keyboard: true }).addTo(m);
      pin.current.on("dragend", () => {
        const p = pin.current.getLatLng();
        cb.current.onPunto([p.lat, p.lng]);
      });
      circulo.current = Lf.circle(punto, { radius: radioKm * 1000, color: "#2D2A6E", weight: 2, fillColor: "#2D2A6E", fillOpacity: 0.18 }).addTo(m);
    } else {
      pin.current.setLatLng(punto);
      circulo.current.setLatLng(punto);
    }
    circulo.current.setRadius(radioKm * 1000);
    pin.current.bindTooltip(`Radio de búsqueda: ${radioKm.toString().replace(".", ",")} km`, { direction: "top", offset: [0, -40], permanent: true });
    m.fitBounds(circulo.current.getBounds(), { padding: [24, 24], maxZoom: 15 });
  }, [punto, radioKm]);

  return (
    <div ref={div} role="application" aria-label="Mapa: toca para ubicar tu negocio"
      className="h-[360px] w-full overflow-hidden rounded-tarjeta border border-arena bg-arena/40 md:h-[460px]" />
  );
}
