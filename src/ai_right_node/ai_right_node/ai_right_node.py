import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Int32MultiArray
from cv_bridge import CvBridge
from ultralytics import YOLO
import numpy as np
import os
import cv2

class AIRightNode(Node):
    def __init__(self):
        super().__init__('ai_right_node')

        # Suscripción al tópico de imágenes
        self.subscription = self.create_subscription(
            Image,
            '/camera_right/image_raw',   # tópico de la cámara
            self.image_callback,
            10
        )

        # Publicadores
        self.pub_image = self.create_publisher(Image, 'ai_right/detected', 10)
        self.pub_classes = self.create_publisher(Int32MultiArray, 'ai_right/classes', 10)

        # CvBridge para conversión ROS - OpenCV
        self.bridge = CvBridge()

        # Cargar modelo YOLOv8
        model_path = os.path.join(os.path.dirname(__file__), 'best.pt')
        self.model = YOLO(model_path)

        self.img_size = 320
        self.num_classes = 14

        self.get_logger().info("ai_right_node listo usando best.pt")

    def image_callback(self, msg):
        # Convertir ROS Image -> OpenCV
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # Ejecutar inferencia
        results = self.model.predict(frame, imgsz=self.img_size)

        # Vector de clases detectadas
        classes_array = np.zeros(self.num_classes, dtype=int)

        # Dibujar resultados
        annotated_frame = frame.copy()
        if results:
            annotated_frame = results[0].plot()  # dibuja las cajas
            for det in results[0].boxes:
                cls = int(det.cls[0])
                classes_array[cls] = 1

        # Publicar solo si hay detecciones
        if classes_array.sum() > 0:
            ros_img = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            self.pub_image.publish(ros_img)

            msg_classes = Int32MultiArray(data=classes_array.tolist())
            self.pub_classes.publish(msg_classes)

def main(args=None):
    rclpy.init(args=args)
    node = AIRightNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        cv2.destroyAllWindows()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
