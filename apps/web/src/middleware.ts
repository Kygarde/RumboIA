import { NextResponse, type NextRequest } from "next/server";

// Iteración 6 (ajuste de seguridad): toda llamada a /api/v1 sale de aquí hacia el gateway con
// - x-rumbo-borde: secreto compartido con Render (RUMBO_SECRETO_BORDE). Sin él, el gateway y los servicios
//   responden 403: nadie puede usar directo las URLs públicas de Render para saltarse los límites.
// - x-rumbo-ip: la IP del cliente. Vercel sobrescribe X-Forwarded-For, así que no se puede falsificar.
// En local no hay secreto: las cabeceras se borran y el gateway usa X-Forwarded-For como antes.
function haciaApi(req: NextRequest) {
  const cabeceras = new Headers(req.headers);
  cabeceras.delete("x-rumbo-borde");
  cabeceras.delete("x-rumbo-ip");
  const secreto = process.env.RUMBO_SECRETO_BORDE;
  if (secreto) {
    cabeceras.set("x-rumbo-borde", secreto);
    cabeceras.set("x-rumbo-ip", (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim());
  }
  return NextResponse.next({ request: { headers: cabeceras } });
}

// Sin cookie de sesión no se entra a las zonas privadas (la validación real la hacen el gateway y los servicios)
export function middleware(req: NextRequest) {
  if (req.nextUrl.pathname.startsWith("/api/v1/")) return haciaApi(req);
  if (!req.cookies.get("rumbo_session")) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.search = "";
    return NextResponse.redirect(url);
  }
  return NextResponse.next();
}

export const config = { matcher: ["/api/v1/:path*", "/inicio/:path*", "/onboarding/:path*", "/analisis/:path*", "/radar/:path*", "/posicionamiento/:path*",
  "/analisis-4p/:path*", "/plan/:path*", "/inversion/:path*", "/promociones/:path*", "/exportar/:path*", "/metricas/:path*", "/aliados/:path*", "/aliado/:path*", "/admin/:path*", "/configuracion/:path*"] };
