# Comprobación de dos pares de grafos de MathDB

Nota de trabajo, 26 de diciembre de 2026. Cálculo y argumento desarrollados con asistencia de IA. No hay revisión académica externa ni certificación con Lean. Los ejemplos de partida se deben a [Gauss at Ox Quarter, MathDB 351395](https://mathdb.com/p/351395/tree-equidistant-dimension-conjecture) y [Myeongjin Kang, MathDB 355217, teorema 1](https://mathdb.com/pdf/2611.00041v1).

## Cómo reproducirlo

Se necesita Python 3.10 o posterior y un compilador C++17 con las funciones de bits de GCC o Clang. No se descargan paquetes. Desde la carpeta descomprimida, en un terminal de Linux o macOS, ejecuta

```sh
g++ -O3 -std=c++17 direct.cpp -o direct
./direct > direct.csv
python3 check.py
python3 pairs.py
```

OpenMP es opcional. Se usó para repartir tamaños entre núcleos. Si solo tienes Python, los dos últimos comandos verifican los testigos del CSV incluido, reconstruyen la comprobación aritmética para tamaños impares y recalculan los dos ejemplos pequeños y todos los intercambios. La comprobación de un testigo da una cota superior para la dimensión. Para reproducir la optimalidad por búsqueda en todos los árboles hace falta ejecutar también el programa de C++.

## Alcance de cada resultado

- **direct.csv** incluye 78 caminos y 1.560 árboles con una sola hoja añadida a un camino, de 4 a 81 vértices. La fila j = −1 representa el camino de n vértices. En las otras filas se parte del camino 0,…,n−2 y se añade el vértice n−1 como vecino de j. Se omiten extremos y reflejos. La columna unobserved da el conjunto U sin observadores. Cada pareja de U tiene que tener un testigo equidistante en el complemento.
- **direct.cpp** obtiene todas las distancias por búsqueda en anchura. Comprueba que las parejas de distinta paridad carecen de testigos, por lo que U está en un solo color. Para cada pareja del mismo color se calcula la lista completa de testigos. Si algún testigo tiene el otro color, ya está observado. En caso contrario se prohíbe incluir en U a la vez la pareja y todos sus testigos. El código interrumpe el cálculo si una restricción no admite el tamaño previsto. Maximiza U mediante ramificación y poda exhaustiva. La poda usa el máximo de vértices que quedan disponibles. Hasta n = 13 se buscan además soluciones mejores por enumeración de subconjuntos sin separar colores.
- **check.py** comprueba los 1.638 testigos con distancias calculadas por la fórmula elemental del árbol. Calcula desde cero los máximos sin progresiones aritméticas en intervalos de longitud 1 a 41, sin consultar la tabla en la búsqueda. Comprueba que coinciden con la publicación. Para los conjuntos de tamaño máximo prueba las dos ampliaciones descritas abajo. El resultado coincide con el cálculo directo en los 780 árboles de tamaño impar. El caso j = 3 se comprueba también en los tamaños pares. En n = 6 y 7 se usa su reflejo.
- **odd_extensions.csv** indica, para cada árbol impar, cuántos conjuntos óptimos admiten añadir el punto de ramificación y cuántos admiten añadir la hoja. **sets_31.csv** desglosa las 11 soluciones de tamaño 12 en [1,31]. Un 1 indica que la ampliación es válida.
- **fixed_j3.csv** aplica la fórmula de la nota a 6 ≤ n ≤ 245. Los valores más allá de n = 81 dependen de la tabla de [Dybizbański (2012), tablas 1–3 y §4](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v19i2p15/pdf/). Las columnas de búsqueda directa se dejan vacías allí. El valor n = 243 se deduce de la tabla, sin enumerar el árbol grande.
- **pairs.py** vuelve a calcular las dos comparaciones pequeñas desde las definiciones. En #351395 la desigualdad es eqdim(T) ≤ eqdim(P₉). En #355217 es la desigualdad estricta entre la dominación exteriormente conexa de G y de su grafo medio M(G). Se pide que el complemento del conjunto dominante sea no vacío y conexo. Los vértices de M(G) son los vértices y aristas de G. Se conectan vértices con aristas incidentes y pares de aristas con un extremo común.
- **swaps.csv** enumera, con etiquetas, los intercambios de dos aristas disjuntas que mantienen el grafo simple, conexo y con el mismo diámetro. Cada vértice conserva su grado. El resultado cambia en 6 de 17 intercambios y 14 de 22, respectivamente. Algunos grafos pueden ser isomorfos. Estos cocientes no miden el éxito sobre problemas nuevos.

## Derivación del criterio que usa check.py

Sea n = 2m+1, con vértices del camino numerados de 0 a 2m−1, hoja z unida a j y 1 ≤ j ≤ m−1 tras reflejar. Cada color del camino tiene m elementos. Dentro de cada color se numeran del 1 al m de izquierda a derecha. En estas coordenadas, r(m) es el tamaño máximo de un subconjunto sin progresión aritmética de tres términos distintos. Véase [González, Hernando y Mora, teorema 13 y conjetura 14 del preprint](https://arxiv.org/pdf/2107.10805).

En un árbol, si el punto medio de un par tiene grado dos, es el único testigo posible. Cuando el punto medio de dos vértices del camino es j, la hoja puede actuar como testigo. U siempre puede tener al menos r(m) vértices tomando un conjunto sin progresiones en un color del camino. Si U tiene el color de j, al quitar j queda un conjunto sin progresiones. Si tiene el de z, al quitar z también. Así, solo se puede ganar un vértice. Para ganar hay que partir de un conjunto máximo A y ampliarlo de una de estas dos maneras.

1. **Añadir j.** En su clase j tiene índice c = ⌊j/2⌋ + 1. Hace falta c fuera de A. Las progresiones centradas en c son inocuas porque z queda observado. En cambio, c no puede ser el extremo de una progresión con otros dos elementos de A. Esto equivale a exigir que 2x−c no pertenezca a A para todo x de A.
2. **Añadir z.** En el color opuesto al de j, sus dos vecinos sobre el camino tienen índices s y s+1 con s = ⌈j/2⌉. Para un vértice a la izquierda de j, z tiene el mismo efecto sobre el punto medio que el vecino derecho, de índice s+1. Para uno a la derecha actúa como el izquierdo, de índice s. Si el punto medio sin observar tiene índice x de A, el extremo problemático tiene índice 2x−(s+1) cuando x ≤ s y 2x−s cuando x > s. Se exige que en ambos casos el extremo quede fuera de A. Si el punto medio es j, está observado.

Si hay una ampliación, la dimensión vale n−r(m)−1. Si no hay ninguna, vale n−r(m). El camino requiere n−r(m+1). Por tanto, superar al camino exige y basta que r(m+1) = r(m)+1 y no haya ampliaciones. El criterio especial j = 3 de la nota se demuestra aparte, sin enumerar máximos.

## Límites

El programa no enuncia una clasificación de todos los árboles. La idea de relacionar caminos con progresiones es anterior a este análisis. Tampoco se reivindican como originales los ejemplos de nueve y ocho vértices, la noción de doble salto, ni el método de cambiar aristas. La prueba se ofrece para revisión. Toda atribución a una fuente se limita al resultado que esa fuente contiene.
