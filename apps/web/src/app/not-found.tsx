import Link from "next/link";
import { MapaBrujula } from "@/components/analisis/Ilustracion";

// HU-026 esc. 3: URL inexistente → mensaje amable con «Volver al inicio» (diseño de la pantalla 25)
export default function NoEncontrado() {
  return (
    <main className="grid min-h-screen place-items-center bg-crema p-6 text-center">
      <div className="grid place-items-center">
        <MapaBrujula error tam={260} />
        <h1 className="mt-8 text-[30px] font-bold sm:text-[38px]">No encontramos esta página</h1>
        <p className="mt-3 max-w-md text-[17px] text-tinta-suave">Puede que el enlace esté mal escrito o que la página ya no exista.</p>
        <Link href="/" className="mt-6 inline-flex h-12 items-center rounded-control bg-terracota px-8 font-semibold text-white hover:brightness-95">
          Volver al inicio
        </Link>
        <p className="mt-6 text-[14px] text-tinta-suave">Código de error: 404</p>
      </div>
    </main>
  );
}
