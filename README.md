# Robot Experiment Codebase

This repository contains cleaned experiment scripts for Booster B1 locomotion and arm-control trials, organized in a structure that is easier to share in a paper supplement or on GitHub.

## Repository Structure

```text
.
├── docs/
│   ├── robot_control_notes.md
│   └── t1_manual_v1.3.docx
├── scripts/
│   ├── run_arm_walk_sequence.py
│   └── run_turning_radius_sequence.py
└── third_party/
    └── booster_robotics_sdk/
```

## Scripts

- `scripts/run_arm_walk_sequence.py`: walk forward for a fixed distance, optionally with mirrored arm poses.
- `scripts/run_turning_radius_sequence.py`: run one of three manually tuned turning-radius motion sequences.

## Requirements

1. Install the Booster Robotics SDK and Python bindings.
2. Make sure `booster_robotics_sdk_python` is importable on the robot control machine.
3. Run the scripts with the correct network interface, for example `lo` or `eth0`.

## Example Usage

```bash
python3 scripts/run_arm_walk_sequence.py lo --arm-preset 2
python3 scripts/run_turning_radius_sequence.py lo --sequence 1
```

## Notes

- Operational SSH/SCP examples are documented in `docs/robot_control_notes.md`.
- The SDK is kept under `third_party/` to separate external code from experiment code.
- The current repository focuses on executable experiment scripts rather than a Python package.
