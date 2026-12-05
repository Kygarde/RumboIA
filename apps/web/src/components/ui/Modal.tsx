"use client";

import { useEffect, type ReactNode, type TextareaHTMLAttributes } from "react";
import { Icono } from "@/components/ui/Icono";

// Diálogo centrado (pantalla 18). Cierra con Esc o al hacer clic fuera.
export function Modal({ titulo, alCerrar, children, ancho = "max-w-[560px]" }:
  { titulo: string; alCerrar: () => void; children: ReactNode; ancho?: string }) {
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && alCerrar();
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, [alCerrar]);
  return (
    <div className="fixed inset-0 z-30 grid place-items-center bg-tinta/40 p-4" onClick={alCerrar}>
      <section role="dialog" aria-modal="true" aria-labelledby="titulo-modal" onClick={(e) => e.stopPropagation()}
        className={`w-full ${ancho} rounded-tarjeta bg-white p-8 shadow-tarjeta`}>
        <div className="flex items-start justify-between gap-4">
          <h2 id="titulo-modal" className="text-[24px] font-bold leading-tight">{titulo}</h2>
          <button onClick={alCerrar} aria-label="Cerrar" className="text-tinta-suave hover:text-tinta"><Icono nombre="cerrar" tam={22} /></button>
        </div>
        <div className="mt-6">{children}</div>
      </section>
    </div>
  );
}

export function AreaTexto({ etiqueta, id, error, ...p }:
  TextareaHTMLAttributes<HTMLTextAreaElement> & { etiqueta: string; id: string; error?: string }) {
  return (
    <div className="space-y-1.5">
      <label htmlFor={id} className="block text-[13px] font-medium text-tinta">{etiqueta}</label>
      <textarea id={id} rows={3} {...p} aria-invalid={!!error} aria-describedby={error ? `${id}-error` : undefined}
        className={`w-full rounded-control border bg-white px-4 py-3 text-[15px] outline-none focus:border-indigo ${error ? "border-rojo" : "border-arena"}`} />
      {error && <p id={`${id}-error`} role="alert" className="text-[13px] text-rojo">{error}</p>}
    </div>
  );
}

export function Etiqueta({ texto, clase }: { texto: string; clase: string }) {
  return <span className={`inline-block rounded-full px-3 py-1 text-[13px] font-medium ${clase}`}>{texto}</span>;
}
