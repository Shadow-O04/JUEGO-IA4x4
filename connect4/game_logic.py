import copy
import math
import random

# Constantes del juego

FICHA_JUGADOR = 1
FICHA_IA = 2# Constantes del tablero
VACIO = 0
FILAS = 6
COLUMNAS = 7
LONGITUD_VENTANA = 4# Profundidad para el algoritmo de la IA(dificultad normal)

class Conecta4:
    # Inicializar el juego
    def __init__(self):
        self.filas = FILAS
        self.columnas = COLUMNAS
        self.tablero = [[VACIO for _ in range(self.columnas)] for _ in range(self.filas)]
    # Reiniciar el juego
    def reiniciar(self):
        self.tablero = [[VACIO for _ in range(self.columnas)] for _ in range(self.filas)]
    # Realizar un movimiento
    def hacer_movimiento(self, columna, ficha, tablero=None):
        if tablero is None:
            tablero = self.tablero
        for r in range(self.filas-1, -1, -1):
            if tablero[r][columna] == VACIO:
                tablero[r][columna] = ficha
                return True
        return False
    # Verificar si una ubicación es válida
    def ubicacion_valida(self, columna, tablero=None):
        if tablero is None:
            tablero = self.tablero
        return tablero[0][columna] == VACIO
    
    # Obtener la siguiente fila disponible en una columna
    def siguiente_fila_disponible(self, columna, tablero=None):
        if tablero is None:
            tablero = self.tablero
        for r in range(self.filas-1, -1, -1):
            if tablero[r][columna] == VACIO:
                return r
        return None

    def movimiento_ganador(self, ficha, tablero=None):
        if tablero is None:
            tablero = self.tablero
        # Comprobación horizontal
        for r in range(self.filas):
            for c in range(self.columnas-3):
                if all(tablero[r][c+i] == ficha for i in range(4)):
                    return True
        # Comprobación vertical
        for c in range(self.columnas):
            for r in range(self.filas-3):
                if all(tablero[r+i][c] == ficha for i in range(4)):
                    return True
        # Comprobación diagonal positiva (\)
        for r in range(self.filas-3):
            for c in range(self.columnas-3):
                if all(tablero[r+i][c+i] == ficha for i in range(4)):
                    return True
        # Comprobación diagonal negativa (/)
        for r in range(3, self.filas):
            for c in range(self.columnas-3):
                if all(tablero[r-i][c+i] == ficha for i in range(4)):
                    return True
        return False
    # Obtener todas las ubicaciones válidas
    def ubicaciones_validas(self, tablero=None):
        if tablero is None:
            tablero = self.tablero
        return [c for c in range(self.columnas) if self.ubicacion_valida(c, tablero)]
    # Verificar si el nodo es terminal
    def es_nodo_terminal(self, tablero=None):
        if tablero is None:
            tablero = self.tablero
        return self.movimiento_ganador(FICHA_JUGADOR, tablero) or self.movimiento_ganador(FICHA_IA, tablero) or len(self.ubicaciones_validas(tablero)) == 0

    # Evaluar una ventana de 4 posiciones
    def evaluar_ventana(self, ventana, ficha):
        puntuacion = 0
        ficha_opp = FICHA_JUGADOR if ficha == FICHA_IA else FICHA_IA
        if ventana.count(ficha) == 4:
            puntuacion += 100
        elif ventana.count(ficha) == 3 and ventana.count(VACIO) == 1:
            puntuacion += 5
        elif ventana.count(ficha) == 2 and ventana.count(VACIO) == 2:
            puntuacion += 2
        if ventana.count(ficha_opp) == 3 and ventana.count(VACIO) == 1:
            puntuacion -= 4
        return puntuacion

    # Evaluar la posición del tablero
    def evaluar_posicion(self, tablero, ficha):
        puntuacion = 0
        # Puntuar la columna central
        centro = [tablero[r][self.columnas//2] for r in range(self.filas)]
        cuenta_centro = centro.count(ficha)
        puntuacion += cuenta_centro * 3
        # Evaluación horizontal
        for r in range(self.filas):
            fila_array = [tablero[r][c] for c in range(self.columnas)]
            for c in range(self.columnas-3):
                ventana = fila_array[c:c+LONGITUD_VENTANA]
                puntuacion += self.evaluar_ventana(ventana, ficha)
        # Evaluación vertical
        for c in range(self.columnas):
            col_array = [tablero[r][c] for r in range(self.filas)]
            for r in range(self.filas-3):
                ventana = col_array[r:r+LONGITUD_VENTANA]
                puntuacion += self.evaluar_ventana(ventana, ficha)
        # Evaluación diagonal positiva (\)
        for r in range(self.filas-3):
            for c in range(self.columnas-3):
                ventana = [tablero[r+i][c+i] for i in range(LONGITUD_VENTANA)]
                puntuacion += self.evaluar_ventana(ventana, ficha)
        # Evaluación diagonal negativa (/)
        for r in range(self.filas-3):
            for c in range(self.columnas-3):
                ventana = [tablero[r+3-i][c+i] for i in range(LONGITUD_VENTANA)]
                puntuacion += self.evaluar_ventana(ventana, ficha)
        return puntuacion

    def minimax_alfa_beta(self, tablero, profundidad, alpha, beta, maximizador):
        ubicaciones = self.ubicaciones_validas(tablero)
        es_terminal = self.es_nodo_terminal(tablero)
        # Caso base
        if profundidad == 0 or es_terminal:
            if es_terminal:
                # Evaluar el nodo terminal
                if self.movimiento_ganador(FICHA_IA, tablero):
                    # IA ha ganado
                    return (None, 100000000000000)
                # Jugador ha ganado
                elif self.movimiento_ganador(FICHA_JUGADOR, tablero):
                    # Jugador ha ganado
                    return (None, -10000000000000)
                else:
                    return (None, 0)
            else:
                return (None, self.evaluar_posicion(tablero, FICHA_IA))
        # Minimax con poda alfa-beta (turno de la IA)
        if maximizador:
            valor = -math.inf
            mejor_columna = random.choice(ubicaciones)
            # Explorar todas las ubicaciones válidas
            for columna in ubicaciones:
                # Simular el movimiento
                fila = self.siguiente_fila_disponible(columna, tablero)
                # Crear una copia temporal del tablero para simular el movimiento
                tablero_temp = copy.deepcopy(tablero)
                tablero_temp[fila][columna] = FICHA_IA
                # Llamada recursiva
                nuevo_valor = self.minimax_alfa_beta(tablero_temp, profundidad-1, alpha, beta, False)[1] # Obtener el valor de la llamada recursiva
                
                # Actualizar el mejor valor y columna si es necesario
                if nuevo_valor > valor:
                    valor = nuevo_valor
                    mejor_columna = columna
                # Poda alfa-beta
                alpha = max(alpha, valor)
                # Cortar la exploración si el valor alfa es mayor o igual que beta
                if alpha >= beta:
                    break
            return mejor_columna, valor
        
        # Turno del jugador (minimizador)
        else:
            valor = math.inf
            mejor_columna = random.choice(ubicaciones)
            
            # Explorar todas las ubicaciones válidas
            for columna in ubicaciones:
                
                # Simular el movimiento
                fila = self.siguiente_fila_disponible(columna, tablero)
                tablero_temp = copy.deepcopy(tablero)
                tablero_temp[fila][columna] = FICHA_JUGADOR
                # Llamada recursiva
                nuevo_valor = self.minimax_alfa_beta(tablero_temp, profundidad-1, alpha, beta, True)[1]
                if nuevo_valor < valor:
                    valor = nuevo_valor
                    mejor_columna = columna
                # Poda alfa-beta
                beta = min(beta, valor)
                if alpha >= beta:
                    break
            return mejor_columna, valor

    # Método para imprimir el tablero (para depuración)
    def imprimir_tablero(self, tablero=None):
        if tablero is None:
            tablero = self.tablero
        for r in tablero:
            print(r)

# Prueba rápida del módulo
if __name__ == '__main__':
    # Prueba rápida del módulo
    g = Conecta4()
    # Simular algunos movimientos
    g.hacer_movimiento(3, FICHA_JUGADOR)
    g.hacer_movimiento(3, FICHA_IA)
    g.imprimir_tablero()