"""Compare two stamped odometry streams during the standard visual-stop run."""
import math
import time
from collections import deque

import numpy as np
import rclpy
from nav_msgs.msg import Odometry
from std_msgs.msg import String


def sample(msg):
    stamp = msg.header.stamp
    p = msg.pose.pose.position
    q = msg.pose.pose.orientation
    yaw = math.atan2(2*(q.w*q.z + q.x*q.y), 1-2*(q.y*q.y + q.z*q.z))
    return stamp.sec + stamp.nanosec*1e-9, p.x, p.y, yaw


def main():
    rclpy.init()
    node = rclpy.create_node('odometri_kiyas')
    estimate_topic = node.declare_parameter('tahmin', '/model/robotaksi/odometry').value
    estimates = []
    truth = []
    states = deque(maxlen=1)
    node.create_subscription(Odometry, estimate_topic, lambda m: estimates.append(sample(m)), 20)
    node.create_subscription(Odometry, '/robotaksi/ground_truth', lambda m: truth.append(sample(m)), 20)
    node.create_subscription(String, '/robotaksi/surus/durum', lambda m: states.append(m.data), 2)
    deadline = time.monotonic() + 220
    try:
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            if states and states[-1] == 'DURDU' and estimates and truth:
                break
        else:
            raise RuntimeError('Duruş veya ölçümler zamanında gelmedi.')
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
    ref = np.array(truth)
    est = np.array(estimates)
    # Require a close bracketing ground-truth pair at the same simulation time.
    indices = np.searchsorted(ref[:,0], est[:,0])
    valid = (indices > 0) & (indices < len(ref))
    est, indices = est[valid], indices[valid]
    close = ref[indices,0] - ref[indices-1,0] <= 0.1
    est = est[close]
    if len(est) < 2 or np.hypot(ref[0,1], ref[0,2]) > 0.5 or ref[-1,2] < 15:
        raise RuntimeError('Standart parkurun tamamına ait ölçüm yok.')
    # World and wheel odometry origins coincide at spawn; no fitted alignment.
    target = np.column_stack([np.interp(est[:,0], ref[:,0], col) for col in
                              (ref[:,1], ref[:,2], np.unwrap(ref[:,3]))])
    positions = est[:,1:3].copy()
    if estimate_topic == '/model/robotaksi/odometry':
        # The bicycle model integrates the rear-axle path from a zero origin.
        # Compare both estimators at the vehicle's base footprint.
        positions[:,0] += 0.957138*(np.cos(est[:,3])-1)
        positions[:,1] += 0.957138*np.sin(est[:,3])
    xy_error = np.linalg.norm(positions-target[:,:2], axis=1)
    yaw_delta = est[:,3]-target[:,2]
    yaw_error = abs(np.degrees(np.arctan2(np.sin(yaw_delta), np.cos(yaw_delta))))
    print(f'Eşleşen örnek {len(est)}, kapsanan süre {est[-1,0]-est[0,0]:.2f} s')
    for name, error in [('Konum (m)', xy_error), ('Yön (derece)', yaw_error)]:
        print(f'{name}: son {error[-1]:.3f}, yüzde 95 {np.percentile(error,95):.3f}, en büyük {error.max():.3f}')


if __name__ == '__main__':
    main()
