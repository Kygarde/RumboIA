import { describe, expect, it } from "vitest";
import { arco, cronograma, generadoTexto, mesDe, pct, segmentos, textoRestantes, type Accion } from "../src/lib/plan";

const acc = (p: Accion["p"], semana: number, costo = 10): Accion => ({
  id: `${p}-${semana}`, descripcion: "x", semana, costo_estimado: costo, canal: "Instagram", p, promocion_id: null, completada: false,
});

describe("HU-013 cronograma de 4 semanas", () => {
  it("una fila por estrategia y las semanas con acciones", () => {
    const filas = cronograma({
      estrategias: [{ p: "precio", descripcion: "" }, { p: "plaza", descripcion: "" }, { p: "producto", descripcion: "" }],
      acciones: [acc("precio", 1), acc("precio", 4), acc("plaza", 2), acc("producto", 1), acc("producto", 1)],
    });
    expect(filas.map((f) => f.nombre)).toEqual(["Precio", "Plaza", "Producto"]);
    expect(filas[0].semanas.map((s) => s.length > 0)).toEqual([true, false, false, true]);
    expect(filas[2].semanas[0]).toHaveLength(2);
  });
  it("HU-016 esc. 2: la promoción agregada aparece como fila del cronograma", () => {
    const filas = cronograma({ estrategias: [{ p: "precio", descripcion: "" }], acciones: [acc("promocion", 3)] });
    expect(filas.map((f) => f.nombre)).toEqual(["Precio", "Promoción"]);
    expect(filas[1].semanas[2]).toHaveLength(1);
  });
});

describe("fechas en hora de Lima", () => {
  const ahora = new Date("2026-12-04T15:00:00Z");
  it("título del mes y «Generado hoy»", () => {
    expect(mesDe("2026-12-04T15:00:00Z")).toBe("Diciembre");
    expect(mesDe("2027-01-01T03:00:00Z")).toBe("Diciembre"); // 31 dic a las 22:00 en Lima
    expect(generadoTexto("2026-12-04T06:00:00Z", ahora)).toBe("Generado hoy");
    expect(generadoTexto("2026-12-04T04:00:00Z", ahora)).toBe("Generado ayer");
    expect(generadoTexto("2026-11-20T15:00:00Z", ahora)).toBe("Generado el 20 de noviembre");
  });
});

describe("HU-015 dona de inversión", () => {
  it("los segmentos cubren el total en orden", () => {
    const s = segmentos([{ canal: "A", monto: 120 }, { canal: "B", monto: 80 }, { canal: "C", monto: 50 }, { canal: "D", monto: 30 }]);
    expect(s[0].desde).toBe(0);
    expect(s[3].hasta).toBeCloseTo(1);
    expect(s[1].desde).toBeCloseTo(120 / 280);
    expect(segmentos([])).toEqual([]);
  });
  it("arco SVG válido, también para un solo canal (100%)", () => {
    expect(arco(0, 0.25, 50, 40)).toBe("M 50.00 10.00 A 40 40 0 0 1 90.00 50.00");
    expect(arco(0, 1, 50, 40)).toContain("A 40 40 0 1 1");
  });
  it("porcentaje con coma decimal", () => {
    expect(pct(17)).toBe("17%");
    expect(pct(6.67)).toBe("6,7%");
  });
});

describe("HU-014 esc. 3 límite diario", () => {
  it("texto según los cambios que quedan", () => {
    expect(textoRestantes(5)).toBe("Te quedan 5 cambios hoy");
    expect(textoRestantes(1)).toBe("Te queda 1 cambio hoy");
    expect(textoRestantes(0)).toBe("Llegaste al límite diario de regeneraciones");
  });
});
