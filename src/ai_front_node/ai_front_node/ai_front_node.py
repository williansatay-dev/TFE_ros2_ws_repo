import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge
import cv2
import numpy as np

class AIFrontNode(Node):
    def __init__(self):
        super().__init__('ai_front_node')
        self.subscription = self.create_subscription(
            Image,
            '/camera_left/image_raw',
            self.image_callback,
            10)
        self.publisher_ = self.create_publisher(Float32, '/ai_front/error', 10)
        self.bridge = CvBridge()

    def image_callback(self, msg):
        # Convertir ROS Image a OpenCV
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # Procesar imagen
        processed_image, error = self.detectar_camino(cv_image)

        # Publicar error
        self.publisher_.publish(Float32(data=error))

        # Mostrar imagen
        cv2.imshow("Processed Image", processed_image)
        cv2.waitKey(1)

    def detectar_camino(self, img):
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        lower_green = np.array([30, 40, 40])
        upper_green = np.array([90, 255, 255])
        mask_green = cv2.inRange(hsv, lower_green, upper_green)
        mask_suelo = cv2.bitwise_not(mask_green)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        mask_suelo = cv2.morphologyEx(mask_suelo, cv2.MORPH_OPEN, kernel)
        mask_suelo = cv2.morphologyEx(mask_suelo, cv2.MORPH_CLOSE, kernel)

        h, w = mask_suelo.shape
        roi = mask_suelo[int(h * 0.5):h, :]

        M = cv2.moments(roi, binaryImage=True)
        cx, cy = None, None
        error = 0.0

        if M["m00"] > 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"]) + int(h * 0.5)
            center_image = w // 2
            error = float(cx - center_image) / center_image

        # Visualizacion
        resultado = img.copy()
        cv2.line(resultado, (w // 2, 0), (w // 2, h), (0, 255, 255), 2)
        if cx is not None:
            cv2.circle(resultado, (cx, cy), 8, (0, 0, 255), -1)

        return resultado, error

def main(args=None):
    rclpy.init(args=args)
    node = AIFrontNode()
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
