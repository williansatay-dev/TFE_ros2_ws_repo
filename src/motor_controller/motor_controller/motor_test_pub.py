import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import time

class MotorTestPublisher(Node):
    def __init__(self):
        super().__init__('motor_test_pub')
        self.publisher_ = self.create_publisher(String, '/motor/cmd', 10)
        self.commands = [
            ("speed:70", 1),
            ("forward", 2),
            ("left", 2),
            ("right", 2),
            ("backward", 2),
            ("stop", 1)
        ]
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.index = 0

    def timer_callback(self):
        if self.index >= len(self.commands):
            self.get_logger().info("Secuencia de prueba finalizada")
            rclpy.shutdown()
            return

        cmd, delay = self.commands[self.index]
        msg = String()
        msg.data = cmd
        self.publisher_.publish(msg)
        self.get_logger().info(f"Publicado: {cmd}")
        self.index += 1
        # Ajusta el timer para que espere 'delay' segundos antes del siguiente comando
        self.timer.cancel()
        self.timer = self.create_timer(delay, self.timer_callback)


def main(args=None):
    rclpy.init(args=args)
    node = MotorTestPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
