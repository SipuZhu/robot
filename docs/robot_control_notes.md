# Robot Control Notes

## Robot 1

Perception host:

```bash
ssh booster@172.20.10.4
```

Control host:

```bash
ssh master@172.20.10.3
cd /home/master/Workspace/test/
cd /home/booster/
```

Run the experiment scripts:

```bash
python3 /home/master/Workspace/test/run_arm_walk_sequence.py lo
python3 /home/master/Workspace/test/run_turning_radius_sequence.py lo
```

Copy scripts to the control host:

```bash
scp /Users/paul/Desktop/robot/scripts/run_arm_walk_sequence.py master@172.20.10.3:/home/master/Workspace/test/
scp /Users/paul/Desktop/robot/scripts/run_turning_radius_sequence.py master@172.20.10.3:/home/master/Workspace/test/
scp /Users/paul/Desktop/robot/scripts/run_arm_walk_sequence.py master@192.168.1.125:/home/master/Workspace/test/
```

Export logs:

```bash
booster-cli log -st 20260324-114000 -et 20260324-120000 -o /home/booster/Documents
scp booster@172.20.10.4:/home/booster/Documents/20260324-114000.zip /Users/paul/Desktop/
```

Upload a log archive:

```bash
scp /Users/paul/Desktop/20260324-114000.zip booster@172.20.10.4:/home/master/Workspace/test/
```

## Robot 2

Control host:

```bash
ssh master@172.20.10.7
```

Copy scripts:

```bash
scp /Users/paul/Desktop/robot/scripts/run_arm_walk_sequence.py master@172.20.10.7:/home/master/Workspace/test/
scp /Users/paul/Desktop/robot/scripts/run_turning_radius_sequence.py master@172.20.10.7:/home/master/Workspace/test/
```

Run scripts:

```bash
python3 /home/master/Workspace/test/run_arm_walk_sequence.py lo
python3 /home/master/Workspace/test/run_turning_radius_sequence.py lo
```

Copy the vendored SDK:

```bash
scp -r /Users/paul/Desktop/robot/third_party/booster_robotics_sdk master@172.20.10.7:~/Workspace/
```

Alternative host:

```bash
ssh master@192.168.1.119
scp /Users/paul/Desktop/robot/scripts/run_turning_radius_sequence.py master@192.168.1.119:/home/master/Workspace/test/
scp /Users/paul/Desktop/robot/scripts/run_arm_walk_sequence.py master@192.168.1.119:/home/master/Workspace/test/
```
