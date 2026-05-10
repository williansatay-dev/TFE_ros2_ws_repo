import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Float32MultiArray
from gpiozero import PWMOutputDevice, DigitalOutputDevice
import threading
import time
import math


# CONFIGURACIÓN MOTORES

ENA_A = PWMOutputDevice(17)
IN1_A = DigitalOutputDevice(27)
IN2_A = DigitalOutputDevice(22)

ENB_B = PWMOutputDevice(19)
IN3_B = DigitalOutputDevice(26)
IN4_B = DigitalOutputDevice(21)


# FUNCIONES DE MOTORES

def forward_A(speed):
    ENA_A.value = speed
    IN1_A.on()
    IN2_A.off()

def backward_A(speed):
    ENA_A.value = speed
    IN1_A.off()
    IN2_A.on()

def stop_A():
    ENA_A.value = 0
    IN1_A.off()
    IN2_A.off()

def forward_B(speed):
    ENB_B.value = speed
    IN3_B.on()
    IN4_B.off()

def backward_B(speed):
    ENB_B.value = speed
    IN3_B.off()
    IN4_B.on()

def stop_B():
    ENB_B.value = 0
    IN3_B.off()
    IN4_B.off()

def stop_all():
    stop_A()
    stop_B()

def forward(speed=0.85): # AVANCE SIMPLE
    forward_A(speed)
    forward_B(speed)

def turn_left(speed=0.95): # VELOCIDAD DEL GIRO IZQUIERDA
    backward_A(speed)
    forward_B(speed)

def turn_right(speed=0.95): # VELOCIDAD DEL GIRO DERECHA
    forward_A(speed)
    backward_B(speed)

def differential_drive(base_speed, correction, max_correction=0.4): 
    correction = max(min(correction, 1.0), -1.0)
    correction = -correction
    delta = correction * max_correction

    left_speed = max(min(base_speed * 0.9 - delta * 1.0 , 1.0), 0.0) #0.9!PARA ASIMETRÍA DE MOTORES
    right_speed = max(min(base_speed*1.7 + delta, 1.0), 0.0) #1.7 PARA ASIMETRÍA DE MOTOREs

    forward_A(left_speed)
    forward_B(right_speed)


# NODO MOTOR CONTROLLER CON IMU

class MotorControllerNode(Node):

    def __init__(self):
        super().__init__('motor_controller')

        self.base_speed = 0.80 # VELOCIDAD DEL MODO CONTINUO!!
        self.action_in_progress = False
        self.stop_signal_active = False

        # IMU
        self.current_yaw = 0.0

        # Subscripciones
        self.pid_sub = self.create_subscription(
            Float32, '/pid/output', self.pid_callback, 10)

        self.qr_sub = self.create_subscription(
            Float32MultiArray, '/spatial', self.qr_callback, 10)

        self.stop_sub = self.create_subscription(
            Float32, '/stop_signal', self.stop_callback, 10)

        self.imu_sub = self.create_subscription(
            Float32, '/imu/yaw', self.imu_callback, 10)

        self.get_logger().info("Motor Controller con IMU iniciado")


    # CALLBACKS
    def imu_callback(self, msg):
        self.current_yaw = msg.data

    def pid_callback(self, msg):
        if self.stop_signal_active:
            stop_all()
            return

        if self.action_in_progress:
            return  

        differential_drive(self.base_speed, msg.data)

    def qr_callback(self, msg):
        if self.stop_signal_active or self.action_in_progress:
            return

        X, Y, ROT, ACC, UTURN = msg.data

        if ACC == 1:
            threading.Thread(target=self.maneuver_acc1, daemon=True).start()

        if UTURN == 1:
            threading.Thread(target=self.maneuver_uturn, daemon=True).start()

    def stop_callback(self, msg):
        if msg.data >= 0.5:
            self.stop_signal_active = True
            stop_all()
            self.action_in_progress = False
            self.get_logger().warn("STOP SIGNAL ACTIVO")
        else:
            self.stop_signal_active = False


    # UTILIDADES ANGULARES
    def normalize_angle(self, angle):
        return (angle + 180) % 360 - 180

    def angle_reached(self, target, tolerance=3.0):
        error = self.normalize_angle(target - self.current_yaw)
        return abs(error) < tolerance


    # MANIOBRA ACC1 - CAmbio entre surcos
    def maneuver_acc1(self):
        self.action_in_progress = True
        stop_all()
        time.sleep(0.2)

        # AVANZAR 3s
        forward(0.90) # VELOCIDAD FORWARD !!
        time.sleep(1.0)
        stop_all()
        time.sleep(0.2)

        # GIRO 90
        yaw_target = self.normalize_angle(self.current_yaw + 90)
        self.get_logger().info(f"Giro 90° → {yaw_target:.1f}")

        while rclpy.ok() and not self.angle_reached(yaw_target):
            turn_left(0.90) # VELOCIDAD!!
            time.sleep(0.01)

        stop_all()
        time.sleep(0.2)

        # AVANZAR 4s
        forward(0.90) # VELOCIDAD!!
        time.sleep(2.0)
        stop_all()
        time.sleep(0.2)

        # SEGUNDO GIRO 90
        yaw_target = self.normalize_angle(self.current_yaw + 90)
        self.get_logger().info(f"Segundo giro 90° → {yaw_target:.1f}")

        while rclpy.ok() and not self.angle_reached(yaw_target):
            turn_left(0.90) # VELOCIDAD!!
            time.sleep(0.01)

        stop_all()
        self.get_logger().info("✔ Maniobra ACC completada")
        self.action_in_progress = False


    # MANIOBRA UTURN
    def maneuver_uturn(self):
        self.action_in_progress = True
        stop_all()
        time.sleep(0.2)

        yaw_target = self.normalize_angle(self.current_yaw + 180)
        self.get_logger().info(f"Giro 180° → {yaw_target:.1f}")

        while rclpy.ok() and not self.angle_reached(yaw_target, tolerance=4.0):
            turn_left(0.98) # VELOCIDAD!!
            time.sleep(0.01)

        stop_all()
        self.get_logger().info("✔ UTURN completado")
        self.action_in_progress = False


# MAIN

def main(args=None):
    rclpy.init(args=args)
    node = MotorControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        stop_all()
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()

