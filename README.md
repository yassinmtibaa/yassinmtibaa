<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Yassine Mtibaa. Robots that know where they are. An animated map of a LiDAR SLAM trajectory being driven.">
</picture>

<sub>The map is real output: KITTI sequence 05, estimated by KISS-SLAM with my rotation weighting. Rings mark streets the car returns to.</sub>

I'm a Computer Systems Engineering student at MedTech, South Mediterranean University in Tunis, graduating in 2027. I work on **LiDAR SLAM** as a research assistant, and I build the hardware side too: **embedded firmware, PCBs and vehicle electronics**.

**I'm looking for a capstone placement starting January or February 2027**, in robotics and SLAM, embedded systems and FPGA, automotive electronics, or embedded AI.

[Email](mailto:yassinemtibaa753@gmail.com) &nbsp;·&nbsp; [LinkedIn](https://www.linkedin.com/in/yassin-mtibaa-992807252/)

## Research: when correct loop closures make a map worse

KISS-SLAM treats one radian of rotation error as if it cost the same as one metre of position error. Even accurate loop closures then bend the path locally. Weighting rotation by 10³ removes most of that damage on the affected sequences:

| KITTI sequence | Default error (ATE) | Weighted error (ATE) | Change |
|---|---:|---:|---:|
| 05, used for tuning | 0.661 m | **0.364 m** | −45% |
| 08, held out for testing | 2.524 m | **2.126 m** | −16% |

Sequences 06 and 07 barely changed. I wrote down each hypothesis before its run, and the repo records the ones that failed.

**[Code, report and full results →](https://github.com/yassinmtibaa/lidar-loop-closure-weighting)**

## Things I've built

| Project | What it does |
|---|---|
| **[Nabta](https://github.com/Ahmed-Hammoda/nabta)**<br>team project | A smart pot that waters spearmint using fixed rules, while a small offline language model explains each decision.<br><sub>Raspberry Pi 4, Ollama, React Native</sub> |
| **[Cross-network intrusion detection](https://github.com/Ahmed-Hammoda/cross-network-intrusion-analysis)**<br>team project | Tests whether an attack detector still works on networks it has never seen. I handled the CICIoT2023 smart-device data.<br><sub>Python, random forests</sub> |
| **[Landmine detection robot](https://github.com/yassinmtibaa/ISS396-Junior-Project)**<br>junior project | Drives itself or by app, senses buried metal, and texts the GPS position to an operator.<br><sub>ESP32, GPS, GSM, custom PCB</sub> |
| **[Door and window sensor](https://github.com/yassinmtibaa/Magnetic-Door-Window-Sensor)** | Sounds a buzzer and updates an LCD when a door or window opens.<br><sub>STM32F0, C</sub> |
| **[Minesweeper AI](https://github.com/yassinmtibaa/landmine)** | Plays by logical inference, and falls back to probability when it has to guess.<br><sub>Python, pygame</sub> |

## Toolbox

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolbox-dark.svg">
  <img src="assets/toolbox-light.svg" width="100%" alt="My tools drawn as the pins of a microcontroller. Hardware side: STM32, ESP32, Raspberry Pi, KiCad, CAN bus, VHDL, C and C++. Software side: ROS 2, KISS-SLAM, GTSAM, Gazebo, Python, MATLAB, Linux.">
</picture>

## This year on GitHub

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/yassinmtibaa/yassinmtibaa/output/github-contribution-grid-snake-dark.svg">
  <img src="https://raw.githubusercontent.com/yassinmtibaa/yassinmtibaa/output/github-contribution-grid-snake.svg" width="100%" alt="A snake eating the squares of my GitHub contribution graph">
</picture>
