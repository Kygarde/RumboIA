// Ilustraciones planas de las tarjetas de promoción (pantalla 16, guía de estilo v1). Una por tipo.
import type { TipoPromocion } from "@/lib/plan";

const FONDO: Record<TipoPromocion, string> = { precio: "#F2DDD3", temporada: "#EBDCC6", clientes_nuevos: "#F7E6C4" };

function Cerezas({ x = 0 }: { x?: number }) {
  return (
    <g transform={`translate(${x} 0)`}>
      {[[130, 58], [160, 70], [188, 52]].map(([cx, cy]) => (
        <g key={cx}>
          <path d={`M${cx} ${cy - 10} q4 -10 12 -12`} stroke="#1F8A70" strokeWidth="3" fill="none" />
          <circle cx={cx} cy={cy} r="10" fill="#D93A3F" />
        </g>
      ))}
    </g>
  );
}

export function IlustracionPromo({ tipo }: { tipo: TipoPromocion }) {
  return (
    <svg viewBox="0 0 320 150" className="h-[150px] w-full" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style={{ background: FONDO[tipo] }}>
      <ellipse cx="160" cy="136" rx="112" ry="12" fill="#000" opacity="0.08" />
      <ellipse cx="160" cy="126" rx="108" ry="16" fill="#FFF8EE" />
      {tipo === "temporada" ? (
        <g>
          {[[110, 112], [160, 116], [210, 112], [132, 92], [188, 92], [160, 72]].map(([cx, cy]) => (
            <g key={`${cx}-${cy}`}>
              <ellipse cx={cx} cy={cy + 6} rx="30" ry="12" fill="#B98A57" />
              <ellipse cx={cx} cy={cy} rx="30" ry="12" fill="#EED6B0" />
            </g>
          ))}
        </g>
      ) : (
        <g>
          <path d="M80 70v46c0 10 36 18 80 18s80-8 80-18V70" fill={tipo === "precio" ? "#7A4A36" : "#F2C66D"} />
          <path d="M80 92c0 10 36 18 80 18s80-8 80-18" stroke={tipo === "precio" ? "#F3DFC4" : "#F7E2C8"} strokeWidth="9" fill="none" />
          <ellipse cx="160" cy="70" rx="80" ry="22" fill={tipo === "precio" ? "#4A2A22" : "#F2A324"} />
          <Cerezas />
        </g>
      )}
    </svg>
  );
}
