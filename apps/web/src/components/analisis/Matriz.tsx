// Matriz precio vs calidad percibida (11_mapa_posicionamiento y tarjeta de 09_dashboard) · HU-011
import type { Posicionamiento } from "@/lib/analisis";

export function Matriz({ p, compacta = false }: { p: Posicionamiento; compacta?: boolean }) {
  const W = 560, H = 400, X0 = 50, Y0 = 10, AW = 490, AH = 340;
  const px = (x: number) => X0 + (x / 100) * AW;
  const py = (y: number) => Y0 + AH - (y / 100) * AH;
  const fs = compacta ? 15 : 17;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full" role="img"
      aria-label={`Matriz de posicionamiento: estás en el cuadrante ${p.cuadrante}`}>
      <rect x={X0} y={Y0} width={AW / 2} height={AH / 2} fill="#E3F3EE" />
      <rect x={X0 + AW / 2} y={Y0} width={AW / 2} height={AH / 2} fill="#ECEBFA" />
      <rect x={X0} y={Y0 + AH / 2} width={AW / 2} height={AH / 2} fill="#F7F6F2" />
      <rect x={X0 + AW / 2} y={Y0 + AH / 2} width={AW / 2} height={AH / 2} fill="#FBEBE3" />
      <path d={`M${X0 + AW / 2} ${Y0}v${AH}M${X0} ${Y0 + AH / 2}h${AW}`} stroke="#B9B7C4" strokeDasharray="4 4" />
      <path d={`M${X0} ${Y0}v${AH}h${AW}`} stroke="#5E5C6E" strokeWidth="2" fill="none" />
      <g fill="#5E5C6E" fontSize={fs}>
        <text x={X0 + 12} y={Y0 + 26}>Valor</text>
        <text x={X0 + AW - 12} y={Y0 + 26} textAnchor="end">Premium</text>
        <text x={X0 + 12} y={Y0 + AH - 12}>Económico</text>
        <text x={X0 + AW - 12} y={Y0 + AH - 12} textAnchor="end">Riesgo</text>
        <text x={X0 + AW / 2} y={H - 12} textAnchor="middle">Precio</text>
        <text transform={`translate(20 ${Y0 + AH / 2}) rotate(-90)`} textAnchor="middle">Calidad percibida</text>
      </g>
      {p.competidores.map((c, i) => (
        <circle key={i} cx={px(c.x)} cy={py(c.y)} r={compacta ? 6 : 7} fill="#A9A7B4">
          <title>Competidor</title>
        </circle>
      ))}
      <circle cx={px(p.x_precio)} cy={py(p.y_calidad)} r={compacta ? 15 : 18} fill="#C2410C" opacity="0.18" />
      <circle cx={px(p.x_precio)} cy={py(p.y_calidad)} r={compacta ? 8 : 10} fill="#C2410C" stroke="#fff" strokeWidth="2.5" />
      <text x={px(p.x_precio) + 16} y={py(p.y_calidad) - 12} fill="#C2410C" fontWeight="700" fontSize={compacta ? 16 : 22}>Tú</text>
    </svg>
  );
}
