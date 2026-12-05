import { describe, expect, it } from "vitest";
import { cambiosNegocio, confirmacionValida, formDesdeNegocio, validarNegocio, validarNombre } from "../src/lib/configuracion";
import { codigoError, mensajeError } from "../src/lib/errores";
import { ErrorApi } from "../src/lib/api";
import type { Negocio } from "../src/lib/onboarding";

const n: Negocio = {
  id: "n1", nombre: "Dulce Tentación", rubro: "postres", distrito: "Independencia", antiguedad: "1_a_3_anios",
  canales: ["instagram"], onboarding_paso: 4, onboarding_completado: true, productos: 2,
  finanzas: { capital: 1500, presupuesto_mensual: 200, objetivo: "primeras_ventas" }, zona: null,
};

describe("HU-027 esc. 3 confirmación por correo", () => {
  it("acepta el mismo correo sin importar mayúsculas ni espacios", () => {
    expect(confirmacionValida("  Ana@Correo.pe ", "ana@correo.pe")).toBe(true);
  });
  it("rechaza otro correo o vacío", () => {
    expect(confirmacionValida("otra@correo.pe", "ana@correo.pe")).toBe(false);
    expect(confirmacionValida("", "")).toBe(false);
  });
});

describe("HU-027 esc. 1 editar negocio", () => {
  it("sin cambios no llama a ningún endpoint", () => {
    expect(cambiosNegocio(n, formDesdeNegocio(n))).toEqual({ perfil: false, finanzas: false });
  });
  it("detecta cambio de distrito y de capital por separado", () => {
    expect(cambiosNegocio(n, { ...formDesdeNegocio(n), distrito: "Comas" })).toEqual({ perfil: true, finanzas: false });
    expect(cambiosNegocio(n, { ...formDesdeNegocio(n), capital: "S/ 2,000" })).toEqual({ perfil: false, finanzas: true });
  });
  it("el capital no puede quedar debajo del presupuesto mensual", () => {
    expect(validarNegocio({ nombre: "X", distrito: "Comas", capital: "150" }, 200).capital).toBeTruthy();
    expect(validarNegocio({ nombre: "", distrito: "", capital: "abc" }, 0)).toEqual(
      { nombre: "Este dato es obligatorio", distrito: "Este dato es obligatorio", capital: "Ingresa un monto válido en soles" });
  });
  it("valida el nombre del perfil", () => {
    expect(validarNombre(" ")).toBe("Este dato es obligatorio");
    expect(validarNombre("A")).toBe("Escribe al menos 2 letras");
    expect(validarNombre("Ana Pérez")).toBe(null);
  });
});

describe("HU-026 estados de error", () => {
  it("muestra un código de error útil", () => {
    expect(codigoError(new ErrorApi({ title: "x", status: 409, codigo: "ONB-INCOMPLETO" }))).toBe("ONB-INCOMPLETO");
    expect(codigoError(new ErrorApi({ title: "x", status: 0 }))).toBe("RED-000");
    expect(codigoError("texto")).toBe("APP-500");
  });
  it("da un mensaje amable para errores del servidor", () => {
    expect(mensajeError(new ErrorApi({ title: "x", status: 503 }))).not.toMatch(/503/);
  });
});
