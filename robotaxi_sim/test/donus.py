"""Çalışan test alanında 15 derecelik sabit direksiyon deneyini yürütür."""
import math
import time

import numpy as np
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

WHEELBASE = 1.511421
REAR_AXLE_X = -0.957138
SPEED = 0.8
ANGLE = math.radians(15)


def main():
    rclpy.init()
    node = rclpy.create_node('donus_testi')
    publisher = node.create_publisher(Twist, '/model/robotaksi/cmd_vel', 10)
    points = []

    def record(msg):
        pose = msg.pose.pose
        q = pose.orientation
        yaw = math.atan2(2 * (q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))
        stamp = msg.header.stamp
        points.append((stamp.sec + 1e-9*stamp.nanosec,
                       pose.position.x + REAR_AXLE_X*math.cos(yaw),
                       pose.position.y + REAR_AXLE_X*math.sin(yaw)))

    node.create_subscription(Odometry, '/robotaksi/ground_truth', record, 10)
    radius = WHEELBASE / math.tan(ANGLE)
    cmd = Twist()
    cmd.linear.x = SPEED
    cmd.angular.z = SPEED / radius
    deadline = time.monotonic() + 90
    try:
        while not points or points[-1][0] - points[0][0] < 24:
            if time.monotonic() > deadline:
                raise RuntimeError('Araç konumu alınamadı veya simülasyon ilerlemedi.')
            publisher.publish(cmd)
            rclpy.spin_once(node, timeout_sec=0.1)
    finally:
        publisher.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()
    xy = np.array([(x, y) for t, x, y in points if t-points[0][0] > 4])
    x, y = xy.T
    center_x, center_y, constant = np.linalg.lstsq(
        np.column_stack((2*x, 2*y, np.ones_like(x))), x*x+y*y, rcond=None)[0]
    measured = math.sqrt(constant + center_x**2 + center_y**2)
    sweep = np.unwrap(np.arctan2(y-center_y, x-center_x))
    error = abs(measured/radius-1)
    print(f'Beklenen {radius:.3f} m, ölçülen {measured:.3f} m, fark %{100*error:.2f}, yay {math.degrees(sweep[-1]-sweep[0]):.1f} derece')
    return 0 if error < 0.05 and sweep[-1]-sweep[0] > math.pi/2 else 1


if __name__ == '__main__':
    raise SystemExit(main())
