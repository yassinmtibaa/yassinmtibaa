<img src="assets/hero.svg" width="100%" alt="Yassine Mtibaa. Robots that know where they are. A car drives a real SLAM trajectory through a 3D point-cloud city, lighting it up as it scans.">

<sub>The route is real: KITTI sequence 05, estimated by KISS-SLAM with my rotation weighting. The buildings are generated for the scene.</sub>

I'm a Computer Systems Engineering student at MedTech in Tunis. I research **LiDAR SLAM** and build the hardware side too: **firmware, PCBs and vehicle electronics**.

**Looking for a capstone placement from January or February 2027** in robotics and SLAM, embedded systems and FPGA, automotive electronics, or embedded AI.

<a href="mailto:yassinemtibaa753@gmail.com"><img src="assets/btn-email.svg" height="42" alt="Email me"></a>&nbsp;
<a href="https://www.linkedin.com/in/yassin-mtibaa-992807252/"><img src="assets/btn-linkedin.svg" height="42" alt="LinkedIn"></a>

<img src="assets/route.svg" width="100%" alt="My route. 2022: started at MedTech. 2024: STM32 door sensor. 2025: landmine robot, then joined LiDAR SLAM research. 2026: loop closure results. 2027: graduation.">

## Research: correct loop closures can make a map worse

KISS-SLAM prices one radian of rotation like one metre of position, so even accurate loop closures bend the path. Weighting rotation by 10³ removes most of that damage where it occurs:

<a href="https://github.com/yassinmtibaa/lidar-loop-closure-weighting"><img src="assets/result.svg" width="100%" alt="Absolute trajectory error, default versus weighted. KITTI 05, used for tuning: 0.661 to 0.364 metres, 45% less. KITTI 08, held-out test: 2.524 to 2.126 metres, 16% less."></a>

Sequences 06 and 07 barely changed. **[Code, report and every result, including the failed hypotheses →](https://github.com/yassinmtibaa/lidar-loop-closure-weighting)**

## Things I've built

<p align="center">
<a href="https://github.com/Ahmed-Hammoda/nabta"><img src="assets/card-nabta.svg" width="49%" alt="Nabta: a smart pot that waters itself and explains why, offline. Team project."></a>
<a href="https://github.com/Ahmed-Hammoda/cross-network-intrusion-analysis"><img src="assets/card-intrusion.svg" width="49%" alt="Intrusion detection: does an attack detector work on networks it has never seen? Team project."></a>
<a href="https://github.com/yassinmtibaa/ISS396-Junior-Project"><img src="assets/card-landmine.svg" width="49%" alt="Landmine robot: finds buried metal, then texts the GPS position to an operator."></a>
<a href="https://github.com/yassinmtibaa/landmine"><img src="assets/card-minesweeper.svg" width="49%" alt="Minesweeper AI: solves the board with logic, guesses by probability."></a>
<a href="https://github.com/yassinmtibaa/Magnetic-Door-Window-Sensor"><img src="assets/card-door.svg" width="49%" alt="Door sensor: buzzer, LED and LCD alarm on an STM32 microcontroller."></a>
<a href="https://github.com/yassinmtibaa/Project_TCP"><img src="assets/card-quiz.svg" width="49%" alt="TCP quiz game: real-time multiplayer trivia on raw Python sockets."></a>
</p>

<sub>Click a card to open its code. Nabta and intrusion detection are team projects; on the second I handled the CICIoT2023 smart-device data.</sub>

## Toolbox

<img src="assets/toolbox.svg" width="100%" alt="My tools drawn as the pins of a microcontroller. Hardware: STM32, ESP32, Raspberry Pi, KiCad, CAN bus, VHDL, C and C++. Software: ROS 2, KISS-SLAM, GTSAM, Gazebo, Python, MATLAB, Linux.">

## This year on GitHub

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/yassinmtibaa/yassinmtibaa/output/github-contribution-grid-snake-dark.svg">
  <img src="https://raw.githubusercontent.com/yassinmtibaa/yassinmtibaa/output/github-contribution-grid-snake.svg" width="100%" alt="A snake eating the squares of my GitHub contribution graph">
</picture>
