"use client";

// HU-023: anuncios patrocinados de la zona, siempre con la etiqueta «Patrocinado» (RN-05).
// Registra una impresión al mostrarse y un clic al pulsar «Ver aliado». Sin anuncios no deja un hueco vacío.
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Icono } from "@/components/ui/Icono";
import { api } from "@/lib/api";
import { ETIQUETA, iconoCategoria, nombreCategoria, type Patrocinado } from "@/lib/marketplace";

export function TarjetaPatrocinada({ titulo, aliado, categoria, alVer }:
  { titulo: string; aliado: string; categoria: string; alVer?: () => void }) {
  return (
    <article className="flex items-center gap-5 rounded-tarjeta border border-terracota/70 bg-white p-6 shadow-tarjeta">
      <span className="grid h-12 w-12 shrink-0 place-items-center rounded-control bg-indigo-suave text-terracota">
        <Icono nombre={iconoCategoria(categoria)} tam={22} />
      </span>
      <div className="mr-auto min-w-0">
        <span className="rounded-full bg-indigo-suave px-3 py-1 text-[13px] text-tinta-suave">{ETIQUETA}</span>
        <h3 className="mt-2 truncate text-[22px] font-bold">{aliado}</h3>
        <p className="text-terracota">{titulo} · <span className="text-tinta-suave">{nombreCategoria(categoria)}</span></p>
      </div>
      {alVer && (
        <button onClick={alVer} className="h-11 shrink-0 rounded-control border-[1.5px] border-indigo px-5 font-semibold text-indigo hover:bg-indigo-suave">
          Ver aliado
        </button>
      )}
    </article>
  );
}

export function Patrocinados({ alElegir }: { alElegir?: (aliadoId: string) => void }) {
  const router = useRouter();
  const [lista, setLista] = useState<Patrocinado[]>([]);
  const vistos = useRef(new Set<string>());

  useEffect(() => { api<Patrocinado[]>("/anuncios/patrocinados").then(setLista).catch(() => setLista([])); }, []);
  useEffect(() => {
    for (const p of lista) {
      if (vistos.current.has(p.anuncio_id)) continue;
      vistos.current.add(p.anuncio_id);
      api(`/anuncios/${p.anuncio_id}/interacciones`, { method: "POST", json: { tipo: "impresion" } }).catch(() => undefined);
    }
  }, [lista]);

  if (!lista.length) return null;   // QA-023-3: sin anuncios no hay espacio vacío
  async function ver(p: Patrocinado) {
    await api(`/anuncios/${p.anuncio_id}/interacciones`, { method: "POST", json: { tipo: "clic" } }).catch(() => undefined);
    if (alElegir) alElegir(p.aliado.id);
    else router.push(`/aliados?aliado=${p.aliado.id}`);
  }
  return (
    <div className="grid gap-4 xl:grid-cols-2" aria-label="Anuncios patrocinados">
      {lista.map((p) => (
        <TarjetaPatrocinada key={p.anuncio_id} titulo={p.titulo} aliado={p.aliado.nombre_comercial} categoria={p.aliado.categoria}
          alVer={() => ver(p)} />
      ))}
    </div>
  );
}
