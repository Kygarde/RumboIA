import Link from "next/link";

// HU-026 esc. 3 (base): mensaje amable con salida
export default function NoEncontrado() {
  return (
    <main className="grid min-h-screen place-items-center p-6 text-center">
      <div>
        <h1 className="text-3xl font-bold">Esta página aún no existe</h1>
        <p className="mt-2 text-tinta-suave">Puede que llegue en una próxima iteración.</p>
        <Link href="/" className="mt-6 inline-block font-semibold text-indigo">Volver al inicio</Link>
      </div>
    </main>
  );
}
