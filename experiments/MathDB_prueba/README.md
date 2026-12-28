# Cuándo cambia una desigualdad al modificar un árbol

Piloto independiente para discutir una posible contribución a MathDB · 26 de diciembre de 2026

El archivo **MathDB_comparacion.html** funciona en local con JavaScript. Incluye versión en inglés, que se puede abrir directamente añadiendo `#en` a la dirección. El selector contiene las 248 comparaciones de dimensión y las 9 de energía.

Los ejemplos de partida son contribuciones de terceros. La búsqueda, el análisis y el código se desarrollaron con asistencia de IA. No hay revisión académica externa, verificación formal en Lean ni garantía de novedad bibliográfica.

## Qué se calculó

Un árbol T(a,b,c) consiste en tres caminos de a, b y c aristas que solo comparten un extremo, el centro. Tomamos 1 ≤ a ≤ b ≤ c. Hay n = a + b + c + 1 vértices. Este triple ordenado determina el árbol hasta isomorfismo, pues el único vértice de grado tres identifica el centro. Hay 27.353 triples entre 4 y 100 vértices, ambos incluidos. Quedan fuera los árboles con otros grados o con varios vértices de ramificación.

En ambas preguntas se usa el camino Pₙ del mismo tamaño como referencia. Las comparaciones evalúan desigualdades en instancias concretas. Que un árbol satisfaga una desigualdad no demuestra la conjetura universal.

| n | Formas | Superan al camino en dimensión | No se deducen de otra por recorte |
|---:|---:|---:|---:|
| 9 | 5 | 1 | 1 |
| 27 | 56 | 14 | 6 |
| 28 | 61 | 4 | 1 |
| 29 | 65 | 1 | 1 |
| 63 | 320 | 3 | 3 |
| 81 | 533 | 137 | 39 |
| 82 | 547 | 59 | 10 |
| 83 | 560 | 26 | 18 |
| 84 | 574 | 3 | 3 |

En los demás tamaños de la muestra no se superó al camino en dimensión. En energía ISI hubo nueve casos, en tamaños 7, 9, 11, 13, 15, 17 y 19. Ningún árbol de la muestra superó ambas cotas. Esto último es una observación finita.

## Cómo reproducirlo

Se puede leer la demo sin instalar nada. Para comprobar los archivos incluidos bastan Python 3.10 o posterior y su biblioteca estándar. Desde la carpeta descomprimida, con las aserciones habilitadas, ejecuta

```sh
python3 small.py
python3 control.py
python3 verify.py
python3 audit.py
python3 build.py
```

La ruta corta comprueba las colocaciones, los signos de los intervalos guardados, la coincidencia entre tablas y las transformaciones. Vuelve a enumerar los casos pequeños seleccionados. Para repetir todas las búsquedas y calcular los intervalos desde cero en Linux o macOS se necesita además GCC o Clang con C++17 y NumPy. Se probó con Python 3.12 y NumPy 2.3.5. En una copia de la carpeta, dado que se regeneran los CSV, ejecuta

```sh
python3 -m pip install numpy
sh run.sh
```

Si usas Clang puedes ejecutar `CXX=clang++ sh run.sh`. El intérprete de comandos genera ejecutables temporales y los borra al salir. Los archivos de resultados se regeneraron desde cero en una carpeta separada y los CSV coincidieron byte por byte en el entorno de prueba. Otra biblioteca numérica podría sugerir extremos de intervalo distintos. Lo decisivo son los signos certificados.

## 1. Dimensión equidistante y recorte

Sea U el conjunto de vértices sin observador. Es admisible si para cada par distinto de U existe un vértice fuera de U equidistante de ambos. Sea q(T) el máximo tamaño de U. Entonces eqdim(T) = n − q(T). Un subconjunto de U sigue siendo admisible, por lo que encontrar una solución de tamaño k y excluir todas las de k+1 certifica la optimalidad.

El [teorema 13 del preprint de González, Hernando y Mora](https://arxiv.org/pdf/2107.10805) da q(Pₙ) = r(⌈n/2⌉), donde r(m) es el máximo tamaño de un subconjunto de 1,…,m sin progresiones aritméticas de tres términos distintos. Véanse [Dybizbański, 2012](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v19i2p15/pdf/) y [OEIS A065825](https://oeis.org/A065825). Los umbrales de 16 y 17 elementos son 41 y 51. De ahí que q(Pₙ) valga 16 entre n = 81 y n = 100. El cálculo principal obtiene también esos valores directamente sobre los caminos.

La conjetura 14 del preprint pregunta si eqdim(T) ≤ eqdim(Pₙ) para todo árbol de n vértices. El ejemplo de nueve vértices T(1,3,4), la comprobación de tamaños pequeños y el argumento de paridad y puntos medios ya aparecen en la aportación de Gauss at Ox Quarter a [MathDB #351395](https://mathdb.com/p/351395/tree-equidistant-dimension-conjecture). La ficha la etiqueta como pendiente de verificación. Aquí se reproduce y se amplía el cálculo sin modificar esa ficha.

**Regla de recorte.** Sea H el árbol que queda al eliminar una hoja de T. Cualquier U admisible en H sigue siéndolo en T al observar la hoja añadida, porque las distancias anteriores no cambian. Así q(H) ≤ q(T). Si q(T) < q(Pₙ) y q(Pₙ) = q(Pₙ₋₁), tenemos q(H) < q(Pₙ₋₁). La misma regla se puede usar al revés para heredar una colocación que cumple la cota. Es válida para cualquier árbol. La enumeración aquí solo recorre la familia definida arriba.

**Ejemplo.** T(5,9,14) tiene q = 7 y el camino de 29 vértices admite 8. Al recortar una hoja se obtienen T(4,9,14), T(5,8,14) o T(5,9,13). Al recortar dos hay otras seis formas. Todas superan la dimensión del camino porque este mantiene q = 8 hasta 27. En 26 el camino baja a 7. T(2,9,14) empata con él. Una excepción en tamaño par es por tanto compatible con la observación anterior sobre ramas de longitud uno. En esa familia especial, retirar dicha rama deja un camino, y en tamaño par el camino de referencia conserva q tras la eliminación.

**Qué significa 82.** Entre las 248 excepciones hay 82 que no se obtienen recortando otra excepción observada con el mismo q del camino. Las demás se deducen de al menos una de esas 82. La cifra depende de la regla y del intervalo elegido. No implica que haya 82 mecanismos matemáticos diferentes. Con otra regla se podrían necesitar menos casos iniciales.

**Comparación con una regla sencilla.** Para los 12.871 triples de 82 a 100 vértices ya disponemos de la tabla de 81 y de q de cada camino. El camino más largo del árbol tiene n−a vértices. Cuando q(Pₙ₋ₐ) = q(Pₙ), observar los demás vértices basta para demostrar la cota. Esto cubre 6.985 casos. Si además se conserva una colocación para cada subárbol previamente resuelto, se pueden cubrir 12.771. Se necesitaron 100 búsquedas completas, de las que 88 dieron un fallo. El segundo algoritmo comprobó desde cero los 27.353 signos. Este tramo se escogió sabiendo que el valor del camino era constante. Estos recuentos excluyen el trabajo inicial y el coste de copiar y verificar cada colocación. No son una medida de aceleración en tiempo ni una predicción para otras conjeturas.

## 2. Verificadores y archivos

- **spiders.cpp** calcula distancias por búsqueda en anchura y optimiza U por ramificación y poda de 4 a 81. Los vértices en U deben estar en una sola clase de paridad, porque un par de colores opuestos no tiene testigo. Para cada par de un color se prohíbe incluirlo junto con todos sus testigos si estos tienen ese mismo color. El programa comprueba que las restricciones usadas tienen tamaño dos o tres. Para n ≤ 10 también excluye soluciones mayores sin usar paridad.
- **spiders.csv** incluye los óptimos y un U por árbol. El centro es 0. Se numeran primero los vértices de la rama a desde el centro hacia fuera, luego los de b y los de c. En los caminos se empieza por un extremo.
- **extend.cpp** y **extend.csv** usan las filas de 81 como base. De 82 a 100 se guardan las colocaciones heredadas y las calculadas por búsqueda. Las primeras bastan para verificar la desigualdad y pueden ser subóptimas. Se indica qué rama se acortó, con índices 0, 1, 2. Las filas con a = b = 0 corresponden al camino.
- **midpoint.cpp** usa la geometría del árbol para decidir si alguna clase de paridad admite un conjunto de tamaño q(Pₙ). Si el punto medio de un par tiene grado dos, es el único testigo posible. Cuando es el centro, hay una rama libre y el centro o su vecino en ella estará observado por paridad. Basta prohibir triples de un mismo color con un punto medio no central. El programa ordena por profundidad, ya que el punto medio de dos vértices distintos tiene profundidad estrictamente menor que la del extremo más profundo. Busca soluciones sin reutilizar las de otro árbol. **midpoint.csv** contiene las dos respuestas booleanas. Ambos métodos comparten la definición matemática y la reducción por paridad. La coincidencia es una comprobación cruzada entre implementaciones.
- **small.py** y **small.csv** enumeran directamente todos los subconjuntos de cada color en los tamaños determinantes para 13 ejemplos, calculando distancias por ramas. En T(4,8,15) y T(4,7,16) hay 6.006 candidatos de tamaño ocho en cada caso. Pasan cero y seis, respectivamente. Ambos tienen 28 vértices y diámetro 23.
- **verify.py** valida las colocaciones y los intercambios. **pruning.csv** simula la regla de reutilización de 4 a 81 después de calcular todas las respuestas. **pairs.csv** contiene el subconjunto de comparaciones de esos tamaños. **audit.py** comprueba el conjunto completo contra los valores publicados para el camino y produce **sizes.csv**, **deletions.csv** y **contrasts.csv**. **targets.txt** es la entrada de la segunda búsqueda y se regenera mediante `python3 audit.py prepare`.
- **build.py** y **view.html** generan la demo bilingüe a partir de las tablas. Abre **MathDB_comparacion.html** para usarla.

## 3. Qué significa cambiar lo mínimo

Los grados son un 3, tres 1 y el resto 2. Todo grafo simple conexo con esta secuencia tiene n−1 aristas y es un árbol de tres ramas. El diámetro es b+c. Fijados n y el diámetro, a también queda fijado. Se enumeran todas las opciones de b entre a y ⌊(b+c)/2⌋ y se toma una que cumpla la cota y minimice la variación absoluta de b. En un empate se toma el b menor.

Esta distancia cuenta transferencias de un único vértice terminal entre las dos ramas más largas. En dimensión, 150 de los 248 casos permiten una transferencia y los otros 98 requieren entre dos y once. El máximo se alcanza en T(1,39,40) al compararlo con T(1,28,51). Otra operación da otra distancia. Para mover d unidades se puede intercambiar una cola de d+1 aristas con otra de una arista usando un intercambio de dos aristas, que preserva incluso el grado de cada etiqueta. En **contrasts.csv**, la columna switch_abce registra cuatro etiquetas a,b,c,e. Se quitan ab y ce y se añaden ae y cb. Se comprueba la conectividad, la secuencia de grados etiquetada y la forma de destino. El uso de intercambios tiene precedentes como [Jaume et al.](https://arxiv.org/abs/2004.11164).

## 4. Segunda desigualdad y prueba de imposibilidad

La [conjetura 1 de Hafeez y Farooq](https://arxiv.org/pdf/1905.03948) propone, entre otras cosas, que el camino maximiza la energía ISI. Se comprueba únicamente esa parte. Shivam Patel ya aportó T(2,2,2) y una familia infinita a [MathDB #342665](https://mathdb.com/p/342665/the-extremal-inverse-sum-indegree-energy-conjecture-for-tree). La familia que se enumera aquí tiene un solo vértice de grado tres.

Para aristas uv, la matriz simétrica S tiene entradas d(u)d(v)/(d(u)+d(v)). Las demás son cero. La energía es la suma de valores absolutos de sus autovalores. **energy.py** usa NumPy para sugerir intervalos. Con la escala de 6.000.000, la matriz tiene entradas enteras. Para cada extremo t se cuentan los pivotes negativos de tI−6.000.000 S al eliminar cada rama desde la hoja. La recurrencia de determinantes de una cadena es Dₖ = tDₖ₋₁ − w²Dₖ₋₂. Los signos de los cocientes sucesivos y del complemento de Schur central dan por inercia el número exacto de autovalores por encima de t. Si un pivote es cero se rechaza el extremo.

Por bipartición el espectro es simétrico. El número de autovalores positivos es el tamaño de un emparejamiento máximo. En la expansión del determinante de un árbol solo contribuyen puntos fijos y transposiciones disjuntas, y todos los términos de un mismo tamaño de emparejamiento tienen igual signo y pesos positivos al cuadrado. La multiplicidad de cero es por tanto n menos el doble del máximo. En las ramas, ese máximo suma las partes enteras de las semilongitudes y añade uno si alguna longitud es impar, aprovechando el centro. Se suman los intervalos positivos con su multiplicidad y se duplica la suma. En **energy.csv** cada extremo entero se divide por la columna denominator. Ninguna decisión se tomó redondeando un autovalor.

Ocho de los nueve árboles permiten una pareja con iguales grados y diámetro. En T(2,2,2), n = 7 y diámetro 4 obligan a a = 2 y b+c = 4 con b,c ≥ 2. Solo existe ese triple. Al permitir diámetro 5 aparece T(1,2,3) por debajo del camino. Esta imposibilidad se demuestra sin fijar un presupuesto de búsqueda.

## 5. Tercer caso y límites de la idea

La contribución a [MathDB #382342](https://mathdb.com/p/382342/the-chemical-antiregular-graph-conjecture-for-total-sigma-ir) ya da el grafo inicial y los recuentos por grado. Se estudia la extensión conjeturada del [teorema 9](https://arxiv.org/pdf/2411.01530) al exponente fijo 1/2. Al sumar sobre todos los pares la raíz de la diferencia absoluta de grados, el valor queda determinado por la secuencia de grados. Es imposible invertir la desigualdad conservándola, aunque cambie la forma del grafo.

**control.py** reproduce el caso de siete vértices y sustituye la arista {1,2} por {1,7}. Mantiene ocho aristas, diámetro tres, conectividad y grado máximo cuatro. La suma pasa de 6+5√2+6√3 a 10+6√2+2√3. El valor de referencia 8+6√2+4√3 está entre ambas. El programa comprueba los signos mediante cotas enteras de las raíces. Es una prueba puntual, separada de la enumeración de árboles.
