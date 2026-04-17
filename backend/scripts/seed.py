"""
scripts/seed.py
Datos de ejemplo para desarrollo.
Uso: python scripts/seed.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.session import SessionLocal
from app.models.artist import Artist
from app.models.gallery import GalleryItem, TattooStyle, TattooSize, BodyZone
from app.services.pricing import get_active_settings


def main():
    db = SessionLocal()
    try:
        # Settings singleton
        get_active_settings(db)

        # Artistas
        if not db.query(Artist).count():
            artists = [
                Artist(name="Ana Luna",    slug="ana-luna",    specialty="Blackwork, Geométrico",
                       bio="Especialista en diseños geométricos y blackwork de gran formato."),
                Artist(name="Marco Rivas", slug="marco-rivas", specialty="Realismo, Retrato",
                       bio="15 años tatuando realismo fotográfico y retrato."),
                Artist(name="Sofía Vega",  slug="sofia-vega",  specialty="Acuarela, Fine Line",
                       bio="Trazo delicado, acuarelas y fine line."),
            ]
            db.add_all(artists); db.commit()
            print(f"✅ {len(artists)} artistas creados")

        # Galería de prueba (sin imágenes reales — usan placeholders)
        if not db.query(GalleryItem).count():
            samples = [
                (TattooStyle.BLACKWORK,   TattooSize.MEDIANO, BodyZone.BRAZO,    True),
                (TattooStyle.REALISMO,    TattooSize.GRANDE,  BodyZone.ESPALDA,  True),
                (TattooStyle.GEOMETRICO,  TattooSize.PEQUENO, BodyZone.ANTEBRAZO,False),
                (TattooStyle.TRADICIONAL, TattooSize.MEDIANO, BodyZone.PECHO,    False),
                (TattooStyle.ACUARELA,    TattooSize.PEQUENO, BodyZone.HOMBRO,   True),
                (TattooStyle.FINELINE,    TattooSize.PEQUENO, BodyZone.MANO,     False),
                (TattooStyle.BLACKWORK,   TattooSize.GRANDE,  BodyZone.PIERNA,   False),
                (TattooStyle.REALISMO,    TattooSize.MEDIANO, BodyZone.PANTORRILLA, False),
                (TattooStyle.GEOMETRICO,  TattooSize.MEDIANO, BodyZone.COSTILLAS,False),
            ]
            for i, (style, size, zone, feat) in enumerate(samples, 1):
                db.add(GalleryItem(
                    title        = f"Ejemplo #{i}",
                    image_url    = f"/assets/placeholders/tattoo-{i}.jpg",
                    thumbnail_url = f"/assets/placeholders/tattoo-{i}-thumb.jpg",
                    alt_text     = f"Tatuaje {style.value} en {zone.value}",
                    style        = style, size = size, body_zone = zone,
                    is_featured  = feat,
                    artist_id    = ((i - 1) % 3) + 1,
                ))
            db.commit()
            print(f"✅ {len(samples)} items de galería creados")

    finally:
        db.close()


if __name__ == "__main__":
    main()
