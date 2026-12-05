// HU-026: mensajes de error para la persona usuaria (sin trazas ni detalles internos) y su código visible.
import { ErrorApi } from "@/lib/api";

const POR_ESTADO: Record<number, string> = {
  0: "No pudimos conectar. Revisa tu internet e intenta de nuevo.",
  429: "Hiciste muchas solicitudes seguidas. Espera un momento e intenta de nuevo.",
  500: "Algo salió mal de nuestro lado. Tus datos están guardados.",
  502: "Un servicio no respondió. Tus datos están guardados.",
  503: "Estamos despertando el servicio. Intenta en unos segundos.",
  504: "El servicio tardó demasiado. Tus datos están guardados.",
};

export function codigoError(e: ErrorApi | string | null | undefined): string {
  if (!e || typeof e === "string") return "APP-500";
  return e.problema?.codigo ?? (e.status ? `HTTP-${e.status}` : "RED-000");
}

export function mensajeError(e: ErrorApi | string | null | undefined): string {
  if (!e) return POR_ESTADO[500];
  if (typeof e === "string") return e;
  // Límites con mensaje propio (Iteración 6): se muestra el detalle, que dice cuánto esperar
  if (e.status === 429 && ["GW-REGISTROS", "GW-ANALISIS", "PLN-LIMITE"].includes(e.problema?.codigo ?? "")) return e.message;
  if (e.status >= 500 || e.status === 0 || e.status === 429) return POR_ESTADO[e.status] ?? POR_ESTADO[500];
  return e.problema?.detail ?? e.message ?? POR_ESTADO[500];   // 4xx: el servicio ya manda un texto pensado para la persona
}
