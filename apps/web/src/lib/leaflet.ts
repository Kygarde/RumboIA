// Leaflet + OpenStreetMap cargados en tiempo de ejecución desde unpkg con SRI (sin dependencia npm).
// Si no cargan en 8 s, la promesa falla y cada pantalla usa su alternativa sin mapa.
const LEAFLET = "https://unpkg.com/leaflet@1.9.4/dist";
const SRI_JS = "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=";
const SRI_CSS = "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type L = any;
declare global {
  interface Window { L?: L; __leaflet?: Promise<L> }
}

export function cargarLeaflet(): Promise<L> {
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

export const TILES = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png";
export const ATRIBUCION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';

export function iconoPin(Lf: L, color: string, tam = 34): L {
  return Lf.divIcon({
    className: "",
    html: `<svg width="${tam}" height="${Math.round(tam * 1.22)}" viewBox="0 0 24 30" aria-hidden="true"><path d="M12 29s9-9.2 9-16A9 9 0 0 0 3 13c0 6.8 9 16 9 16z" fill="${color}" stroke="#fff" stroke-width="1.2"/><circle cx="12" cy="12.5" r="3.4" fill="#fff"/></svg>`,
    iconSize: [tam, Math.round(tam * 1.22)],
    iconAnchor: [tam / 2, Math.round(tam * 1.2)],
  });
}
