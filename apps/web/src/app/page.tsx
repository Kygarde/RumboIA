import Link from "next/link";
import { Logo } from "@/components/ui/Icono";

// 01_landing (versión base; el contenido completo se pule en la Iteración 5)
export default function Landing() {
  const pasos = ["1. Cuéntanos de tu negocio", "2. Escaneamos tu zona", "3. Recibe tu plan y cuánto invertir"];
  return (
    <div className="min-h-screen">
      <header className="flex h-20 items-center justify-between border-b border-arena bg-white px-6 md:px-16">
        <Logo />
        <nav className="flex items-center gap-3">
          <Link href="/login" className="px-4 py-2 font-semibold text-indigo">Iniciar sesión</Link>
          <Link href="/registro" className="rounded-control bg-terracota px-5 py-2.5 font-semibold text-white">Crear cuenta gratis</Link>
        </nav>
      </header>
      <section className="mx-auto max-w-5xl px-6 py-20 text-center">
        <h1 className="text-4xl font-bold leading-tight md:text-5xl">Tu plan de marketing, listo en minutos</h1>
        <p className="mx-auto mt-5 max-w-2xl text-lg text-tinta-suave">
          Analizamos a tu competencia cercana y te decimos qué precio, producto y promoción te conviene.
        </p>
        <Link href="/registro" className="mt-8 inline-block rounded-control bg-terracota px-8 py-4 text-lg font-semibold text-white">
          Generar mi plan gratis
        </Link>
        <div className="mt-16 grid gap-6 md:grid-cols-3">
          {pasos.map((p) => (
            <div key={p} className="rounded-tarjeta border border-arena bg-white p-8 text-left font-semibold shadow-tarjeta">{p}</div>
          ))}
        </div>
      </section>
    </div>
  );
}
