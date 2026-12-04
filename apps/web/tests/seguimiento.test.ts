import { describe, expect, it } from "vitest";
import { ejeY, fechaCorta, puntos, validarMonto } from "../src/lib/seguimiento";
import { lineas, nombreArchivo, nombreIA, palabrasTexto } from "../src/lib/megaprompt";

describe("HU-019 esc. 3 monto", () => {
  it("rechaza 0, negativos, letras y más de 2 decimales", () => {
    for (const m of ["0", "-5", "abc", "", "12.345", "0.00"]) expect(validarMonto(m)).toBe("Ingresa un monto mayor a 0");
    for (const m of ["65", "18.5", "18,50", " 40 "]) expect(validarMonto(m)).toBe(null);
  });
});

describe("HU-019 gráfico real contra meta", () => {
  it("eje Y redondo como la pantalla 19", () => {
    expect(ejeY(40)).toEqual({ tope: 40, marcas: [0, 10, 20, 30, 40] });
    expect(ejeY(21)).toEqual({ tope: 30, marcas: [0, 10, 20, 30] });
    expect(ejeY(8)).toEqual({ tope: 10, marcas: [0, 5, 10] });
  });
  it("puntos solo hasta la semana actual", () => {
    const p = puntos([10, 20, null, null], 680, 300, 40);
    expect(p).toEqual([[40, 225], [240, 150]]);
  });
  it("fecha corta", () => expect(fechaCorta("2026-12-04T15:00:00Z")).toBe("4 dic 2026"));
});

describe("HU-017 y HU-018 megaprompt", () => {
  it("títulos marcados, nombre de archivo e IA", () => {
    expect(lineas("# ROL\nActúa…\n")).toEqual([{ texto: "# ROL", titulo: true }, { texto: "Actúa…", titulo: false }]);
    expect(nombreArchivo("2026-12-04T15:00:00Z")).toBe("megaprompt-rumbo-2026-12-04.md");
    expect(nombreIA("chatgpt")).toBe("ChatGPT");
    expect(palabrasTexto(1240)).toBe("1,240 palabras");
  });
});
