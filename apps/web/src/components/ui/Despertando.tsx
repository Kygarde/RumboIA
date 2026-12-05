"use client";

// Iteración 6: en la nube (Render Free) los servicios duermen tras 15 min sin uso. Al abrir el login o el
// registro se despiertan todos a la vez (GET /sistema/despertar) y se avisa si tarda, en vez de esperar
// pantalla por pantalla. En local responde al instante y el aviso no llega a mostrarse.
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Aviso } from "./Controles";

export function Despertando() {
  const [estado, setEstado] = useState<"inicio" | "esperando" | "listo">("inicio");

  useEffect(() => {
    let vivo = true;
    const aviso = setTimeout(() => vivo && setEstado((e) => (e === "inicio" ? "esperando" : e)), 1500);
    api<{ listo: boolean }>("/sistema/despertar")
      .catch(() => null)
      .finally(() => { if (vivo) setEstado("listo"); clearTimeout(aviso); });
    return () => { vivo = false; clearTimeout(aviso); };
  }, []);

  if (estado !== "esperando") return null;
  return <Aviso tipo="info">Preparando Rumbo… la primera carga del día puede tardar hasta 1 minuto. Puedes ir escribiendo tus datos.</Aviso>;
}
