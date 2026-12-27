<img src="assets/hero.svg" width="100%" alt="Yassine Mtibaa. Robots that know where they are. A car drives a real SLAM trajectory through a 3D point-cloud city, lighting it up as it scans.">

<sub>The route is real: KITTI sequence 05, estimated by KISS-SLAM with my rotation weighting. The buildings are generated for the scene.</sub>

Hi, I'm Yassine, a Computer Systems Engineering student at MedTech in Tunis. I research **LiDAR SLAM**, which is how a robot maps a place while working out where it is, and I build the hardware side too: **firmware, PCBs and vehicle electronics**.

I write down what I expect before I run an experiment, and I keep the predictions that turn out wrong. In my free time I reverse-engineer hardware.

**I'm looking for a capstone placement from January or February 2027** in robotics and SLAM, embedded systems and FPGA, automotive electronics, or embedded AI.

<a href="mailto:yassinemtibaa753@gmail.com"><img src="assets/btn-email.svg" height="42" alt="Email me"></a>&nbsp;
<a href="https://www.linkedin.com/in/yassin-mtibaa-992807252/"><img src="assets/btn-linkedin.svg" height="42" alt="LinkedIn"></a>

## Research: correct loop closures can make a map worse

KISS-SLAM prices one radian of rotation like one metre of position, so even accurate loop closures bend the path. Weighting rotation by 10³ removes most of that damage where it occurs:

<a href="https://github.com/yassinmtibaa/lidar-loop-closure-weighting"><img src="assets/result.svg" width="100%" alt="Absolute trajectory error, default versus weighted. KITTI 05, used for tuning: 0.661 to 0.364 metres, 45% less. KITTI 08, held-out test: 2.524 to 2.126 metres, 16% less."></a>

Sequences 06 and 07 barely changed. **[Code, report and every result, including the failed hypotheses →](https://github.com/yassinmtibaa/lidar-loop-closure-weighting)**

## Things I've built

<p align="center">
<a href="https://github.com/Ahmed-Hammoda/nabta"><img src="assets/card-nabta.svg" width="49%" alt="Nabta: a smart pot that waters itself and explains why, offline. Team project."></a>
<a href="https://github.com/Ahmed-Hammoda/cross-network-intrusion-analysis"><img src="assets/card-intrusion.svg" width="49%" alt="Intrusion detection: does an attack detector work on networks it has never seen? Team project."></a>
<a href="https://github.com/yassinmtibaa/ISS396-Junior-Project"><img src="assets/card-landmine.svg" width="49%" alt="Landmine robot: finds buried metal, then texts the GPS position to an operator."></a>
<a href="https://github.com/yassinmtibaa/Magnetic-Door-Window-Sensor"><img src="assets/card-door.svg" width="49%" alt="Door sensor: buzzer, LED and LCD alarm on an STM32 microcontroller."></a>
</p>

<sub>Click a card to open its code. Nabta and intrusion detection are team projects; on the second I handled the CICIoT2023 smart-device data. Also: [Minesweeper AI](https://github.com/yassinmtibaa/landmine) and a [TCP quiz game](https://github.com/yassinmtibaa/Project_TCP).</sub>

## Toolbox

<img src="assets/toolbox.svg" width="100%" alt="My tools drawn as the pins of a microcontroller. Hardware: STM32, ESP32, Raspberry Pi, KiCad, CAN bus, VHDL, C and C++. Software: ROS 2, KISS-SLAM, GTSAM, Gazebo, Python, MATLAB, Linux.">

## My year on GitHub

<img src="assets/activity.svg" width="100%" alt="My GitHub contributions from the last year drawn as a scanned city: each active day is a building, and taller means more contributions. Below it, my repositories by main language, led by Python.">

<sub>Every building is a day I contributed. Redrawn from live data every Monday.</sub>

## The route so far

<img src="assets/route.svg" width="100%" alt="My route. 2022: started at MedTech. 2024: STM32 door sensor. 2025: landmine robot, then joined LiDAR SLAM research. 2026: loop closure results. 2027: graduation.">
