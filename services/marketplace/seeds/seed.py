"""Seed de svc-marketplace: aliados de DEMOSTRACIÓN (ficticios) con UUID fijos. Idempotente.
Estudio Lumen va unido a la cuenta semilla aliado@rumbo.pe (usuario ...0003). Los demás no tienen cuenta: solo se muestran.
Empaques Kraft Lima trae un anuncio activo para «Lima Norte» (pantalla 17).
Uso: python -m seeds.seed   (lee DATABASE_URL)."""
import os
import uuid

from sqlalchemy import create_engine, text

DEMO = "Datos de demostración: negocio ficticio."
U = lambda n: uuid.UUID(f"00000000-0000-4000-8000-0000000004{n:02d}")      # noqa: E731
A = lambda n: uuid.UUID(f"00000000-0000-4000-8000-0000000005{n:02d}")      # noqa: E731

# (id, usuario_id, nombre, categoría, distrito, calificación, [(servicio, precio desde)])
ALIADOS = [
    (A(1), uuid.UUID("00000000-0000-4000-8000-000000000003"), "Estudio Lumen", "fotografia", "Los Olivos", 4.8,
     [("Sesión de fotos de producto", 80), ("Fotos para catálogo (10 productos)", 150)]),
    (A(2), U(2), "Moto Express", "delivery", "Independencia", 4.5, [("Envío dentro de Lima Norte", 6)]),
    (A(3), U(3), "Empaques Kraft Lima", "empaques", "Comas", 4.6, [("Cajas kraft para tortas (25 u.)", 45)]),
    (A(4), U(4), "Pixel Dulce Diseño", "diseno", "San Martín de Porres", 4.4, [("Logo y paleta de marca", 120)]),
    (A(5), U(5), "Imprenta Nova", "imprenta", "Los Olivos", 4.2, [("Stickers para empaques (100 u.)", 35)]),
    (A(6), U(6), "Foto Norte", "fotografia", "Comas", 4.0, [("Fotos para redes (5 productos)", 60)]),
]
ANUNCIO = uuid.UUID("00000000-0000-4000-8000-000000000601")


def main() -> None:
    motor = create_engine(os.environ["DATABASE_URL"])
    with motor.begin() as c:
        for aid, uid, nombre, cat, distrito, cal, servicios in ALIADOS:
            nuevo = c.execute(text("""
                INSERT INTO marketplace.aliados (id, usuario_id, nombre_comercial, categoria_id, distrito, descripcion, calificacion)
                VALUES (:id, :uid, :n, (SELECT id FROM marketplace.categorias WHERE codigo = :cat), :d, :desc, :cal)
                ON CONFLICT (id) DO NOTHING RETURNING id"""), dict(id=aid, uid=uid, n=nombre, cat=cat, d=distrito, desc=DEMO, cal=cal)).first()
            if nuevo:
                for s, precio in servicios:
                    c.execute(text("INSERT INTO marketplace.servicios (aliado_id, nombre, precio_desde) VALUES (:a, :n, :p)"),
                              dict(a=aid, n=s, p=precio))
        c.execute(text("""
            INSERT INTO marketplace.anuncios (id, aliado_id, categoria_id, titulo, distrito, semanas, presupuesto, estado,
                                              inicia_at, termina_at, revisado_at)
            VALUES (:id, :a, (SELECT id FROM marketplace.categorias WHERE codigo = 'empaques'),
                    '10% de descuento para usuarios Rumbo', 'Lima Norte', 8, 160, 'activo', now(), now() + interval '56 days', now())
            ON CONFLICT (id) DO NOTHING"""), dict(id=ANUNCIO, a=A(3)))
    print(f"seed marketplace: {len(ALIADOS)} aliados de demostración")


if __name__ == "__main__":
    main()
