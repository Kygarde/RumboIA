import type { Config } from "tailwindcss";

// Tokens de la Guía de Estilo Maestra v1 (design/ux-ui-v1/00_MAPA_PANTALLAS_Y_GUIA_ESTILO.md)
const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        indigo: { DEFAULT: "#2D2A6E", suave: "#ECEBFA" },
        terracota: "#C2410C",
        menta: { DEFAULT: "#1F8A70", texto: "#17705B", fondo: "#E3F3EE" },
        ambar: "#F5A524",
        rojo: "#D93A3F",
        crema: "#F7F6F2",
        arena: "#E4E2DA",
        tinta: { DEFAULT: "#1C1B29", suave: "#5E5C6E" },
      },
      fontFamily: {
        titulo: ["var(--fuente-titulo)", "sans-serif"],
        cuerpo: ["var(--fuente-cuerpo)", "sans-serif"],
      },
      borderRadius: { tarjeta: "12px", control: "8px" },
      boxShadow: { tarjeta: "0 2px 8px rgba(28,27,41,0.06)" },
    },
  },
  plugins: [],
};
export default config;
