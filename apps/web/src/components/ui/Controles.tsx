import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from "react";

type Variante = "primario" | "secundario" | "indigo";
const estilos: Record<Variante, string> = {
  primario: "bg-terracota text-white hover:brightness-95",
  secundario: "bg-white text-indigo border-[1.5px] border-indigo hover:bg-indigo-suave",
  indigo: "bg-indigo text-white hover:brightness-110",
};

export function Boton({ variante = "primario", ancho = false, className = "", ...p }:
  ButtonHTMLAttributes<HTMLButtonElement> & { variante?: Variante; ancho?: boolean }) {
  return (
    <button {...p}
      className={`inline-flex h-12 items-center justify-center gap-2 rounded-control px-6 text-[15px] font-semibold transition
        disabled:cursor-not-allowed disabled:opacity-50 ${estilos[variante]} ${ancho ? "w-full" : ""} ${className}`} />
  );
}

export function Campo({ etiqueta, error, id, ayuda, className = "", ...p }:
  InputHTMLAttributes<HTMLInputElement> & { etiqueta: string; id: string; error?: string; ayuda?: ReactNode }) {
  return (
    <div className="space-y-1.5">
      <label htmlFor={id} className="block text-[13px] font-medium text-tinta">{etiqueta}</label>
      <input id={id} {...p} aria-invalid={!!error} aria-describedby={error ? `${id}-error` : undefined}
        className={`h-12 w-full rounded-control border bg-white px-4 text-[15px] outline-none transition
          focus:border-indigo ${error ? "border-rojo" : "border-arena"} ${className}`} />
      {ayuda}
      {error && <p id={`${id}-error`} role="alert" className="text-[13px] text-rojo">{error}</p>}
    </div>
  );
}

export function Aviso({ tipo = "error", children }: { tipo?: "error" | "info" | "exito"; children: ReactNode }) {
  const t = { error: "bg-rojo/10 text-rojo", info: "bg-indigo-suave text-indigo", exito: "bg-menta-fondo text-menta-texto" }[tipo];
  return <div role={tipo === "error" ? "alert" : "status"} className={`rounded-control px-4 py-3 text-[14px] ${t}`}>{children}</div>;
}
