"""Başlangıçtaki araçla tek kamera sürüşünü çalıştırıp viraj çıkışında durdur."""
import argparse
import math
from pathlib import Path
import signal
import subprocess
import time

from ament_index_python.packages import get_package_prefix
import rclpy
from nav_msgs.msg import Odometry
from std_msgs.msg import String


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--radius', type=float, default=8.0)
    parser.add_argument('--turn', choices=('left', 'right'), default='left')
    args = parser.parse_args()
    if not math.isfinite(args.radius) or args.radius <= 2:
        parser.error('Geçersiz viraj yarıçapı.')
    direction = 1 if args.turn == 'left' else -1
    rclpy.init()
    node = rclpy.create_node('viraj_test_gozlemcisi')
    state = {}
    modes = set()

    def receive_pose(msg):
        state['pose'] = msg.pose.pose
        state['received'] = time.monotonic()

    node.create_subscription(Odometry, '/robotaksi/ground_truth', receive_pose, 1)
    node.create_subscription(String, '/robotaksi/serit/kaynak', lambda m: modes.add(m.data), 1)
    controller = None
    peak = 0.0
    try:
        deadline = time.monotonic() + 30
        while 'pose' not in state or not modes:
            if time.monotonic() > deadline:
                raise RuntimeError('Konum veya kamera verisi yok.')
            rclpy.spin_once(node, timeout_sec=0.1)
        pose = state['pose']
        if math.hypot(pose.position.x, pose.position.y) > 0.5:
            raise RuntimeError('Araç başlangıç konumunda olmalı.')
        if node.count_publishers('/model/robotaksi/cmd_vel'):
            raise RuntimeError('Başka bir sürüş düğümü çalışıyor.')
        executable = Path(get_package_prefix('robotaxi_sim')) / 'lib/robotaxi_sim/kamera_surusu'
        controller = subprocess.Popen([str(executable)])
        deadline = time.monotonic() + 210
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            if controller.poll() is not None or time.monotonic()-state['received'] > 3:
                raise RuntimeError('Sürüş düğümü veya ölçüm akışı durdu.')
            pose = state['pose']
            q = pose.orientation
            yaw = math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))
            x = pose.position.x - 0.957138*math.cos(yaw)
            y = direction*(pose.position.y - 0.957138*math.sin(yaw))
            if x < 18:
                error = abs(y)
            elif y < args.radius:
                error = abs(math.hypot(x-18, args.radius-y)-args.radius)
            else:
                error = abs(x-(18+args.radius))
            peak = max(peak, error)
            if error > 1.3:
                raise RuntimeError(f'Arka aks sapması {error:.3f} m')
            if y >= args.radius and direction*pose.position.y >= args.radius+5:
                print(f'Çıkışa ulaşıldı. En büyük arka aks sapması {peak:.3f} m.')
                return
        raise RuntimeError('Süre doldu.')
    finally:
        if controller is not None and controller.poll() is None:
            controller.send_signal(signal.SIGINT)
            controller.wait(timeout=5)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
