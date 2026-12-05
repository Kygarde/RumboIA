import { NextResponse, type NextRequest } from "next/server";

// Sin cookie de sesión no se entra a las zonas privadas (la validación real la hacen el gateway y los servicios)
export function middleware(req: NextRequest) {
  if (!req.cookies.get("rumbo_session")) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.search = "";
    return NextResponse.redirect(url);
  }
  return NextResponse.next();
}

export const config = { matcher: ["/inicio/:path*", "/onboarding/:path*", "/analisis/:path*", "/radar/:path*", "/posicionamiento/:path*",
  "/analisis-4p/:path*", "/plan/:path*", "/inversion/:path*", "/promociones/:path*", "/exportar/:path*", "/metricas/:path*", "/aliados/:path*", "/aliado/:path*", "/admin/:path*", "/configuracion/:path*"] };
