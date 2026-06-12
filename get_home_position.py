"""
Read the current joint positions from the SO-100 follower arm and print them
in a format ready to paste into --home_joints.

Usage:
    python get_home_position.py
    python get_home_position.py --port /dev/ttyACM1 --id Kid_right
"""

import argparse
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="/dev/ttyACM1")
    parser.add_argument("--id", default="Kid_right")
    args = parser.parse_args()

    # Lazy import so the script can be run from the repo root without installing.
    from lerobot.robots.so_follower.config_so_follower import SOFollowerRobotConfig
    from lerobot.robots import make_robot_from_config

    robot_config = SOFollowerRobotConfig(
        port=args.port,
        id=args.id,
        cameras={},  # no cameras needed just to read joints
    )

    print(f"Connecting to {args.id} on {args.port} …")
    robot = make_robot_from_config(robot_config)
    robot.connect()

    # Give motors a moment to settle after connect
    time.sleep(0.5)

    obs = robot.get_observation()

    # Pull out only the joint-position keys (*.pos keys that are scalars / 1-D)
    import numpy as np

    joint_keys = [k for k in obs if k.endswith(".pos") and not isinstance(obs[k], np.ndarray)]
    # Fallback: include all .pos keys
    if not joint_keys:
        joint_keys = [k for k in obs if k.endswith(".pos")]

    print("\n--- Raw observation ---")
    for k, v in obs.items():
        print(f"  {k}: {v}")

    print("\n--- Joint positions (degrees) ---")
    for k in joint_keys:
        print(f"  {k}: {obs[k]:.4f}")

    values = [obs[k] for k in joint_keys]
    home_joints_str = " ".join(f"{v:.4f}" for v in values)
    print(f"\n--home_joints={home_joints_str}")
    print(f"  (order: {', '.join(joint_keys)})")

    robot.disconnect()
    print("\nDone.")


if __name__ == "__main__":
    main()
