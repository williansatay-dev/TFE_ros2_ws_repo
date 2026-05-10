import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, UInt8
from smbus import SMBus
import time

MPU_ADDR = 0x68
PWR_MGMT_1 = 0x6B
GYRO_ZOUT_H = 0x47

class IMUTurnNode(Node):
    def __init__(self):
        super().__init__('imu_turn_node')

        self.yaw_pub = self.create_publisher(Float32, '/imu/yaw', 10)
        self.event_pub = self.create_publisher(UInt8, '/imu/turn_event', 10)

        self.bus = SMBus(1)
        self.bus.write_byte_data(MPU_ADDR, PWR_MGMT_1, 0x00)
        time.sleep(0.1)

        self.offset_z = self.calibrate_gyro()

        self.yaw = 0.0
        self.last_time = time.time()
        self.event_sent_90 = False
        self.event_sent_180 = False

        self.timer = self.create_timer(0.01, self.update)

        self.get_logger().info("IMU Turn Node iniciado")
    def read_word(self, reg):
        high = self.bus.read_byte_data(MPU_ADDR, reg)
        low = self.bus.read_byte_data(MPU_ADDR, reg + 1)
        value = (high << 8) | low
        if value >= 0x8000:
            value = -((65535 - value) + 1)
        return value

    def calibrate_gyro(self):
        self.get_logger().info("Calibrando giroscopio... NO MOVER")
        time.sleep(2)
        offset = 0
        for _ in range(500):
            offset += self.read_word(GYRO_ZOUT_H)
            time.sleep(0.002)
        offset /= 500
        self.get_logger().info(f"Offset gyro Z: {offset}")
        return offset

    def update(self):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now

        gz_raw = self.read_word(GYRO_ZOUT_H) - self.offset_z
        gz = gz_raw / 131.0  # deg/s

        self.yaw += gz * dt
        self.yaw = (self.yaw + 180) % 360 - 180

        # Publicar yaw
        self.yaw_pub.publish(Float32(data=self.yaw))

        # Detectar eventos
        if abs(self.yaw) >= 85 and not self.event_sent_90:
            self.event_pub.publish(UInt8(data=1))
            self.event_sent_90 = True

        if abs(self.yaw) >= 175 and not self.event_sent_180:
            self.event_pub.publish(UInt8(data=2))
            self.event_sent_180 = True

def main(args=None):
    rclpy.init(args=args)
    node = IMUTurnNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()