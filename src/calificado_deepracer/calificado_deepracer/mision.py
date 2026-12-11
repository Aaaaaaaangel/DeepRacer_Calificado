import json
import os

import rclpy
from rclpy.duration import Duration
from rclpy.parameter import Parameter
from geometry_msgs.msg import Twist

from lab2_deepracer.goal_to_goal import GoalToGoal


def cargar_parametros():
    ruta = os.path.join(os.environ.get('LAB_WS', '.'), 'mis_parametros.json')
    if not os.path.exists(ruta):
        raise SystemExit('No encuentro {}. Ejecuta primero: python3 herramientas/mis_parametros.py TU_CODIGO'
                         .format(ruta))
    with open(ruta) as f:
        return json.load(f)


class Mision(GoalToGoal):
    def __init__(self):
        self.p = cargar_parametros()
        super().__init__('mision')
        # Tus parametros personales reemplazan a los del goal-to-goal
        self.set_parameters([
            Parameter('v_max', value=float(self.p['v_max'])),
            Parameter('tolerancia', value=float(self.p['tolerancia'])),
            Parameter('distancia_freno', value=float(self.p['distancia_freno'])),
        ])
        self.inicio = self.get_clock().now()
        self.pausa_hasta = None          # instante hasta el que hay que esperar
        self.get_logger().info('Mision de {}: puntos {}'.format(self.p['codigo'], self.p['puntos']))

    def segundos(self):
        return (self.get_clock().now() - self.inicio).nanoseconds / 1e9

    def detener_carro(self):
        # Busca el publicador heredado de GoalToGoal (pub_cmd o pub) y publica Twist() vacio
        pub = getattr(self, 'pub_cmd', getattr(self, 'pub', None))
        if pub is not None:
            pub.publish(Twist())

    # ------------------------------------------------------------------ B1
    def definir_metas(self):
        # TODO B1: self.metas debe ser la lista de tus 3 puntos, como tuplas (x, y) en /odom
        if not hasattr(self, 'p'):
            self.p = cargar_parametros()
        self.metas = [(float(pt[0]), float(pt[1])) for pt in self.p['puntos']]

    # ------------------------------------------------------------------ B2
    def controlar(self):
        # TODO B2: llama a super().controlar() y detecta cuando self.indice aumenta (llego a un punto). Ahi: escribe el mensaje, para el carro y espera self.p['pausa'] segundos publicando Twist() vacio antes de seguir
        ahora = self.get_clock().now()
        if self.pausa_hasta is not None:
            if ahora < self.pausa_hasta:
                self.detener_carro()
                return
            self.pausa_hasta = None

        indice_anterior = self.indice
        super().controlar()

        if self.indice > indice_anterior:
            k = self.indice
            t = self.segundos()
            self.get_logger().info(f'Paquete {k} entregado en t = {t:.1f} s')
            self.detener_carro()
            self.pausa_hasta = self.get_clock().now() + Duration(seconds=float(self.p['pausa']))


def main():
    rclpy.init()
    nodo = Mision()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    # TODO B3: publica una orden de parar antes de cerrar (si no, el carro sigue con la ultima orden)
    nodo.detener_carro()
    nodo.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()