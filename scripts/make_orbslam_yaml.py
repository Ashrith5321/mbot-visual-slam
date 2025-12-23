
#!/usr/bin/env python3
import argparse
import sys
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo

TEMPLATE = """# Auto-generated from /camera/camera_info
Camera.type: "PinHole"
Camera.fx: {fx}
Camera.fy: {fy}
Camera.cx: {cx}
Camera.cy: {cy}

Camera.k1: {k1}
Camera.k2: {k2}
Camera.p1: {p1}
Camera.p2: {p2}
Camera.k3: {k3}

Camera.width: {width}
Camera.height: {height}
Camera.fps: {fps}
Camera.RGB: {rgb}

ORBextractor.nFeatures: 1200
ORBextractor.scaleFactor: 1.2
ORBextractor.nLevels: 8
ORBextractor.iniThFAST: 20
ORBextractor.minThFAST: 7

Viewer.KeyFrameSize: 0.05
Viewer.KeyFrameLineWidth: 1
Viewer.GraphLineWidth: 0.9
Viewer.PointSize: 2
Viewer.CameraSize: 0.08
Viewer.CameraLineWidth: 3
Viewer.ViewpointX: 0
Viewer.ViewpointY: -0.7
Viewer.ViewpointZ: -1.8
Viewer.ViewpointF: 500
"""

class OneShotCamInfo(Node):
    def __init__(self, topic: str):
        super().__init__('make_orbslam_yaml')
        self._got = False
        self.sub = self.create_subscription(CameraInfo, topic, self.cb, 10)
        self.msg = None

    def cb(self, msg: CameraInfo):
        if self._got:
            return
        self._got = True
        self.msg = msg

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', default='/camera/camera_info')
    ap.add_argument('--output', default='configs/mono_gazebo.yaml')
    ap.add_argument('--fps', type=float, default=30.0)
    ap.add_argument('--rgb', type=int, default=1)
    args = ap.parse_args()

    rclpy.init()
    node = OneShotCamInfo(args.topic)

    # spin until one message arrives (or timeout)
    for _ in range(400):  # ~4s at 100Hz spin
        rclpy.spin_once(node, timeout_sec=0.01)
        if node.msg is not None:
            break

    if node.msg is None:
        print(f"ERROR: Did not receive CameraInfo on {args.topic}. Is the bag playing?", file=sys.stderr)
        rclpy.shutdown()
        sys.exit(1)

    ci = node.msg
    K = list(ci.k)
    D = list(ci.d)

    # K: [fx, 0, cx, 0, fy, cy, 0, 0, 1]
    fx, cx = K[0], K[2]
    fy, cy = K[4], K[5]

    # D often: [k1,k2,p1,p2,k3]
    k1 = D[0] if len(D) > 0 else 0.0
    k2 = D[1] if len(D) > 1 else 0.0
    p1 = D[2] if len(D) > 2 else 0.0
    p2 = D[3] if len(D) > 3 else 0.0
    k3 = D[4] if len(D) > 4 else 0.0

    out = TEMPLATE.format(
        fx=fx, fy=fy, cx=cx, cy=cy,
        k1=k1, k2=k2, p1=p1, p2=p2, k3=k3,
        width=ci.width, height=ci.height,
        fps=args.fps, rgb=args.rgb
    )

    with open(args.output, 'w') as f:
        f.write(out)

    print(f"Wrote ORB-SLAM3 mono config to: {args.output}")
    rclpy.shutdown()

if __name__ == '__main__':
    main()
