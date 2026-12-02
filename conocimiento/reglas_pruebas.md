# Reglas de selección de pruebas de hipótesis

Basadas en los temas del portafolio del curso (pruebas t, F, chi-cuadrada, proporciones,
ANOVA) y en la skill de prueba de hipótesis desarrollada en la materia.

## Paso 1. Tipo de variable respuesta
- Numérica continua (medias) -> tabla A.
- Categórica (conteos o proporciones) -> tabla B.
- Varianzas (comparar variabilidad) -> tabla C.

## Tabla A. Respuesta numérica
| Situación | Prueba recomendada | Tamaño del efecto |
|---|---|---|
| 1 grupo contra un valor de referencia | t de una muestra | d de Cohen |
| 2 grupos independientes | t de Welch (por defecto; no supone varianzas iguales) | g de Hedges |
| 2 mediciones pareadas de los mismos sujetos | t pareada | d de las diferencias |
| 3 o más grupos independientes | ANOVA de un factor; si las varianzas difieren, ANOVA de Welch; comparaciones posteriores con Tukey o Games-Howell | eta cuadrada |
| 2 grupos con normalidad dudosa y n < 30 por grupo | Mann-Whitney U | r = Z / raíz(n) |
| Pareadas con normalidad dudosa y n < 30 | Wilcoxon de rangos con signo | r |
| 3 o más grupos con normalidad dudosa | Kruskal-Wallis | épsilon cuadrada |

Supuestos: independencia (por diseño), normalidad aproximada por grupo (Shapiro-Wilk y
gráfica; con n >= 30 por grupo el teorema central del límite la vuelve menos crítica),
valores atípicos (regla de 1.5 x RIC). Levene se reporta pero no cambia la elección
de Welch.

## Tabla B. Respuesta categórica
| Situación | Prueba recomendada | Tamaño del efecto |
|---|---|---|
| 1 proporción contra un valor | z de una proporción (o binomial exacta si n·p < 10) | diferencia de proporciones |
| 2 proporciones independientes (p. ej., A/B test) | z de dos proporciones | diferencia de proporciones o razón |
| Asociación entre dos variables categóricas | chi-cuadrada de independencia | V de Cramér |
| Frecuencias observadas contra una distribución esperada | chi-cuadrada de bondad de ajuste | w de Cohen |
| Tabla 2x2 con frecuencias esperadas < 5 | exacta de Fisher | razón de momios |

## Tabla C. Varianzas
| Situación | Prueba recomendada |
|---|---|
| 2 varianzas con datos normales | F de dos varianzas |
| 2 o más varianzas, normalidad dudosa | Levene centrada en la mediana (Brown-Forsythe) |

## Reglas generales
- Fijar alfa antes de analizar (por defecto 0.05) y el tipo de prueba (bilateral salvo justificación previa).
- Rechazar H0 si p < alfa. No rechazar H0 no prueba que H0 sea cierta.
- Reportar siempre: estadístico, grados de libertad, valor p, intervalo de confianza de la diferencia y tamaño del efecto.
- La significancia no equivale a importancia práctica; una asociación no implica causalidad.
- Si se hacen muchas comparaciones, ajustar (Bonferroni o Holm).
- Datos con mediciones repetidas en el tiempo, variables de conteo con sobredispersión o diseños con varios factores requieren modelos que están fuera de este asesor (ANOVA de medidas repetidas, GLM): indicar que se consulte al profesor.
