import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
import serial

class GPSNode(Node):
    def __init__(self):
        super().__init__('gps_node')
        self.publisher_ = self.create_publisher(NavSatFix, '/gps/fix', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)

        # Inicializar GPS
        self.ser = serial.Serial('/dev/ttyAMA0', 9600, timeout=1)
        self.get_logger().info("GPS Node iniciado en /dev/ttyAMA0")

    def timer_callback(self):
        line = self.ser.readline().decode('ascii', errors='replace')
        if line.startswith('$GPGGA'):
            parts = line.split(',')
            if len(parts) >= 6:
                lat_raw = parts[2]
                lat_dir = parts[3]
                lon_raw = parts[4]
                lon_dir = parts[5]

                # Convertir correctamente
                lat = self.nmea_to_decimal(lat_raw, lat_dir, is_long=False)
                lon = self.nmea_to_decimal(lon_raw, lon_dir, is_long=True)

                # Crear mensaje NavSatFix
                msg = NavSatFix()
                msg.latitude = lat
                msg.longitude = lon
                msg.status.status = 0  
                msg.status.service = 1  
                self.publisher_.publish(msg)

                self.get_logger().info(f"GPS: Lat={lat}, Lon={lon}")

    @staticmethod
    def nmea_to_decimal(raw, direction, is_long=False):
        """
        Convierte NMEA ddmm.mmmm o dddmm.mmmm a decimal.
        """
        if not raw or raw == '':
            return 0.0

        # Separar grados y minutos
        if is_long:
            degrees = int(raw[:3])
            minutes = float(raw[3:])
        else:
            degrees = int(raw[:2])
            minutes = float(raw[2:])

        decimal = degrees + minutes / 60.0
        if direction in ['S', 'W']:
            decimal = -decimal
        return decimal

def main(args=None):
    rclpy.init(args=args)
    node = GPSNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
