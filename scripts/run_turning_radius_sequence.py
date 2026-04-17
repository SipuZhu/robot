"""Execute one of several predefined turning-radius locomotion sequences."""

import argparse
import time

import booster_robotics_sdk_python as sdk

B1LocoClient = sdk.B1LocoClient
ChannelFactory = sdk.ChannelFactory
RobotMode = sdk.RobotMode

SEQUENCES = {
    "1": {
        "name": "0.5 m radius",
        "steps": [
            (0.4, 0.0, 0.0, 7.5, "forward segment"),
            (0.4, 0.0, -0.7, 2.0, "turn segment"),
            (0.4, 0.0, 0.7, 2.0, "recovery segment"),
            (0.4, 0.0, 0.0, 1.0, "exit segment"),
        ],
    },
    "2": {
        "name": "0.9 m radius",
        "steps": [
            (0.4, 0.0, 0.0, 5.5, "forward segment"),
            (0.4, 0.1, -0.5, 3.0, "turn segment"),
            (0.4, 0.0, 0.5, 3.0, "recovery segment"),
            (0.4, 0.0, 0.0, 1.0, "exit segment"),
        ],
    },
    "3": {
        "name": "1.3 m radius",
        "steps": [
            (0.4, 0.0, 0.0, 4.5, "forward segment"),
            (0.4, 0.1, -0.4, 3.8, "turn segment"),
            (0.4, 0.0, 0.4, 3.8, "recovery segment"),
            (0.4, 0.0, 0.0, 1.0, "exit segment"),
        ],
    },
}


def must_ok(ret, label: str) -> None:
    if ret not in (None, 0):
        print(f"[WARN] {label} failed with code {ret}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a manual B1 turning-radius locomotion experiment.",
    )
    parser.add_argument(
        "network_interface", help="Network interface name, e.g. lo or eth0."
    )
    parser.add_argument(
        "--sequence",
        choices=sorted(SEQUENCES),
        help="Skip the interactive prompt and choose a sequence directly.",
    )
    return parser.parse_args()


def choose_sequence(cli_value: str | None) -> str:
    if cli_value is not None:
        return cli_value

    print("\nSelect a turning sequence:")
    for key, config in SEQUENCES.items():
        print(f"{key}: {config['name']}")
    return input("Enter selection [1-3]: ").strip() or "1"


def run_sequence(client: B1LocoClient, sequence_id: str) -> None:
    config = SEQUENCES[sequence_id]
    print(f"Executing {config['name']}...")

    for vx, vy, wz, duration, label in config["steps"]:
        must_ok(client.Move(vx, vy, wz), f"{config['name']} - {label}")
        time.sleep(duration)


def main() -> None:
    args = parse_args()

    ChannelFactory.Instance().Init(0, args.network_interface)
    client = B1LocoClient()
    client.Init()
    time.sleep(1.0)

    try:
        print("Initialising robot and switching to PREPARE mode...")
        must_ok(client.ChangeMode(RobotMode.kPrepare), "Initial prepare mode")
        time.sleep(3.0)

        selection = choose_sequence(args.sequence)

        if selection not in SEQUENCES:
            print("Invalid selection. Nothing will be executed.")
            return

        print("Switching to WALKING mode...")
        must_ok(client.ChangeMode(RobotMode.kWalking), "Switch to walking mode")
        time.sleep(2.0)

        run_sequence(client, selection)

    except Exception as exc:
        print(f"[ERROR] Runtime failure: {exc}")
    finally:
        print("\nStopping sequence and securing robot...")
        must_ok(client.Move(0.0, 0.0, 0.0), "Stop motion")
        time.sleep(4.0)

        print("Switching back to PREPARE mode...")
        must_ok(client.ChangeMode(RobotMode.kPrepare), "Return to prepare mode")
        time.sleep(4.0)

        print("Robot secured. It is safe to exit.")


if __name__ == "__main__":
    main()
