// Ilustración de mapa + brújula de las pantallas 08 y 25 (guía de estilo v1)
export function MapaBrujula({ error = false, tam = 300 }: { error?: boolean; tam?: number }) {
  return (
    <svg width={tam} height={tam * 0.58} viewBox="0 0 300 175" aria-hidden="true">
      <ellipse cx="150" cy="160" rx="135" ry="12" fill="#E4E2DA" />
      <path d="M10 40 92 18l58 18 58-18 82 22v108l-82-22-58 18-58-18-82 22z" fill="#ECEBFA" stroke="#C9C6EE" strokeWidth="2" />
      <path d="M92 18v108M208 18v108" stroke="#fff" strokeWidth="8" />
      <path d="M22 62l60-16M22 95l60-16M220 60l60 16M220 93l60 16" stroke="#fff" strokeWidth="7" strokeLinecap="round" />
      <path d="M45 120c15-25 30-40 50-48M205 70c25-5 45-15 60-28" stroke="#1F8A70" strokeWidth="2.5" strokeDasharray="5 5" fill="none" />
      <circle cx="150" cy="72" r="58" fill="#fff" stroke="#C2410C" strokeWidth="12" />
      <path d="M150 28v8M150 108v8M106 72h8M186 72h8" stroke="#2D2A6E" strokeWidth="3" />
      {error ? (
        <>
          <path d="M138 64l10 12 22-24" stroke="#C2410C" strokeWidth="4" fill="none" strokeLinecap="round" />
          <path d="M128 92l14-20 4 12z" fill="#2D2A6E" />
        </>
      ) : (
        <>
          <path d="M150 72l26-28-12 36z" fill="#C2410C" />
          <path d="M150 72l-26 28 12-36z" fill="#2D2A6E" />
          <circle cx="150" cy="72" r="5" fill="#fff" />
        </>
      )}
    </svg>
  );
}
