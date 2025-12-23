# MBot Visual SLAM

This repository contains a structured implementation of visual SLAM
on a differential-drive MBot using ORB-SLAM3 and ROS 2.

## Goals
- Verify camera integrity and calibration
- Run offline visual SLAM on recorded data
- Deploy real-time SLAM on the MBot
- Analyze SLAM failure modes
- Extend toward uncertainty-aware SLAM

## Project Structure

docs/ # Notes and analysis
data/bags/ # ros2 bag recordings
data/calibration/ # camera calibration files
src/ # SLAM and ROS nodes
scripts/ # helper scripts
configs/ # SLAM configuration files
results/ # trajectories and metrics
logs/ # runtime logs


## Status
- [ ] Camera verification
- [ ] Camera calibration
- [ ] Offline SLAM
- [ ] Real-time SLAM
