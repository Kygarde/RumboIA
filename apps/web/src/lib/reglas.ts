// Mismas reglas que el backend (services/identidad/app/services/reglas.py) para guiar al usuario en vivo (HU-001 esc. 3)
export function reglasPassword(p: string): { texto: string; ok: boolean }[] {
  return [
    { texto: "Al menos 8 caracteres", ok: p.length >= 8 },
    { texto: "Al menos una letra", ok: /[A-Za-zÁÉÍÓÚáéíóúÑñ]/.test(p) },
    { texto: "Al menos un número", ok: /\d/.test(p) },
  ];
}

export type Rol = "emprendedor" | "aliado" | "admin";

export function rutaInicio(rol: Rol): string {
  return rol === "admin" ? "/admin" : rol === "aliado" ? "/aliado" : "/inicio";
}
