import type { Metadata } from "next";
import { Inter, Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";

const cuerpo = Inter({ subsets: ["latin"], variable: "--fuente-cuerpo" });
const titulo = Plus_Jakarta_Sans({ subsets: ["latin"], weight: ["600", "700"], variable: "--fuente-titulo" });

export const metadata: Metadata = {
  title: "Rumbo · Tu plan de marketing, listo en minutos",
  description: "Plan estratégico de marketing automatizado para microemprendedores.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es" className={`${cuerpo.variable} ${titulo.variable}`}>
      <body>{children}</body>
    </html>
  );
}
