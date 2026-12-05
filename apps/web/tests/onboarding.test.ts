import { describe, expect, it } from "vitest";
import { leerMonto, limitarRadio, margenPct, pasoParaRetomar, validarFinanzas, validarPerfil } from "../src/lib/onboarding";

describe("HU-005 perfil", () => {
  it("marca nombre y distrito obligatorios (esc. 2)", () => {
    const e = validarPerfil({ nombre: " ", distrito: "", antiguedad: "menos_1_anio", canales: ["instagram"] });
    expect(e).toEqual({ nombre: "Este dato es obligatorio", distrito: "Este dato es obligatorio" });
  });
  it("retoma en el último paso guardado con sus datos (esc. 3)", () => {
    expect(pasoParaRetomar({ onboarding_paso: 0 })).toBe(1);
    expect(pasoParaRetomar({ onboarding_paso: 1 })).toBe(1);
    expect(pasoParaRetomar({ onboarding_paso: 2 })).toBe(2);
    expect(pasoParaRetomar({ onboarding_paso: 4 })).toBe(4);
  });
});

describe("HU-006 margen", () => {
  it("costo 38 y precio 65 da 42% (esc. 1)", () => {
    expect(Math.round(margenPct(38, 65)!)).toBe(42);
  });
  it("precio menor al costo da margen negativo (esc. 2)", () => {
    expect(margenPct(20, 15)!).toBeLessThan(0);
  });
  it("sin precio no hay margen", () => {
    expect(margenPct(10, 0)).toBeNull();
  });
});

describe("HU-007 montos", () => {
  it("lee montos en soles", () => {
    expect(leerMonto("S/ 1,500")).toBe(1500);
    expect(leerMonto("300.50")).toBe(300.5);
  });
  it("rechaza negativos, letras y 3 decimales (esc. 3)", () => {
    expect(leerMonto("-5")).toBeNull();
    expect(leerMonto("mil")).toBeNull();
    expect(leerMonto("1.555")).toBeNull();
  });
  it("presupuesto mayor al capital (esc. 2)", () => {
    expect(validarFinanzas("300", 500, "primeras_ventas")).toEqual({ presupuesto_mensual: "El presupuesto no puede superar tu capital" });
  });
});

describe("HU-008 radio", () => {
  it("limita el radio al rango 0.5–10 km (esc. 2)", () => {
    expect(limitarRadio(0.1)).toBe(0.5);
    expect(limitarRadio(25)).toBe(10);
    expect(limitarRadio(2.2)).toBe(2);
  });
});
