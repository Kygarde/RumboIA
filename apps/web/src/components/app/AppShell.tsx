"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { api, ErrorApi, type Usuario } from "@/lib/api";
import { rutaInicio, type Rol } from "@/lib/reglas";
import { Icono, Logo, type NombreIcono } from "@/components/ui/Icono";

const MENUS: Record<Rol, [NombreIcono, string, string][]> = {
  emprendedor: [
    ["inicio", "Inicio", "/inicio"], ["radar", "Radar", "/radar"], ["grafico", "Posicionamiento", "/posicionamiento"],
    ["rejilla", "Análisis 4P", "/analisis-4p"], ["documento", "Plan estratégico", "/plan"], ["billetera", "Inversión", "/inversion"],
    ["etiqueta", "Promociones", "/promociones"], ["usuarios", "Aliados", "/aliados"], ["barras", "Métricas", "/metricas"],
  ],
  aliado: [["inicio", "Inicio", "/aliado"], ["documento", "Solicitudes", "/aliado/solicitudes"], ["etiqueta", "Anuncios", "/aliado/anuncios"]],
  admin: [["inicio", "Resumen", "/admin"], ["usuarios", "Usuarios", "/admin/usuarios"], ["etiqueta", "Anuncios", "/admin/anuncios"]],
};

const CtxUsuario = createContext<Usuario | null>(null);
const CtxCambiar = createContext<(u: Usuario) => void>(() => undefined);
export const useUsuario = () => useContext(CtxUsuario)!;
/** HU-027: refresca el nombre en la barra superior tras editar el perfil. */
export const useCambiarUsuario = () => useContext(CtxCambiar);

export function AppShell({ titulo, rol, children }: { titulo: string; rol?: Rol; children: ReactNode }) {
  const router = useRouter();
  const ruta = usePathname();
  const [usuario, setUsuario] = useState<Usuario | null>(null);

  useEffect(() => {
    api<Usuario>("/auth/me")
      .then((u) => {
        if (rol && u.rol !== rol) router.replace(rutaInicio(u.rol)); // HU-003 esc. 3: rol sin permiso vuelve a su panel
        else setUsuario(u);
      })
      .catch((e: ErrorApi) => {
        const motivo = e.problema?.codigo === "AUTH-EXP" ? "?motivo=expirada" : "";
        router.replace(`/login${motivo}`);
      });
  }, [rol, router]);

  if (!usuario) {
    return <div className="grid min-h-screen place-items-center text-tinta-suave" aria-busy="true">Cargando…</div>;
  }

  return (
    <CtxUsuario.Provider value={usuario}>
    <CtxCambiar.Provider value={setUsuario}>
      <div className="flex min-h-screen">
        <aside className={`fixed inset-y-0 left-0 hidden w-[248px] flex-col px-4 py-7 text-white md:flex ${usuario.rol === "admin" ? "bg-tinta" : "bg-indigo"}`}>
          <div className="px-2"><Logo claro /></div>
          {usuario.rol === "aliado" && <span className="ml-2 mt-2 w-fit rounded-full bg-white/15 px-2.5 py-0.5 text-xs">Aliado</span>}
          <nav className="mt-8 space-y-1.5" aria-label="Menú principal">
            {MENUS[usuario.rol].map(([icono, texto, href]) => {
              const activo = ruta === href;
              return (
                <Link key={texto} href={href} aria-current={activo ? "page" : undefined}
                  className={`flex h-12 items-center gap-4 rounded-control px-3.5 text-[16px] font-medium transition
                    ${activo ? "bg-indigo-suave font-semibold text-indigo" : "hover:bg-white/10"}`}>
                  <Icono nombre={icono} tam={21} />{texto}
                </Link>
              );
            })}
          </nav>
          <div className="mt-auto border-t border-white/15 pt-4">
            <Link href="/configuracion" aria-current={ruta === "/configuracion" ? "page" : undefined}
              className={`flex h-12 items-center gap-4 rounded-control px-3.5 transition ${ruta === "/configuracion" ? "bg-indigo-suave font-semibold text-indigo" : "hover:bg-white/10"}`}>
              <Icono nombre="ajustes" tam={21} />Configuración
            </Link>
          </div>
        </aside>
        <div className="flex min-h-screen flex-1 flex-col md:ml-[248px]">
          <Topbar titulo={titulo} usuario={usuario} />
          <main className="flex-1 p-6 md:p-8">{children}</main>
        </div>
      </div>
    </CtxCambiar.Provider>
    </CtxUsuario.Provider>
  );
}

function Topbar({ titulo, usuario }: { titulo: string; usuario: Usuario }) {
  const router = useRouter();
  const [abierto, setAbierto] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const iniciales = usuario.nombre.split(" ").map((p) => p[0]).slice(0, 2).join("").toUpperCase();

  useEffect(() => {
    const cerrar = (e: MouseEvent) => ref.current && !ref.current.contains(e.target as Node) && setAbierto(false);
    document.addEventListener("mousedown", cerrar);
    return () => document.removeEventListener("mousedown", cerrar);
  }, []);

  async function salir() {  // HU-004 esc. 1
    await api("/auth/logout", { method: "POST" }).catch(() => undefined);
    router.replace("/login?motivo=salida");
  }

  return (
    <header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-arena bg-white px-6 md:px-8">
      <h1 className="font-cuerpo text-[18px] font-semibold">{titulo}</h1>
      <div className="flex items-center gap-4">
        <span className="hidden h-10 w-56 items-center gap-2 rounded-control border border-arena px-3 text-tinta-suave lg:flex">
          <Icono nombre="buscar" tam={16} /><span className="text-sm">Buscar</span>
        </span>
        <Icono nombre="campana" tam={21} />
        {usuario.rol === "emprendedor" && <span className="hidden rounded-full bg-indigo-suave px-3.5 py-1.5 text-sm text-tinta-suave sm:inline">Plan Básico</span>}
        <div className="relative" ref={ref}>
          <button onClick={() => setAbierto(!abierto)} aria-haspopup="menu" aria-expanded={abierto}
            className="grid h-10 w-10 place-items-center rounded-full bg-indigo text-sm font-bold text-white" title={usuario.nombre}>
            {iniciales}
          </button>
          {abierto && (
            <div role="menu" className="absolute right-0 mt-2 w-56 rounded-tarjeta border border-arena bg-white p-2 shadow-tarjeta">
              <p className="px-3 py-2 text-sm"><strong className="block">{usuario.nombre}</strong><span className="text-tinta-suave">{usuario.email}</span></p>
              <button role="menuitem" onClick={salir}
                className="flex w-full items-center gap-3 rounded-control px-3 py-2.5 text-left text-sm hover:bg-crema">
                <Icono nombre="salir" tam={18} />Cerrar sesión
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
