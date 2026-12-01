import { describe, expect, it } from "vitest";
import { reglasPassword, rutaInicio } from "../src/lib/reglas";

describe("reglas de contraseña (HU-001 esc. 3)", () => {
  it("marca las reglas que faltan", () => {
    const r = reglasPassword("abc");
    expect(r.filter((x) => !x.ok).map((x) => x.texto)).toEqual(["Al menos 8 caracteres", "Al menos un número"]);
  });
  it("acepta una contraseña válida", () => {
    expect(reglasPassword("clave1234").every((x) => x.ok)).toBe(true);
  });
});

describe("ruta de inicio por rol (HU-002 esc. 1)", () => {
  it("lleva a cada rol a su panel", () => {
    expect(rutaInicio("emprendedor")).toBe("/inicio");
    expect(rutaInicio("aliado")).toBe("/aliado");
    expect(rutaInicio("admin")).toBe("/admin");
  });
});
