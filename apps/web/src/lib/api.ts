// Cliente del API Gateway. Errores en formato RFC 9457 (application/problem+json).
export type Problema = {
  title: string;
  status: number;
  detail?: string;
  codigo?: string;
  errores?: { campo: string; mensaje: string }[];
};

export class ErrorApi extends Error {
  constructor(public problema: Problema) {
    super(problema.detail ?? problema.title);
  }
  get status() {
    return this.problema.status;
  }
  delCampo(campo: string): string | undefined {
    return this.problema.errores?.filter((e) => e.campo === campo).map((e) => e.mensaje).join(" · ") || undefined;
  }
}

export async function api<T>(ruta: string, opciones: RequestInit & { json?: unknown } = {}): Promise<T> {
  const { json, headers, ...resto } = opciones;
  let r: Response;
  try {
    r = await fetch(`/api/v1${ruta}`, {
      credentials: "same-origin",
      ...resto,
      headers: {
        "X-Requested-With": "rumbo-web", // requerido por el gateway (CSRF)
        ...(json !== undefined ? { "Content-Type": "application/json" } : {}),
        ...headers,
      },
      body: json !== undefined ? JSON.stringify(json) : resto.body,
    });
  } catch {
    throw new ErrorApi({ title: "Sin conexión", status: 0, detail: "No pudimos conectar. Revisa tu internet e intenta de nuevo." });
  }
  if (r.status === 204) return undefined as T;
  const cuerpo = await r.json().catch(() => ({}));
  if (!r.ok) throw new ErrorApi({ title: "Error", status: r.status, ...cuerpo });
  return cuerpo as T;
}

export type Usuario = { id: string; nombre: string; email: string; rol: "emprendedor" | "aliado" | "admin" };
