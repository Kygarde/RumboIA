import { describe, expect, it } from "vitest";
import { km, radiosMayores } from "../src/lib/analisis";

describe("HU-009 ampliar radio", () => {
  it("ofrece radios mayores al actual, hasta 10 km", () => {
    expect(radiosMayores(0.5)).toEqual([1, 2, 3]);
    expect(radiosMayores(5)).toEqual([10]);
    expect(radiosMayores(10)).toEqual([]);
  });
  it("muestra kilómetros con coma decimal", () => {
    expect(km(0.5)).toBe("0,5 km");
    expect(km(2)).toBe("2 km");
  });
});
