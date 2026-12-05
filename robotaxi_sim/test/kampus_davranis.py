"""Fortress fixture for a green-but-occupied junction and a reversing parked car."""
import math
import re
import subprocess
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


def ign(*args):
    return subprocess.check_output(['ign', *args], text=True, timeout=10)


def set_pose(name, x, y, z, yaw=0):
    req = (f'name:"{name}" position:{{x:{x} y:{y} z:{z}}} '
           f'orientation:{{z:{math.sin(yaw/2)} w:{math.cos(yaw/2)}}}')
    reply = ign('service', '-s', '/world/test_alani/set_pose', '--reqtype', 'ignition.msgs.Pose',
                '--reptype', 'ignition.msgs.Boolean', '--timeout', '4000', '--req', req)
    if 'true' not in reply:
        raise RuntimeError(f'Konum ayarlanamadı: {name}')


def positions():
    for attempt in range(3):
        try:
            output = ign('topic', '-e', '-n', '1', '-t', '/world/test_alani/pose/info')
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(.2)
    result = {}
    for name, coordinates in re.findall(r'name: "([^"]+)"\s+id: \d+\s+position \{([^}]+)', output):
        result[name] = {axis: float(value) for axis,value in re.findall(r'([xyz]): ([\d.eE+-]+)', coordinates)}
    return result


def actor_move(name, speed, axis, destination):
    def velocity(value):
        ign('topic','-t',f'/senaryo/{name}/hiz','-m','ignition.msgs.Double','-p',f'data: {value}')
    start = positions()[name][axis]
    sign = 1 if destination > start else -1
    velocity(speed)
    try:
        deadline = time.monotonic()+100
        while sign*(positions()[name][axis]-destination) < -0.08:
            velocity(speed)
            time.sleep(.25)
            if time.monotonic()>deadline:
                raise RuntimeError(f'Hedefe ulaşmadı: {name}')
    finally:
        velocity(0)


def light(active):
    for name,z in [('kirmizi',2.92),('sari',2.55),('yesil',2.18)]:
        set_pose('sinyal_'+name, -13.18 if name==active else -13, -21.6,z)


def main():
    rclpy.init()
    node=rclpy.create_node('kampus_davranis_testi')
    pub=node.create_publisher(Twist,'/model/robotaksi/cmd_vel',1)
    state={}
    def read(msg):
        state.update(x=msg.pose.pose.position.x,y=msg.pose.pose.position.y,
                     speed=msg.twist.twist.linear.x)
    node.create_subscription(Odometry,'/robotaksi/ground_truth',read,1)

    def drive(axis,target,allowed):
        deadline=time.monotonic()+100
        settled=None
        while time.monotonic()<deadline:
            rclpy.spin_once(node,timeout_sec=.1)
            if axis not in state:
                continue
            initial = state[axis]
            break
        else:
            raise RuntimeError('Araç konumu yok')
        while time.monotonic()<deadline:
            rclpy.spin_once(node,timeout_sec=.08)
            command=Twist()
            if allowed:
                command.linear.x=min(.65,max(0.,1.2*(target-state[axis])))
            pub.publish(command)
            if (not allowed or abs(target-state[axis])<.09) and abs(state['speed'])<.035:
                if settled is None:
                    settled=time.monotonic()
                if time.monotonic()-settled >= 1.4:
                    pub.publish(Twist())
                    displacement=state[axis]-initial
                    if not allowed and abs(displacement)>.08:
                        raise RuntimeError('Beklemede araç hareket etti')
                    print(f'{axis}={state[axis]:.3f}, hareket={displacement:.3f} m',flush=True)
                    return
            else:
                settled=None
        raise RuntimeError('Sürüş zaman sınırı')

    try:
        if positions()['kavsak_araci']['y'] > -24.8:
            actor_move('kavsak_araci',-1,'y',-24.9)
        if positions()['geri_cikan_arac']['x'] > 60.55:
            actor_move('geri_cikan_arac',-1,'x',60.4)
        light('kirmizi')
        set_pose('robotaksi',-19,-19.5,.325)
        time.sleep(.4)
        drive('x',-14.4,True)
        snapshot=positions()
        green=snapshot['sinyal_yesil']['x'] < -13.1
        assert not green
        drive('x',-6,green)
        actor_move('kavsak_araci',1,'y',-19.7)
        light('sari')
        time.sleep(.7)
        light('yesil')
        snapshot=positions()
        green=snapshot['sinyal_yesil']['x'] < -13.1
        occupied=abs(snapshot['kavsak_araci']['y']+19.5)<3
        assert green and occupied
        drive('x',-6,green and not occupied)
        actor_move('kavsak_araci',1,'y',-12)
        assert abs(positions()['kavsak_araci']['y']+19.5)>3
        drive('x',-5,True)
        set_pose('robotaksi',67,-4,.325,math.pi/2)
        time.sleep(.4)
        drive('y',-.5,True)
        actor_move('geri_cikan_arac',.65,'x',65.7)
        occupied=abs(positions()['geri_cikan_arac']['x']-67)<2.8
        assert occupied
        drive('y',7,not occupied)
        actor_move('geri_cikan_arac',-.65,'x',61.0)
        assert abs(positions()['geri_cikan_arac']['x']-67)>2.8
        drive('y',7,True)
    finally:
        pub.publish(Twist())
        node.destroy_node()
        rclpy.try_shutdown()


if __name__=='__main__':
    main()
