"use client";

// 10_radar_competencia · HU-010: pines por nivel de amenaza alrededor del negocio
import { useEffect, useRef, useState } from "react";
import { AMENAZA, km, type Competidor } from "@/lib/analisis";
import { ATRIBUCION, TILES, cargarLeaflet, iconoPin, type L } from "@/lib/leaflet";

type Props = { centro: [number, number]; radioKm: number; competidores: Competidor[]; onElegir: (id: string) => void };

export function MapaRadar({ centro, radioKm, competidores, onElegir }: Props) {
  const div = useRef<HTMLDivElement>(null);
  const mapa = useRef<L>(null);
  const capa = useRef<L>(null);
  const [sinMapa, setSinMapa] = useState(false);
  const elegir = useRef(onElegir);
  elegir.current = onElegir;

  useEffect(() => {
    let vivo = true;
    cargarLeaflet()
      .then((Lf) => {
        if (!vivo || !div.current || mapa.current) return;
        const m = Lf.map(div.current).setView(centro, 14);
        Lf.tileLayer(TILES, { maxZoom: 19, attribution: ATRIBUCION }).addTo(m);
        const circulo = Lf.circle(centro, { radius: radioKm * 1000, color: "#2D2A6E", weight: 2, dashArray: "6 6",
          fillColor: "#2D2A6E", fillOpacity: 0.12 }).addTo(m);
        Lf.marker(centro, { icon: iconoPin(Lf, "#C2410C", 40), title: "Tu negocio", zIndexOffset: 1000 }).addTo(m)
          .bindTooltip("Tu negocio", { direction: "top", offset: [0, -44] });
        m.fitBounds(circulo.getBounds(), { padding: [20, 20] });
        capa.current = Lf.layerGroup().addTo(m);
        mapa.current = m;
        setTimeout(() => m.invalidateSize(), 50);
      })
      .catch(() => vivo && setSinMapa(true));
    return () => {
      vivo = false;
      mapa.current?.remove();
      mapa.current = capa.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [centro[0], centro[1], radioKm]);

  // Los pines se redibujan con el filtro (HU-010 esc. 2)
  useEffect(() => {
    const Lf = window.L;
    if (!Lf || !capa.current) return;
    capa.current.clearLayers();
    competidores.filter((c) => c.lat != null && c.lng != null).forEach((c) => {
      Lf.marker([c.lat, c.lng], { icon: iconoPin(Lf, AMENAZA[c.amenaza].color), title: c.nombre, keyboard: true })
        .bindTooltip(`${c.nombre} · ${km(c.distancia_km)}`, { direction: "top", offset: [0, -38] })
        .on("click", () => elegir.current(c.id))
        .addTo(capa.current);
    });
  });

  if (sinMapa) {
    return (
      <div className="grid h-[420px] place-items-center rounded-tarjeta bg-crema p-6 text-center text-tinta-suave">
        El mapa no está disponible. La lista de la derecha tiene todos los competidores.
      </div>
    );
  }
  return <div ref={div} role="application" aria-label="Mapa de competidores" className="h-[420px] w-full overflow-hidden rounded-tarjeta md:h-[540px]" />;
}
