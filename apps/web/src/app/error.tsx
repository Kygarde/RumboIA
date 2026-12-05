"use client";

// HU-026 esc. 2: cualquier error inesperado de una pantalla muestra la 25, sin trazas (el detalle queda en la consola del navegador)
import { useEffect } from "react";
import { EstadoError } from "@/components/ui/EstadoError";

export default function ErrorGlobal({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => { console.error(error); }, [error]);
  return (
    <main className="grid min-h-screen place-items-center bg-crema p-6">
      <EstadoError error="Algo salió mal al mostrar esta pantalla. Tus datos están guardados." titulo="Algo salió mal" alReintentar={reset} />
    </main>
  );
}
