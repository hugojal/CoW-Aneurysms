# Análisis de las simulaciones de Fluent y resultados de ParaView

Carpeta generada el 24/11/2026 con `tools/postproc/paraview_videos_por_modelo.py`. Los datos salen de los archivos ya exportados de Fluent en `models/<M>/4_results/paraview/` (volumen `.vtu` con la velocidad y pared `.vtp` con el WSS). No hacen falta los `.cas.h5`/`.dat.h5` originales de Fluent, que no están incluidos en el repo.

## 1. Qué hay en cada carpeta

```
results/paraview_videos_y_capturas/
  LEEME_ANALISIS.md          este archivo
  resumen_todos.csv          valores en la zona del aneurisma, un modelo y sitio por fila
  log_pvbatch.txt            registro local de ejecución (no se sube)
  comparacion/               imágenes lado a lado para comparar (H1 | H2 | sin aneurisma | con aneurisma)
  <MODELO>/                  H1, H2, D1_R, D1_A, D2_R, D2_A
    <MODELO>_resumen.txt     los mismos valores, explicados
    capturas/
      <M>_01_WSS_pared_global.png          WSS en todo el Círculo de Willis (0-16 Pa)
      <M>_02_streamlines_global.png        líneas de corriente desde las 3 entradas (0-0.8 m/s)
      <M>_<sitio>_03_streamlines_zona.png  líneas de corriente en la zona del aneurisma (0-0.6 m/s)
      <M>_<sitio>_04_corte_velocidad.png   plano de corte por la zona, velocidad + flechas
      <M>_<sitio>_05_WSS_zona.png          WSS en la pared de la zona (0-16 Pa)
    video/
      <M>_<sitio>_flujo.mp4                el vídeo del flujo atravesando la zona del aneurisma (1-4 MB, el que se sube a GitHub)
      <M>_<sitio>_flujo.avi                el mismo vídeo sin comprimir (55-90 MB, solo en local)
      frames_<sitio>/f_000..059.png        sus fotogramas (solo en local; sirven para montar otro vídeo o un GIF)
```

**Sitios:**
- **d1**: ICA izquierda. Es donde está el aneurisma de D1, unos 11 mm antes del final de la ICA. En H1 y H2 la vista se centra en el final de la ICA izquierda.
- **d2**: bifurcación de la MCA derecha, donde está el aneurisma de D2.

Los sanos (H1, H2) tienen los dos sitios. D1_A y D1_R solo tienen d1, y D2_A y D2_R solo d2. El modelo R se ve con **la misma cámara, las mismas semillas y la misma escala de colores** que su modelo A, así que se pueden comparar directamente.

**Vídeos:** se suelta un "pulso" de partículas cada 25 ms y se reproduce 100 veces más lento, en bucle. La simulación es **estacionaria**, así que el vídeo enseña cómo se transporta la sangre por el campo de velocidad fijo. **No es un latido.** Si lo enseñáis en clase, conviene decirlo.

Para volver a generarlo todo, haz doble clic en `tools/postproc/lanzar_paraview_videos.bat`. Para hacer solo algunos modelos, pásale sus nombres: `lanzar_paraview_videos.bat H2 D1_A`. Tarda unos 2-3 minutos por modelo y deja un registro en `log_pvbatch.txt`.

> **GitHub:** los vídeos **MP4** (1-4 MB) sí se suben al repo. El `.gitignore` de esta carpeta solo excluye los `.avi` originales (55-90 MB, por encima del límite de 50 MB del repo) y los fotogramas sueltos. Si volvéis a generar los vídeos con el `.bat`, ParaView solo sabe escribir `.avi` en este ordenador: hay que convertirlos a MP4 (por ejemplo con `ffmpeg -i X.avi -c:v libx264 -crf 20 -pix_fmt yuv420p X.mp4`) antes de subirlos.

## 2. Análisis de la configuración de Fluent

Datos sacados de `models/<M>/3_fluent-setup/*_summary_*.json` y del transcript de D1_A.

| Ajuste | Valor |
|---|---|
| Solver | pressure-based, **estacionario**, **laminar**, acoplado, 2.º orden |
| Sangre | **Carreau** (μ0 = 0.056 Pa·s, μ∞ = 0.0035 Pa·s, λ = 3.313 s, n = 0.3568), ρ = 1060 kg/m³ |
| Entradas | ICA izq., ICA der. y basilar: **9.9 mL/s en total**, repartidos por área, perfil parabólico |
| Salidas | presión 0 Pa (gauge) en todas |
| Paredes | rígidas, no-slip |
| Convergencia | residuos < 1e-5 (D1_A: iteración 85) |

**¿Es razonable el régimen laminar?** Con v ≈ 0.25 m/s, D ≈ 4.5 mm y μ ≈ 0.0035 Pa·s sale Re = ρvD/μ ≈ 340. Está muy por debajo de la transición, así que sí.

### Comprobaciones por modelo

| Modelo | Caudal (mL/s) | Desequilibrio de masa (kg/s) | Entradas % (BA / ICA I / ICA D) | WSS medio pared (Pa) | WSS máx. (Pa) | p media pared (Pa) | Calidad ortogonal mín. |
|---|---|---|---|---|---|---|---|
| H1 | 9.90 | 5e-10 | 34 / 33 / 33 | 7.33 | 68 | 1054 | 0.110 |
| H2 | 9.90 | 5e-10 | 19 / 37 / 44 | 4.45 | 53 | 737 | 0.120 |
| D1_A | 9.90 | 4e-09 | 8 / 52 / 40 | 5.31 | 79 | 917 | **0.022** |
| D1_R | 9.90 | 3e-09 | 8 / 52 / 40 | 5.33 | 79 | 914 | 0.100 |
| D2_A | 9.90 | 2e-09 | 23 / 35 / 42 | 4.19 | 70 | 507 | **0.004** |
| D2_R | 9.90 | 5e-10 | 23 / 35 / 42 | 4.21 | 72 | 506 | **0.003** |

Reparto en las salidas (% del caudal):

| Modelo | ACA | MCA izq. | MCA der. | PCA izq. | PCA der. |
|---|---|---|---|---|---|
| H1 | 23.1 | 20.9 | 19.7 | 19.2 | 17.1 |
| H2 | 33.5 | 24.7 | 11.8 | 12.9 | 17.2 |
| D1_A | 25.3 | 34.7 | 28.0 | 6.0 | 6.1 |
| D1_R | 25.3 | 34.8 | 27.8 | 6.0 | 6.1 |
| D2_A | 21.0 | 23.6 | 28.1 | 16.1 | 11.2 |
| D2_R | 20.7 | 23.6 | 28.6 | 16.1 | 11.1 |

### Qué se concluye

1. **Las simulaciones están bien convergidas.** La masa se conserva (el desequilibrio es menos de una millonésima del caudal) y los residuos bajan de 1e-5.
2. **A y R son casi idénticos a escala global.** El caudal, el WSS medio, la presión y el reparto en las salidas difieren menos de un 1-2 %. Es lo esperado: quitar el aneurisma solo cambia el flujo **localmente**. También confirma que la reconstrucción no ha alterado el resto del modelo.
3. **El reparto por área no es fisiológico.** Al repartir el caudal según el área de cada entrada, D1 manda solo un 8 % por la basilar, H1 un 34 % y H2 un 19 %. Eso cambia cuánto flujo llega a cada zona (por ejemplo, D1 tiene PCA de solo un 6 %). Es una limitación a mencionar.
4. **La calidad de malla es justa en D2_A, D2_R y D1_A.** Su calidad ortogonal mínima queda por debajo de 0.1, y en D2 incluso de 0.01. Son pocas celdas (sobre todo en las capas prismáticas, donde la relación de aspecto llega a 520-660), pero los valores **locales** de WSS hay que tomarlos con cuidado. No hay estudio de independencia de malla. Los máximos de WSS de un solo facet (53-79 Pa) también son poco fiables por lo mismo.
5. **La presión es relativa.** Los 500-1000 Pa son presión gauge respecto a las salidas a 0 Pa, no la presión arterial real.

## 3. Lo que se ve en ParaView (zona del aneurisma)

Valores medidos en una **esfera de 4 mm de radio** centrada en la zona (en D1 y D2, el centro del saco; en los sanos, la bifurcación). El "WSS medio" es la media por celda de pared, **no ponderada por área**. Por eso no coincide exactamente con el área-promedio de Fluent ni con la Tabla 3 del informe, que mide el ápex. Los "nodos lentos" son el % de nodos con |v| < 0.05 m/s; incluyen muchos nodos pegados a la pared (no-slip), así que sirven para **comparar entre modelos**, no como valor absoluto.

| Modelo | Sitio | WSS medio zona (Pa) | WSS mín. zona (Pa) | Velocidad media zona (m/s) | Nodos lentos (%) |
|---|---|---|---|---|---|
| H1 | d1 | 11.08 | 0.30 | 0.163 | 44 |
| H2 | d1 | 5.52 | 0.68 | 0.108 | 45 |
| **D1_R** | d1 | 5.52 | 0.08 | 0.117 | 40 |
| **D1_A** | d1 | **2.77** | **0.01** | **0.056** | **72** |
| H1 | d2 | 15.87 | 0.39 | 0.213 | 37 |
| H2 | d2 | 9.70 | 0.10 | 0.158 | 44 |
| **D2_R** | d2 | 11.79 | 0.20 | 0.197 | 31 |
| **D2_A** | d2 | **5.20** | 0.14 | **0.120** | **38** |

**D1 (aneurisma lateral en la ICA izquierda).** Con el aneurisma, la zona tiene la mitad de WSS (2.8 frente a 5.5 Pa) y la mitad de velocidad, y el 72 % de los nodos van lentos. En las capturas 03 y 04 y en el vídeo se ve el chorro de la ICA pasando por el cuello, mientras dentro del saco **el flujo recircula despacio** (azul oscuro). El WSS (captura 05) es alto en el cuello y muy bajo en la cúpula.

**D2 (aneurisma en la bifurcación de la MCA derecha).** Pasa algo parecido: el WSS medio de la zona baja de 11.8 a 5.2 Pa y la velocidad de 0.20 a 0.12 m/s. El vídeo muestra el **chorro que entra en el saco** desde la arteria madre, gira dentro y sale hacia las ramas hijas. La pared del saco tiene WSS bajo y la de las ramas, alto.

**Comparación con los sanos.** En la bifurcación de la MCA derecha, los sanos (H1 y H2) y D2_R tienen un WSS alto y parecido (10-16 Pa). Eso coincide con lo que dice el informe: un WSS alto en el sitio aparece tanto en sanos como en el paciente, así que **por sí solo no distingue** dónde se forma el aneurisma. Lo que sí distingue claramente al modelo con aneurisma es la zona de flujo lento y WSS bajo **dentro del saco**. Eso es una consecuencia del aneurisma ya formado, no tiene por qué ser su causa.

**Limitaciones:** flujo estacionario (sin latido), paredes rígidas, salidas a 0 Pa, reparto de entradas por área, calidad de malla justa en D1_A y D2 y solo 4 anatomías. Describen patrones de estos modelos; no permiten hablar de causas ni de umbrales clínicos.
