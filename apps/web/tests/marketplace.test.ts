import { describe, expect, it } from "vitest";
import { comision, ctr, erroresAnuncio, fechaCorta, minimoAnuncio, nombreCategoria } from "../src/lib/marketplace";

describe("marketplace (RN-01, RN-02)", () => {
  it("comisión del 10% redondeada al céntimo", () => {
    expect(comision(150)).toBe(15);
    expect(comision(85.55)).toBe(8.56);
  });
  it("mínimo del anuncio por semanas y mensaje igual al backend", () => {
    expect(minimoAnuncio(3)).toBe(60);
    expect(erroresAnuncio("Fotos de producto", 3, 50).presupuesto).toBe("El mínimo es S/ 60 para 3 semanas (S/ 20 por semana)");
    expect(erroresAnuncio("Fotos de producto", 1, 50)).toEqual({});
    expect(Object.keys(erroresAnuncio("x", 9, 0))).toEqual(["titulo", "semanas"]);
  });
  it("formatos", () => {
    expect(ctr(0, 0)).toBe("—");
    expect(ctr(40, 1)).toBe("2,5%");
    expect(fechaCorta("2026-12-15")).toBe("15/12");
    expect(nombreCategoria("diseno")).toBe("Diseño");
  });
});
