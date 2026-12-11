import math

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import Float32


class Monitor(Node):
    def __init__(self):
        super().__init__('monitor')
        self.distancia = 0.0      # metros acumulados
        self.anterior = None      # (x, y) del mensaje anterior

        # TODO A1: crea el publicador (Float32 en /monitor/distancia), la suscripcion a 'odom' (callback al_recibir_odom) y un timer de 0.5 s (callback publicar)
        self.pub = self.create_publisher(Float32, '/monitor/distancia', 10)
        self.sub = self.create_subscription(Odometry, '/odom', self.al_recibir_odom, 10)
        self.timer = self.create_timer(0.5, self.publicar)

    def al_recibir_odom(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        # TODO A2: suma a self.distancia lo que avanzo desde self.anterior y actualiza self.anterior
        if self.anterior is not None:
            dx = x - self.anterior[0]
            dy = y - self.anterior[1]
            self.distancia += math.hypot(dx, dy)
        self.anterior = (x, y)

    def publicar(self):
        # TODO A3: publica self.distancia como Float32 y muestrala en la terminal
        msg = Float32()
        msg.data = float(self.distancia)
        self.pub.publish(msg)
        self.get_logger().info(f'Distancia recorrida: {self.distancia:.2f} m')


def main():
    rclpy.init()
    nodo = Monitor()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    nodo.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()