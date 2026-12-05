# -*- coding: utf-8 -*-
"""docs/05_VALOR_Y_MODELO_NEGOCIO.md: propuesta de valor, modelo de ingresos y reglas de negocio."""

# Costo estimado de una generación de plan (tokens supuestos: 6,000 de entrada y 3,000 de salida)
TOK_IN, TOK_OUT = 6000, 3000
PRECIOS = {  # USD por 1M tokens (Gemini API, nivel pago: referencia para escalar; el MVP usa el nivel gratuito)
    "Gemini 2.5 Flash": (0.30, 2.50),
    "Gemini 3.x Flash (precio introductorio hasta el 31/12/2026)": (0.75, 3.75),
}

def costo(pin, pout):
    return TOK_IN * pin / 1e6 + TOK_OUT * pout / 1e6

def md():
    filas_costo = "\n".join(
        f"| {m} | ${p[0]:.2f} / ${p[1]:.2f} | ${costo(*p):.4f} | ${5*costo(*p):.3f} |" for m, p in PRECIOS.items())
    peor = max(costo(*p) for p in PRECIOS.values())
    # Escenario ilustrativo
    activos, conv, ticket, comision = 100, 0.15, 150, 0.10
    trabajos = int(activos * conv)
    ing_com = trabajos * ticket * comision
    aliados, semanas, precio_ad = 10, 2, 20
    ing_ads = aliados * semanas * precio_ad
    gen_mes = 10  # generaciones de IA por usuario al mes
    costo_ia = activos * gen_mes * peor
    return f"""
# 05 · Propuesta de Valor y Modelo de Negocio

Proyecto **Rumbo** · Iteración 1A · Responde a las dos observaciones del profesor: **«¿qué valor le vas a dar a ese negocio?»** y **«¿cómo lo rentabilizan?»**.
Estado: **pendiente de VISTO BUENO**.

## 1. El problema, con datos
| Dato | Fuente | Implicancia para Rumbo |
|---|---|---|
| En 2024 el Perú tuvo **2.3 millones de mipymes**; el **94.4% son microempresas** y más del **85%** se dedica a comercio y servicios | Ministerio de la Producción (Produce), vía El Peruano | El segmento objetivo es masivo y está concentrado en comercio y servicios, como la repostería |
| La informalidad alcanzó al **86.5% de las mypes** en 2025 (83.8% en 2019) | ComexPerú, vía Gestión | La mayoría no accede a asesoría formal ni a programas que exigen RUC |
| Cerca de **7 de cada 10** trabajadores tienen empleo informal | INEI (EPEN) | Rumbo no debe exigir RUC ni datos tributarios para dar valor |

**Conclusión:** hay millones de microemprendedores que necesitan decidir precio, producto, canal y promoción, y que no pueden pagar un consultor ni tienen formación en marketing. Rumbo automatiza ese diagnóstico.

## 2. ¿Cuál es el valor del producto?
**En una frase:** Rumbo le dice a un microemprendedor **dónde está parado frente a su competencia cercana, qué cambiar primero y cuánto invertir este mes**, en minutos y gratis. Además, le conecta con los proveedores que necesita para ejecutarlo.

### 2.1 Lienzo de propuesta de valor: emprendedor (cliente principal)
| Trabajos del cliente | Dolores | Alegrías esperadas |
|---|---|---|
| Conseguir sus primeras ventas o más clientes frecuentes | No sabe marketing ni análisis de competencia | Un plan claro de 4 semanas |
| Poner precios que le dejen margen | Poco capital: miedo a «quemar» dinero en anuncios | Saber cuánto invertir sin arriesgar su capital |
| Decidir dónde y cómo promocionarse | La asesoría profesional es cara y lenta | Ver su avance contra una meta |

| Aliviadores de dolor (Rumbo) | Creadores de alegría (Rumbo) |
|---|---|
| Diagnóstico automático: radar de competencia, posicionamiento y 4P (EP-03) | Plan con objetivo, estrategias y cronograma, aprobado en un ciclo «¿te parece?» (EP-04) |
| Tope de inversión según su capital (RN-03) | Recomendación de inversión por canal con retorno estimado (HU-015) |
| Lenguaje simple y onboarding ≤ 5 min (RNF-11) | Megaprompt para crear contenido con cualquier IA (EP-05) y aliados para ejecutar (EP-07) |

### 2.2 Valor para el aliado (cliente que paga)
- **Clientes calificados:** llegan emprendedores que ya tienen un plan aprobado y un presupuesto definido. No son curiosos.
- **Visibilidad segmentada:** sus anuncios solo se muestran al rubro y la zona que eligió.
- **Pago por resultado:** solo paga comisión cuando cierra un trabajo (RN-01).

### 2.3 Valor frente a las alternativas
| Criterio | Hacerlo solo | Consultor o agencia | Chatbot de IA genérico | **Rumbo** |
|---|---|---|---|---|
| Usa datos de la competencia cercana real | No | Sí (manual) | No | **Sí (automático)** |
| Dice cuánto invertir según su capital | No | Sí | Sin datos del negocio | **Sí (RN-03)** |
| Costo para el emprendedor | S/ 0 | Alto | Bajo | **S/ 0** |
| Seguimiento contra la meta | No | A veces | No | **Sí (HU-019)** |
| Conecta con proveedores | No | A veces | No | **Sí (marketplace)** |
| Insumo reutilizable en otras IA | No | No | — | **Sí (megaprompt)** |

### 2.4 Cómo se demuestra el valor (métricas)
- **El plan sirve:** B-05 (utilidad percibida ≥ 4.0) y A-03 (aprobación del plan ≥ 60%).
- **Se usa:** A-05 (exportación del megaprompt) y B-06 (intención de uso mensual).
- **Genera resultados:** A-16 (avance real contra la meta del plan).

## 3. Modelo de ingresos (¿cómo se rentabiliza?)
Es un **marketplace de dos lados**. El emprendedor (lado de la demanda) usa Rumbo **gratis**: eso atrae volumen. Los **aliados** (lado de la oferta) pagan por dos vías.

| Fuente de ingreso | Quién paga | Cuándo | Regla |
|---|---|---|---|
| **Comisión** sobre trabajos cerrados en el marketplace | Aliado | Al marcar un trabajo como cerrado (HU-021) | RN-01 |
| **Anuncios patrocinados** | Aliado | Al publicar un paquete semanal (HU-022) | RN-02 |

### 3.1 Escenario ilustrativo mensual (supuestos a validar, no es una proyección)
| Concepto | Supuesto | Resultado |
|---|---|---|
| Emprendedores activos | {activos} | — |
| Conversión al marketplace (A-06) | {int(conv*100)}% → {trabajos} trabajos | — |
| Ticket promedio por trabajo | S/ {ticket} (ejemplo de la pantalla 18) | — |
| **Ingreso por comisión** | {int(comision*100)}% × {trabajos} × S/ {ticket} | **S/ {ing_com:,.0f}** |
| **Ingreso por anuncios** | {aliados} aliados × {semanas} semanas × S/ {precio_ad} | **S/ {ing_ads:,.0f}** |
| **Ingreso total** | | **S/ {ing_com+ing_ads:,.0f} al mes** |
| Costo de IA | {activos} usuarios × {gen_mes} generaciones × ${peor:.4f} (peor caso de la tabla RN-04) | **USD 0 en el MVP** (nivel gratuito de la Gemini API, ADR-013). Con el nivel pago: ≈ USD {costo_ia:,.0f} al mes |
| Hosting y BD | Planes Free (ADR-009 a ADR-016) | USD 0 |

El costo variable de IA por usuario es de centavos de dólar, frente a ingresos en soles por cada trabajo cerrado. El margen depende de la conversión al marketplace (A-06): **esa es la métrica clave del negocio.**

## 4. Reglas de negocio
| ID | Regla | Valor propuesto | Sustento |
|---|---|---|---|
| RN-01 | Comisión sobre el monto de cada trabajo cerrado, cobrada al aliado. Sin trabajo cerrado no hay comisión | **10%** | Los grandes marketplaces de servicios cobran bastante más: Upwork retuvo cerca de 18.7% de su volumen en el año fiscal 2025 y Fiverr, 27.7% (comisión fija de 20% al vendedor más una tarifa al comprador). Rumbo empieza en la mitad de la comisión de Fiverr al vendedor porque en el MVP **no procesa pagos ni ofrece garantía de pago**, los tickets son pequeños y necesita atraer aliados |
| RN-02 | Anuncio patrocinado: paquete semanal por categoría y distrito, aprobado por el admin, máximo 2 por pantalla | **Mínimo S/ 20 por 7 días** | En Meta, la referencia práctica para empezar es de alrededor de US$ 1 diario. TikTok exige más de US$ 20 diarios por grupo de anuncios, lo que es inalcanzable para un microproveedor. Rumbo se ubica en la franja baja, comparable a Meta, con audiencia ya segmentada |
| RN-03 | Inversión mensual recomendada = **el menor entre el presupuesto declarado y el 20% del capital disponible**. Si hay ventas registradas, se muestra como referencia el 7% al 10% de las ventas | **Tope 20% del capital** | La SBA de EE. UU. recomienda 7% a 8% de los ingresos brutos para pequeñas empresas (con margen neto de 10% a 12%), y en etapas de construcción de marca el comercio minorista llega a 20% de las ventas. Como el emprendedor recién empieza y no tiene historial de ventas, el tope se aplica sobre el capital. El ejemplo de las pantallas (S/ 280 de S/ 1,500 = 19%) ya cumple la regla |
| RN-04 | Generaciones y regeneraciones del plan por usuario al día | **5** | Costo estimado por generación ({TOK_IN:,} tokens de entrada y {TOK_OUT:,} de salida) en el nivel pago de la Gemini API: ver la tabla de abajo. 5 generaciones al día cuestan menos de USD 0.10 por usuario en el peor caso. En el MVP el costo es 0 (nivel gratuito); el límite evita abuso y protege la cuota diaria |
| RN-05 | Los anuncios y aliados patrocinados **nunca** modifican el análisis ni el plan, y siempre llevan la etiqueta «Patrocinado» | Obligatoria | Protege la confianza en la recomendación. Va en línea con el principio de autenticidad de la publicidad (D. Leg. 1044, Ley de Represión de la Competencia Desleal) |
| RN-06 | Solo se exportan planes aprobados. El megaprompt no incluye datos personales | Obligatoria | ADR-006 y Ley N.° 29733 de protección de datos personales |
| RN-07 | El emprendedor no paga por usar Rumbo | S/ 0 | El lado de la demanda se subsidia para atraer volumen. Los ingresos vienen del lado de la oferta (RN-01 y RN-02) |

### Costo de IA por generación (RN-04)
| Modelo (Gemini API, nivel pago) | Entrada / salida por 1M tokens | Costo por generación | 5 generaciones |
|---|---|---|---|
{filas_costo}

## 5. Lean Canvas (resumen)
| Bloque | Contenido |
|---|---|
| Problema | No saben cómo posicionarse ni cuánto invertir; la asesoría es cara; no conocen a su competencia |
| Segmento | Microemprendedores de repostería en Lima (MVP). Usuarios tempranos: quienes venden por Instagram o WhatsApp y tienen menos de 1 año |
| Propuesta única de valor | «Tu plan de marketing, listo en minutos: sabe a quién te enfrentas, qué cambiar y cuánto invertir» |
| Solución | Escaneo de competencia + posicionamiento + 4P + plan + inversión + megaprompt + aliados |
| Canales | Ferias y grupos de emprendedores, alianzas con proveedores de insumos, contenido en redes |
| Ingresos | Comisión 10% (RN-01) + anuncios desde S/ 20 por semana (RN-02) |
| Costos | IA con la Gemini API (nivel gratuito en el MVP), hosting en planes Free, desarrollo (equipo) |
| Métricas clave | A-06 conversión al marketplace, A-03 aprobación del plan, B-05 utilidad percibida |
| Ventaja difícil de copiar | Datos acumulados de competencia y resultados por zona y rubro |
"""
