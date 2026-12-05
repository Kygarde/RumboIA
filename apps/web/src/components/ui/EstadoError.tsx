"use client";

// 25_estado_error · HU-026 esc. 2: error controlado con código y «Reintentar», sin detalles técnicos internos.
import { useRouter } from "next/navigation";
import { Boton } from "@/components/ui/Controles";
import { MapaBrujula } from "@/components/analisis/Ilustracion";
import { ErrorApi } from "@/lib/api";
import { codigoError, mensajeError } from "@/lib/errores";

export function EstadoError({ error, titulo = "No pudimos cargar esta sección", alReintentar }:
  { error: ErrorApi | string; titulo?: string; alReintentar?: () => void }) {
  const router = useRouter();
  const codigo = codigoError(error);
  return (
    <section className="grid place-items-center px-6 py-14 text-center" role="alert">
      <MapaBrujula error tam={260} />
      <h2 className="mt-8 text-[28px] font-bold sm:text-[34px]">{titulo}</h2>
      <p className="mt-3 max-w-lg text-[17px] text-tinta-suave">{mensajeError(error)}</p>
      <div className="mt-6 flex flex-wrap justify-center gap-4">
        <Boton onClick={alReintentar ?? (() => window.location.reload())}>Reintentar</Boton>
        <Boton variante="secundario" onClick={() => router.push("/")}>Volver al inicio</Boton>
      </div>
      <p className="mt-6 text-[14px] text-tinta-suave">Código de error: {codigo}</p>
    </section>
  );
}
