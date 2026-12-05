"""Düz yol, 90 derece sol viraj ve duruş alanını SDF modeline dönüştür."""
import argparse
import math
from pathlib import Path
import xml.etree.ElementTree as ET

WIDTH = 4.0
RADIUS = 8.0
STEPS = 24
ASPHALT = '0.085 0.095 0.11 1'
WHITE = '0.95 0.95 0.92 1'


def box(link, name, x, y, z, yaw, length, width, color):
    visual = ET.SubElement(link, 'visual', name=name)
    ET.SubElement(visual, 'pose').text = f'{x:.5f} {y:.5f} {z} 0 0 {yaw:.7f}'
    geometry = ET.SubElement(visual, 'geometry')
    ET.SubElement(ET.SubElement(geometry, 'box'), 'size').text = f'{length:.5f} {width} 0.002'
    material = ET.SubElement(visual, 'material')
    for prop in ('ambient', 'diffuse'):
        ET.SubElement(material, prop).text = color


def build_track(bend_radius=RADIUS, direction=1):
    sdf = ET.Element('sdf', version='1.6')
    model = ET.SubElement(sdf, 'model', name='yer_parkuru')
    ET.SubElement(model, 'static').text = 'true'
    link = ET.SubElement(model, 'link', name='zemin_isaretleri')
    for label, offset, width, color, height in [
        ('asfalt', 0, WIDTH, ASPHALT, 0.002),
        ('sol', 1.88, 0.1, WHITE, 0.006),
        ('sag', -1.88, 0.1, WHITE, 0.006),
    ]:
        radius = bend_radius - direction*offset
        points = [(-4, offset)]
        for i in range(STEPS + 1):
            angle = i * math.pi / (2 * STEPS)
            points.append((18 + radius*math.sin(angle), direction*(bend_radius - radius*math.cos(angle))))
        points.append((18+bend_radius-direction*offset, direction*(bend_radius+17)))
        for i, ((x, y), (u, v)) in enumerate(zip(points, points[1:])):
            yaw = math.atan2(v-y, u-x)
            overlap = width * math.tan(math.pi / (4*STEPS))
            box(link, f'{label}_{i}', (x+u)/2, (y+v)/2, height, yaw,
                math.hypot(u-x, v-y) + overlap, width, color)
    box(link, 'durus_cizgisi', 18+bend_radius, direction*(bend_radius+14), 0.009, 0, 3.85, 0.35, WHITE)
    ET.indent(sdf)
    return ET.ElementTree(sdf)


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[1] / 'worlds/test_alani.sdf'
    cli = argparse.ArgumentParser()
    cli.add_argument("--turn", choices=("left", "right"), default="left")
    cli.add_argument("--radius", type=float, default=RADIUS)
    cli.add_argument("--gyro-mean", type=float, default=0.0, help="Yaw rate offset (rad/s)")
    cli.add_argument("--gyro-stddev", type=float, default=0.0, help="Yaw rate noise (rad/s)")
    cli.add_argument("--output", type=Path, default=path)
    args = cli.parse_args()
    if not math.isfinite(args.radius) or args.radius <= WIDTH/2:
        cli.error("Viraj yarıçapı yolun yarı genişliğinden büyük olmalı.")
    if not math.isfinite(args.gyro_mean) or not math.isfinite(args.gyro_stddev) or args.gyro_stddev < 0:
        cli.error("Geçersiz jiroskop parametreleri.")
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(path, parser=parser)
    world = tree.find('world')
    if args.gyro_mean or args.gyro_stddev:
        sensor = world.find(".//sensor[@name='govde_imu']")
        imu = sensor.find('imu')
        if imu is None:
            imu = ET.SubElement(sensor, 'imu')
        for name in ('angular_velocity', 'z', 'noise'):
            child = imu.find(name)
            if child is None:
                child = ET.SubElement(imu, name)
            imu = child
        imu.set('type', 'gaussian')
        for name, value in [('mean', args.gyro_mean), ('stddev', args.gyro_stddev)]:
            child = imu.find(name)
            if child is None:
                child = ET.SubElement(imu, name)
            child.text = str(value)
    previous = world.find("model[@name='yer_parkuru']")
    if previous is not None:
        world.remove(previous)
    world.append(build_track(args.radius, 1 if args.turn == "left" else -1).getroot().find('model'))
    ET.indent(tree)
    tree.write(args.output, encoding='utf-8', xml_declaration=True)
