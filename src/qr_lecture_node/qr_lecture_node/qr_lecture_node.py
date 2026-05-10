import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray

from cv_bridge import CvBridge
import cv2
import numpy as np
from pyzbar.pyzbar import decode


class QRLectureNode(Node):
    def __init__(self):
        super().__init__('qr_lecture_node')

        # Suscripción a la cámara
        self.subscription = self.create_subscription(
            Image,
            '/camera_right/image_raw',
            self.image_callback,
            10
        )

        # Publicador de datos espaciales: X, Y, ROT, ACC, UTURN
        self.publisher_ = self.create_publisher(
            Float32MultiArray,
            '/spatial',
            10
        )

        self.bridge = CvBridge()
        self.get_logger().info("QR Lecture Node initialized.")

    def image_callback(self, msg):
        try:
            # Convertir ROS Image a OpenCV
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            decoded_qrs = decode(frame)

 
            if not decoded_qrs:
                msg_out = Float32MultiArray()
                msg_out.data = [0.0, 0.0, 0.0, 0.0, 0.0]  # X, Y, ROT, ACC, UTURN
                self.publisher_.publish(msg_out)
                return

            # Procesar el primer QR detectado
            qr = decoded_qrs[0]
            raw_data = qr.data.decode('utf-8').strip()
            self.get_logger().info(f"QR detectado RAW: {raw_data}")

            # Parseo del QR
            campos = raw_data.split(";")
            data_dict = {}

            for c in campos:
                if ":" in c:
                    k, v = c.split(":")
                    data_dict[k.strip()] = v.strip()

            try:
                ID = int(data_dict.get("ID", -1))
                X = float(data_dict.get("X", 0.0))
                Y = float(data_dict.get("Y", 0.0))
                ROT = float(data_dict.get("ROT", 0.0))
            except:
                self.get_logger().warning("Error interpretando campos del QR.")
                return


            #LOS codigos QR han de tener la información para realizar las maniobras
            # ACC = 1 solo si ID == 1000
            ACC = 1.0 if ID == 1000 else 0.0

            # UTURN = 1 solo si ID == 2000
            UTURN = 1.0 if ID == 2000 else 0.0

            # Publicación final
            msg_out = Float32MultiArray()
            msg_out.data = [X, Y, ROT, ACC, UTURN]
            self.publisher_.publish(msg_out)

            self.get_logger().info(
                f"Publicando spatial: X={X}, Y={Y}, ROT={ROT}, ACC={ACC}, UTURN={UTURN}"
            )

            # Dibujar el QR sobre el frame
            pts = qr.polygon
            if pts:
                pts = [(p.x, p.y) for p in pts]
                cv2.polylines(frame, [np.array(pts)], True, (0, 255, 0), 2)

            cv2.imshow("QR Detection", frame)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f"Error en image_callback: {str(e)}")


def main(args=None):
    rclpy.init(args=args)
    node = QRLectureNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        cv2.destroyAllWindows()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
