
from django.core.management.base import BaseCommand
from django.db import transaction

from inventario.models import CategoriaProducto, Marca, Producto


class Command(BaseCommand):
    help = "Crea un catálogo amplio de productos de demostración para RG Beauty."

    @transaction.atomic
    def handle(self, *args, **options):

        created_counts = {
            "categorias": 0,
            "marcas": 0,
            "productos": 0,
        }

        # --------------------------------------------------
        # 1. CATEGORÍAS
        # --------------------------------------------------

        categories_data = (
            (
                "Demo - Cuidado facial",
                "Productos destinados a la limpieza, hidratación y tratamiento de la piel del rostro.",
            ),
            (
                "Demo - Cuidado capilar",
                "Productos para limpieza, hidratación, reparación y mantenimiento del cabello.",
            ),
            (
                "Demo - Maquillaje",
                "Productos cosméticos para maquillaje facial, labios y ojos.",
            ),
            (
                "Demo - Cuidado corporal",
                "Productos para hidratación, limpieza y cuidado general de la piel del cuerpo.",
            ),
            (
                "Demo - Protección solar",
                "Productos diseñados para proteger la piel frente a la exposición solar.",
            ),
            (
                "Demo - Manicure y pedicure",
                "Productos para el cuidado, decoración y mantenimiento de uñas.",
            ),
            (
                "Demo - Accesorios de belleza",
                "Herramientas y accesorios utilizados en rutinas de belleza y cuidado personal.",
            ),
            (
                "Demo - Perfumería",
                "Fragancias y productos aromáticos para uso personal.",
            ),
        )

        categories = {}

        for name, description in categories_data:
            categories[name], created = CategoriaProducto.objects.get_or_create(
                nombre=name,
                defaults={
                    "descripcion": description,
                    "activo": True,
                },
            )

            created_counts["categorias"] += int(created)

        # --------------------------------------------------
        # 2. MARCAS
        # --------------------------------------------------

        brands_data = (
            (
                "Demo - Botánica",
                "Marca especializada en productos cosméticos elaborados con extractos de origen vegetal.",
            ),
            (
                "Demo - Esencia",
                "Marca enfocada en productos de higiene, hidratación y cuidado personal.",
            ),
            (
                "Demo - Color",
                "Marca dedicada a cosméticos decorativos y productos de maquillaje.",
            ),
            (
                "Demo - Aura",
                "Marca de cuidado facial con productos orientados a diferentes necesidades de la piel.",
            ),
            (
                "Demo - Vital Hair",
                "Marca especializada en tratamientos, shampoo y acondicionadores capilares.",
            ),
            (
                "Demo - Bella Skin",
                "Marca de cosmética corporal y productos de hidratación.",
            ),
            (
                "Demo - SunCare",
                "Marca enfocada en protección solar y cuidado de la piel frente al sol.",
            ),
            (
                "Demo - Nail Studio",
                "Marca especializada en esmaltes, herramientas y accesorios para uñas.",
            ),
            (
                "Demo - Pure Aroma",
                "Marca dedicada a fragancias y productos aromáticos.",
            ),
            (
                "Demo - Beauty Tools",
                "Marca de accesorios y herramientas para rutinas de belleza.",
            ),
        )

        brands = {}

        for name, description in brands_data:
            brands[name], created = Marca.objects.get_or_create(
                nombre=name,
                defaults={
                    "descripcion": description,
                    "activo": True,
                },
            )

            created_counts["marcas"] += int(created)

        # --------------------------------------------------
        # 3. PRODUCTOS
        # --------------------------------------------------

        products = (

            # CUIDADO FACIAL
            (
                "DEMO-001",
                "Crema hidratante de aloe vera",
                "Demo - Cuidado facial",
                "Demo - Botánica",
                "Crema facial de textura ligera con extracto de aloe vera. "
                "Ideal para complementar la rutina diaria de hidratación.",
            ),
            (
                "DEMO-002",
                "Limpiador facial de té verde",
                "Demo - Cuidado facial",
                "Demo - Aura",
                "Limpiador facial de uso diario diseñado para retirar impurezas "
                "y residuos acumulados durante la jornada.",
            ),
            (
                "DEMO-003",
                "Sérum facial de vitamina C",
                "Demo - Cuidado facial",
                "Demo - Aura",
                "Sérum cosmético de textura ligera para incorporar a rutinas "
                "de cuidado facial durante la mañana.",
            ),
            (
                "DEMO-004",
                "Agua micelar desmaquillante",
                "Demo - Cuidado facial",
                "Demo - Esencia",
                "Solución micelar para retirar maquillaje y residuos de la piel "
                "sin necesidad de utilizar productos de limpieza adicionales.",
            ),
            (
                "DEMO-005",
                "Mascarilla facial de arcilla",
                "Demo - Cuidado facial",
                "Demo - Botánica",
                "Mascarilla cosmética de arcilla para complementar tratamientos "
                "de limpieza y cuidado facial.",
            ),
            (
                "DEMO-006",
                "Contorno de ojos hidratante",
                "Demo - Cuidado facial",
                "Demo - Bella Skin",
                "Crema de aplicación localizada para el cuidado de la delicada "
                "zona del contorno de ojos.",
            ),

            # CUIDADO CAPILAR
            (
                "DEMO-007",
                "Shampoo nutritivo",
                "Demo - Cuidado capilar",
                "Demo - Vital Hair",
                "Shampoo de limpieza capilar para cabello seco o dañado. "
                "Pensado para complementar rutinas de nutrición.",
            ),
            (
                "DEMO-008",
                "Acondicionador de coco",
                "Demo - Cuidado capilar",
                "Demo - Botánica",
                "Acondicionador con extracto de coco para facilitar el "
                "desenredado y mejorar la suavidad del cabello.",
            ),
            (
                "DEMO-009",
                "Mascarilla capilar reparadora",
                "Demo - Cuidado capilar",
                "Demo - Vital Hair",
                "Tratamiento capilar de uso periódico para complementar "
                "el cuidado de cabellos dañados.",
            ),
            (
                "DEMO-010",
                "Aceite capilar de argán",
                "Demo - Cuidado capilar",
                "Demo - Botánica",
                "Aceite cosmético para aplicación en medios y puntas. "
                "Ayuda a aportar brillo y suavidad al cabello.",
            ),
            (
                "DEMO-011",
                "Crema para peinar rizos",
                "Demo - Cuidado capilar",
                "Demo - Vital Hair",
                "Crema de peinado para cabello ondulado o rizado. "
                "Diseñada para facilitar el manejo y definición de los rizos.",
            ),
            (
                "DEMO-012",
                "Protector térmico capilar",
                "Demo - Cuidado capilar",
                "Demo - Esencia",
                "Producto de aplicación previa al uso de herramientas térmicas "
                "para complementar la protección del cabello.",
            ),

            # MAQUILLAJE
            (
                "DEMO-013",
                "Labial rosa mate",
                "Demo - Maquillaje",
                "Demo - Color",
                "Labial cosmético de tonalidad rosa con acabado mate. "
                "Presentación individual para uso personal.",
            ),
            (
                "DEMO-014",
                "Base de maquillaje natural",
                "Demo - Maquillaje",
                "Demo - Color",
                "Base de maquillaje de acabado natural para unificar "
                "visualmente el tono de la piel.",
            ),
            (
                "DEMO-015",
                "Máscara de pestañas negra",
                "Demo - Maquillaje",
                "Demo - Color",
                "Máscara de pestañas de color negro para complementar "
                "el maquillaje de ojos.",
            ),
            (
                "DEMO-016",
                "Paleta de sombras neutras",
                "Demo - Maquillaje",
                "Demo - Color",
                "Paleta de sombras con tonalidades neutras y cálidas "
                "para diferentes estilos de maquillaje.",
            ),
            (
                "DEMO-017",
                "Rubor compacto durazno",
                "Demo - Maquillaje",
                "Demo - Bella Skin",
                "Rubor compacto en tonalidad durazno para aportar color "
                "al maquillaje de mejillas.",
            ),
            (
                "DEMO-018",
                "Corrector de ojeras",
                "Demo - Maquillaje",
                "Demo - Color",
                "Corrector cosmético para disimular visualmente "
                "imperfecciones y unificar zonas específicas del rostro.",
            ),
            (
                "DEMO-019",
                "Delineador líquido negro",
                "Demo - Maquillaje",
                "Demo - Color",
                "Delineador líquido de color negro para realizar trazos "
                "y complementar el maquillaje de ojos.",
            ),
            (
                "DEMO-020",
                "Brillo labial transparente",
                "Demo - Maquillaje",
                "Demo - Esencia",
                "Brillo labial transparente para proporcionar un acabado "
                "luminoso sobre los labios.",
            ),

            # CUIDADO CORPORAL
            (
                "DEMO-021",
                "Crema corporal de karité",
                "Demo - Cuidado corporal",
                "Demo - Bella Skin",
                "Crema corporal de textura cremosa con manteca de karité "
                "para complementar la hidratación diaria.",
            ),
            (
                "DEMO-022",
                "Exfoliante corporal de azúcar",
                "Demo - Cuidado corporal",
                "Demo - Botánica",
                "Exfoliante cosmético corporal para complementar "
                "las rutinas periódicas de cuidado de la piel.",
            ),
            (
                "DEMO-023",
                "Gel de ducha de lavanda",
                "Demo - Cuidado corporal",
                "Demo - Esencia",
                "Gel de ducha perfumado para la limpieza diaria del cuerpo "
                "con una agradable fragancia a lavanda.",
            ),
            (
                "DEMO-024",
                "Loción corporal de vainilla",
                "Demo - Cuidado corporal",
                "Demo - Bella Skin",
                "Loción corporal de textura ligera y aroma a vainilla "
                "para el cuidado diario de la piel.",
            ),

            # PROTECCIÓN SOLAR
            (
                "DEMO-025",
                "Protector solar facial FPS 50",
                "Demo - Protección solar",
                "Demo - SunCare",
                "Protector solar facial de amplio espectro con FPS 50 "
                "para complementar la protección diaria frente al sol.",
            ),
            (
                "DEMO-026",
                "Protector solar corporal FPS 50",
                "Demo - Protección solar",
                "Demo - SunCare",
                "Protector solar corporal para utilizar durante actividades "
                "al aire libre y exposición solar.",
            ),
            (
                "DEMO-027",
                "Protector solar facial con color",
                "Demo - Protección solar",
                "Demo - SunCare",
                "Protector solar facial con pigmentación cosmética "
                "para combinar protección y cobertura ligera.",
            ),
            (
                "DEMO-028",
                "Bálsamo labial con protección solar",
                "Demo - Protección solar",
                "Demo - Esencia",
                "Bálsamo labial de uso diario con protección solar "
                "para complementar el cuidado de los labios.",
            ),

            # MANICURE Y PEDICURE
            (
                "DEMO-029",
                "Esmalte rojo clásico",
                "Demo - Manicure y pedicure",
                "Demo - Nail Studio",
                "Esmalte de uñas en tonalidad roja clásica "
                "para manicuras tradicionales.",
            ),
            (
                "DEMO-030",
                "Esmalte nude rosado",
                "Demo - Manicure y pedicure",
                "Demo - Nail Studio",
                "Esmalte de uñas en tonalidad nude rosada "
                "para acabados discretos y elegantes.",
            ),
            (
                "DEMO-031",
                "Base fortalecedora de uñas",
                "Demo - Manicure y pedicure",
                "Demo - Nail Studio",
                "Base cosmética para uñas utilizada como complemento "
                "en rutinas de manicura.",
            ),
            (
                "DEMO-032",
                "Aceite para cutículas",
                "Demo - Manicure y pedicure",
                "Demo - Botánica",
                "Aceite cosmético para aplicación localizada "
                "en la zona de las cutículas.",
            ),

            # ACCESORIOS
            (
                "DEMO-033",
                "Brocha profesional para rostro",
                "Demo - Accesorios de belleza",
                "Demo - Beauty Tools",
                "Brocha de maquillaje para aplicación y difuminado "
                "de productos cosméticos en el rostro.",
            ),
            (
                "DEMO-034",
                "Esponja difuminadora",
                "Demo - Accesorios de belleza",
                "Demo - Beauty Tools",
                "Esponja cosmética para aplicar y difuminar "
                "productos líquidos o cremosos.",
            ),
            (
                "DEMO-035",
                "Set de brochas de maquillaje",
                "Demo - Accesorios de belleza",
                "Demo - Beauty Tools",
                "Conjunto de brochas de diferentes tamaños "
                "para realizar distintas aplicaciones de maquillaje.",
            ),
            (
                "DEMO-036",
                "Lima de uñas profesional",
                "Demo - Accesorios de belleza",
                "Demo - Nail Studio",
                "Accesorio para dar forma y realizar el mantenimiento "
                "de las uñas durante la manicura.",
            ),

            # PERFUMERÍA
            (
                "DEMO-037",
                "Perfume floral femenino",
                "Demo - Perfumería",
                "Demo - Pure Aroma",
                "Fragancia de inspiración floral para uso personal "
                "con un perfil aromático suave.",
            ),
            (
                "DEMO-038",
                "Perfume amaderado unisex",
                "Demo - Perfumería",
                "Demo - Pure Aroma",
                "Fragancia unisex de inspiración amaderada "
                "para quienes prefieren aromas intensos.",
            ),
            (
                "DEMO-039",
                "Body splash de frutos rojos",
                "Demo - Perfumería",
                "Demo - Pure Aroma",
                "Bruma corporal perfumada con aroma inspirado "
                "en frutos rojos para uso diario.",
            ),
            (
                "DEMO-040",
                "Agua de colonia fresca",
                "Demo - Perfumería",
                "Demo - Pure Aroma",
                "Colonia de perfil aromático fresco para complementar "
                "la rutina diaria de cuidado personal.",
            ),
        )

        # --------------------------------------------------
        # 4. CREACIÓN DE PRODUCTOS
        # --------------------------------------------------

        for sku, name, category_name, brand_name, description in products:

            _, created = Producto.objects.get_or_create(
                sku=sku,
                defaults={
                    "nombre": name,
                    "categoria": categories[category_name],
                    "marca": brands[brand_name],
                    "descripcion": description,
                    "activo": True,
                    "archivado": False,
                },
            )

            created_counts["productos"] += int(created)

        # --------------------------------------------------
        # 5. RESUMEN
        # --------------------------------------------------

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                "Catálogo de demostración RG Beauty procesado correctamente."
            )
        )

        self.stdout.write(
            f"Categorías nuevas: {created_counts['categorias']}"
        )

        self.stdout.write(
            f"Marcas nuevas: {created_counts['marcas']}"
        )

        self.stdout.write(
            f"Productos nuevos: {created_counts['productos']}"
        )

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                f"Total de productos definidos: {len(products)}"
            )
        )
