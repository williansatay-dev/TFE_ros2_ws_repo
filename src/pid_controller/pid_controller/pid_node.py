import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

class PIDNode(Node):
    def __init__(self):
        super().__init__('pid_node')
        self.subscription = self.create_subscription(
            Float32,
            '/ai_front/error',
            self.listener_callback,
            10)
        self.publisher_ = self.create_publisher(Float32, '/pid/output', 10)

        # Parámetros PID
# Ajuste del PID
# Kp = 1.0 a 2.0
# Ki = 0.0 - 0.3
# Kd = 0.1 a 0.4
        self.kp = 2
        self.ki = 0.0
        self.kd = 0.0
        self.prev_error = 0.0
        self.integral = 0.0
    def listener_callback(self, msg):
        error = msg.data
        self.integral += error
        derivative = error - self.prev_error
        output = self.kp*error + self.ki*self.integral + self.kd*derivative
        self.prev_error = error

        # Publicar el valor regulado
        self.publisher_.publish(Float32(data=output))

def main(args=None):
    rclpy.init(args=args)
    node = PIDNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
