import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class CameraLeftNode(Node):
    def __init__(self):
        super().__init__('camera_left')
        self.publisher_ = self.create_publisher(Image, 'camera_left/image_raw', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)  
        self.cap = cv2.VideoCapture(0)  
        self.bridge = CvBridge()
        self.get_logger().info("Camera Left node started on /dev/video0")

    def timer_callback(self):
        ret, frame = self.cap.read()
        if ret:
            msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
            self.publisher_.publish(msg)
        else:
            self.get_logger().warn("Failed to capture frame from /dev/video0")

def main(args=None):
    rclpy.init(args=args)
    node = CameraLeftNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cap.release()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
