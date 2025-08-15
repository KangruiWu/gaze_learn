# Gaze Learning Project

This project integrates gaze tracking with robotic manipulation in MuJoCo simulation environment. It demonstrates a human-robot interaction system where the operator's eye gaze and hand movements are used to control a simulated robot arm.

## Features

- Eye gaze tracking for attention-based control
- Physical controller for teleoperation 
- MuJoCo simulation environment
- Data logging and collection
- Imitation learning framework

## Architecture

The system creates a closed-loop human-robot interaction where:
1. Operator's hand movements are captured via physical controller
2. Eye gaze tracking provides attention information
3. Both inputs feed into assistive control logic
4. Control commands drive the simulated robot in MuJoCo
5. Visual feedback is provided to the operator
6. All interactions are logged for learning

## Components

- `gello_software/`: Main control software and robot interface
- `imitation/`: Imitation learning framework and data collection
- `xarm7_eye_control/`: Eye tracking integration
- `scenes_test/`: MuJoCo simulation scenes and environments


