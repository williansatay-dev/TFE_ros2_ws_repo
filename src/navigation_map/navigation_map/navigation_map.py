import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from std_msgs.msg import Float32, Float32MultiArray, Int32MultiArray 
import shapely.geometry as geom
import json
import os
import time


class NavigationMapNode(Node):

    def __init__(self):
        super().__init__('navigation_map_node')


        self.pub_alarm = self.create_publisher(Float32, '/alarm', 10)
        self.pub_stop = self.create_publisher(Float32, '/stop_signal', 10)

        self.sub_gps = self.create_subscription(
            NavSatFix,
            '/gps/fix',
            self.gps_callback,
            10
        )

        self.sub_spatial = self.create_subscription(
            Float32MultiArray,
            '/spatial',
            self.spatial_callback,
            10
        )

        self.sub_ai = self.create_subscription(
            Float32MultiArray,
            '/ai_right/classes',
            self.ai_callback,
            10
        )


        self.last_lat = None
        self.last_lon = None
        self.current_weeds = []
        self.regions = []
        self.prev_qr_position = None


        self.field_polygon = geom.Polygon([
            (2.018928, 41.278122),  # SW
            (2.018928, 41.278482),  # NW
            (2.019408, 41.278482),  # NE
            (2.019408, 41.278122)   # SE
        ])

# PARA PROBAR EL STOP DEL GEOFENCING 
# 	  (2.019149, 41.278379),  # 1
#     (2.019158, 41.278450),  # 2
#     (2.019646, 41.278436),  # 3
#     (2.019642, 41.278217)   # 4

        #  ARCHIVO DE LOG
        self.log_file = os.path.join(os.path.expanduser("~"), "navigation_map_log.json")
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w") as f:
                f.write("")

        self.get_logger().info("Navigation Map Node inicializado y listo para logging.")

    #  CALLBACK GPS
    def gps_callback(self, msg: NavSatFix):
        self.last_lat = msg.latitude
        self.last_lon = msg.longitude

        self.get_logger().info(f"GPS actual: Lat {self.last_lat}, Lon {self.last_lon}")

        point = geom.Point(self.last_lon, self.last_lat)  #lon, lat

        alarm = Float32()
        stop = Float32()

        if not self.field_polygon.contains(point):
            self.get_logger().warn("ROBOT FUERA DEL CAMPO — Enviando alarma y STOP")
            alarm.data = 1.0
            stop.data = 1.0
        else:
            alarm.data = 0.0
            stop.data = 0.0

        self.pub_alarm.publish(alarm)
        self.pub_stop.publish(stop)

    #  CALLBACK DETECCIÓN DE MALEZAS

    def ai_callback(self, msg: Float32MultiArray):
        weed_list = list(msg.data)
        if any(v == 1.0 for v in weed_list):
            self.current_weeds.append(weed_list)


    #  CALLBACK SPATIAL (X,Y,ROT,ACC,UTURN)

    def spatial_callback(self, msg: Float32MultiArray):
        if len(msg.data) < 5:
            self.get_logger().error("Mensaje /spatial incompleto!")
            return

        X, Y, ROT, ACC, UTURN = msg.data

        if X == 0.0 and Y == 0.0:
            return

        current_qr = (X, Y)

        if self.prev_qr_position is not None and current_qr != self.prev_qr_position:
            region = {
                "from": list(self.prev_qr_position),
                "to": list(current_qr),
                "weeds": self.current_weeds.copy(),
                "gps": {"lat": self.last_lat, "lon": self.last_lon},
                "timestamp": time.time()
            }

            self.regions.append(region)
            self.save_region(region)

            self.get_logger().info(
                f"Zona añadida entre {self.prev_qr_position} → {current_qr} "
                f"con {len(self.current_weeds)} malezas detectadas."
            )

            self.current_weeds.clear()

        self.prev_qr_position = current_qr


    #  GUARDAR REGIONES EN JSON

    def save_region(self, region):
        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(region) + "\n")
        except Exception as e:
            self.get_logger().error(f"Error guardando región: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = NavigationMapNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()