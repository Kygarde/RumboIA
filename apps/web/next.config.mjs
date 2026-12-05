/** @type {import('next').NextConfig} */
const gateway = process.env.GATEWAY_URL ?? "http://localhost:8000";

const nextConfig = {
  output: "standalone",
  poweredByHeader: false,
  // La web y la API comparten origen: /api/v1/* se reenvía al gateway. Así la cookie httpOnly
  // es de primera parte y no hace falta CORS en el navegador.
  async rewrites() {
    return [{ source: "/api/v1/:ruta*", destination: `${gateway}/api/v1/:ruta*` }];
  },
};

export default nextConfig;
