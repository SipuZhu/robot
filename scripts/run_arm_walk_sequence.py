"""Walk forward while optionally setting a mirrored dual-arm target pose."""

import argparse
import select
import sys
import termios
import time
import tty

import booster_robotics_sdk_python as sdk

B1LocoClient = sdk.B1LocoClient
ChannelFactory = sdk.ChannelFactory
RobotMode = sdk.RobotMode
Position = sdk.Position
Orientation = sdk.Orientation
Posture = sdk.Posture
B1HandIndex = getattr(sdk, "B1HandIndex", getattr(sdk, "HandIndex"))

WALK_DISTANCE_M = 3.8
WALK_SPEED_MPS = 0.5
DECELERATION_STEPS = 5
ARM_PRESETS = {
    "1": None,
    "2": (0.25, 0.20, 0.10),
    "3": (0.40, 0.20, 0.00),
    "4": (0.60, 0.20, 0.15),
}
PRESET_LABELS = {
    "1": "none",
    "2": "small",
    "3": "medium",
    "4": "large",
}


def must_ok(ret, label: str) -> None:
    if ret not in (None, 0):
        print(f"[WARN] {label} failed with code {ret}")


def is_space_pressed() -> bool:
    if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
        return sys.stdin.read(1) == " "
    return False


def set_arm_target_mirrored(
    client: B1LocoClient, lx: float, ly: float, lz: float
) -> None:
    left_posture = Posture(Position(lx, ly, lz), Orientation(-1.57, -1.57, 0.0))
    right_posture = Posture(Position(lx, -ly, lz), Orientation(1.57, -1.57, 0.0))

    must_ok(
        client.MoveHandEndEffectorV2(left_posture, 2000, B1HandIndex.kLeftHand),
        "Move left arm",
    )
    must_ok(
        client.MoveHandEndEffectorV2(right_posture, 2000, B1HandIndex.kRightHand),
        "Move right arm",
    )


def choose_arm_preset(cli_value: str | None) -> str:
    if cli_value is not None:
        return cli_value

    print("\nArm preset selection")
    print("1: none")
    print("2: small reach")
    print("3: medium reach")
    print("4: large reach")
    selection = input("Enter choice [1-4]: ").strip() or "1"
    return selection


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a forward walking sequence with an optional mirrored arm pose.",
    )
    parser.add_argument(
        "network_interface", help="Network interface name, e.g. lo or eth0."
    )
    parser.add_argument(
        "--arm-preset",
        choices=sorted(ARM_PRESETS),
        help="Skip the interactive prompt and choose a preset directly.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    ChannelFactory.Instance().Init(0, args.network_interface)
    client = B1LocoClient()
    client.Init()
    time.sleep(1.0)

    arm_preset = choose_arm_preset(args.arm_preset)
    target = ARM_PRESETS.get(arm_preset)
    old_settings = termios.tcgetattr(sys.stdin)
    stop_triggered = False

    try:
        must_ok(client.ChangeMode(RobotMode.kPrepare), "Switch to prepare mode")
        time.sleep(3.0)

        must_ok(client.ChangeMode(RobotMode.kWalking), "Switch to walking mode")
        time.sleep(2.0)

        if target is not None:
            print(f"Applying arm preset: {PRESET_LABELS[arm_preset]}")
            set_arm_target_mirrored(client, *target)
            time.sleep(3.0)

        print(
            f"\n[WALKING] Speed: {WALK_SPEED_MPS:.2f} m/s. Press SPACE to stop early."
        )
        tty.setcbreak(sys.stdin.fileno())
        must_ok(client.Move(WALK_SPEED_MPS, 0.0, 0.0), "Move forward")

        start_time = time.time()
        duration = WALK_DISTANCE_M / WALK_SPEED_MPS

        while time.time() - start_time < duration:
            if is_space_pressed():
                print(
                    "\n[INFO] Space detected. Decelerating while keeping the arm pose."
                )
                stop_triggered = True
                for step in range(DECELERATION_STEPS, -1, -1):
                    velocity = (step / DECELERATION_STEPS) * WALK_SPEED_MPS
                    must_ok(client.Move(velocity, 0.0, 0.0), f"Decelerate step {step}")
                    time.sleep(0.2)
                break
            time.sleep(0.05)

        if not stop_triggered:
            print("\nTarget distance reached.")

    except Exception as exc:
        print(f"\n[ERROR] {exc}")
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

        print("\nSecuring robot...")
        must_ok(client.Move(0.0, 0.0, 0.0), "Stop motion")
        time.sleep(2.0)

        if stop_triggered:
            print("Manual stop detected. Keeping the current arm posture.")
        else:
            print("Returning to the standby arm pose and PREPARE mode.")
            set_arm_target_mirrored(client, 0.25, 0.20, 0.10)
            time.sleep(3.0)
            must_ok(client.ChangeMode(RobotMode.kPrepare), "Return to prepare mode")
            time.sleep(4.0)

        print("Robot safe. Program finished.")


if __name__ == "__main__":
    main()
