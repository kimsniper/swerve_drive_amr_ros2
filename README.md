# Swerve Drive AMR ROS 2

Simulation-only ROS 2 Humble application for a four-module swerve-drive autonomous mobile robot. It supports holonomic motion (forward, sideways, and rotation), Gazebo Classic simulation, RViz visualization, online mapping with SLAM Toolbox, odometry fusion with `robot_localization`, Nav2 goal navigation, and keyboard teleoperation.

The reusable ROS 2 Control plugin is maintained separately in [`swerve_drive_controller`](https://github.com/kimsniper/swerve_drive_controller.git). **Both repositories are required in the same workspace.**

## Requirements

- Ubuntu 22.04 and ROS 2 Humble
- Gazebo Classic with `gazebo_ros` and `gazebo_ros2_control`
- ROS 2 Control and ROS 2 Controllers
- RViz2, SLAM Toolbox, Nav2, and `robot_localization`
- `xacro`, `robot_state_publisher`, and `generate_parameter_library`
- `colcon` and `rosdep`

Install ROS 2 Humble first, then install the repository's ROS dependencies using `rosdep` as shown below. Gazebo Classic and graphical RViz/Gazebo use a desktop environment with working graphics support.

## Workspace setup

```bash
mkdir -p ~/swerve_drive_amr_ws/src
cd ~/swerve_drive_amr_ws/src
git clone https://github.com/kimsniper/swerve_drive_controller.git
git clone https://github.com/kimsniper/swerve_drive_amr_ros2.git

source /opt/ros/humble/setup.bash
cd ~/swerve_drive_amr_ws
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro humble -y
colcon build --symlink-install
source install/setup.bash
```

If `rosdep` has not been initialized on the machine, run `sudo rosdep init` once before `rosdep update`.

In each new terminal, source the environment:

```bash
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
source ~/swerve_drive_amr_ws/install/setup.bash
```

## Packages

| Package | Responsibility |
|---|---|
| `robot_description` | Robot URDF/Xacro and RViz configuration |
| `robot_control` | Swerve controller and joint-state broadcaster configuration |
| `robot_sim` | Gazebo mapping world |
| `robot_estimation` | EKF fusion of wheel odometry and simulated IMU |
| `robot_mapping` | Online SLAM Toolbox and map-saving service |
| `robot_navigation` | Nav2 configuration, launch, and `Twist`-to-`TwistStamped` adapter |
| `robot_teleop` | C++ keyboard teleoperation node |
| `robot_bringup` | Main Gazebo, RViz, mapping, localization, and navigation launch |

## Launch

The main entry point is `robot_bringup/launch/gazebo.launch.py`.

**Gazebo and RViz with online SLAM and Nav2:**

```bash
ros2 launch robot_bringup gazebo.launch.py \
  gui:=true rviz:=true slam:=true cmd_vel_adapter:=true nav2:=true
```

**Online SLAM without Nav2:**

```bash
ros2 launch robot_bringup gazebo.launch.py \
  gui:=false rviz:=true slam:=true nav2:=false cmd_vel_adapter:=false
```

**Basic simulation:**

```bash
ros2 launch robot_bringup gazebo.launch.py
```

The main launch supports `gui`, `rviz`, `slam`, `cmd_vel_adapter`, `nav2`, and `world` arguments. Use `gui:=false` to run Gazebo physics without its graphical client. RViz and Gazebo can run together with `gui:=true rviz:=true`.

### Navigate in RViz

With online SLAM and Nav2 running:

1. Wait until the robot, LiDAR scan, and occupancy map appear.
2. Use `map` as the RViz fixed frame.
3. Select **2D Goal Pose** and click-drag in known, obstacle-free map space to choose a destination and heading.
4. Wait for Nav2 to finish before setting another goal.

RViz, SLAM, and EKF must use simulation time. Do not send manual teleoperation commands while Nav2 is driving the robot.

### Keyboard teleoperation

Start the simulation with the command adapter enabled but Nav2 disabled:

```bash
ros2 launch robot_bringup gazebo.launch.py \
  gui:=false rviz:=true slam:=true cmd_vel_adapter:=true nav2:=false
```

In a second terminal, after sourcing the workspace:

```bash
ros2 run robot_teleop robot_teleop_node
```

| Keys | Action |
|---|---|
| `w` / `s` | Forward / backward |
| `j` / `l` | Move sideways left / right |
| `a` / `d` | Rotate left / right |
| `q` / `e` | Forward while rotating |
| `z` / `c` | Backward while rotating |
| `x` | Stop |
| `r` / `f` | Increase / decrease linear speed |
| `t` / `g` | Increase / decrease angular speed |
| Ctrl+C | Exit teleoperation |

The keyboard node publishes `geometry_msgs/msg/Twist` to `/cmd_vel`. The adapter in `robot_navigation` stamps the command using simulation time and forwards `geometry_msgs/msg/TwistStamped` to the swerve controller. Keep the teleoperation terminal focused.

### Save an online map

With `slam:=true`, the mapping launch starts a lifecycle-managed map saver. Save the current occupancy map with:

```bash
mkdir -p ~/swerve_drive_amr_ws/src/swerve_drive_amr_ros2/robot_mapping/maps
ros2 run nav2_map_server map_saver_cli -f \
  ~/swerve_drive_amr_ws/src/swerve_drive_amr_ros2/robot_mapping/maps/mapping
```

This writes the map image and YAML metadata. This repository's normal navigation workflow uses **online SLAM**; a saved-map AMCL launch is not provided.

## Important interfaces

| Interface | Purpose |
|---|---|
| `/scan` | Simulated 360-degree LiDAR |
| `/imu/data` | Simulated IMU |
| `/swerve_drive_controller/odom` | Raw swerve wheel odometry |
| `/odometry/filtered` | EKF-filtered odometry used by Nav2 |
| `/map` | Live occupancy map from SLAM Toolbox |
| `/cmd_vel` (`Twist`) | Nav2 or keyboard command into the adapter |
| `/swerve_drive_controller/cmd_vel` (`TwistStamped`) | Swerve controller command input |

The transform chain is `map -> odom -> base_footprint -> base_link`, with sensor and wheel frames attached to the robot. SLAM Toolbox publishes `map -> odom`; the EKF publishes `odom -> base_footprint`; `robot_state_publisher` publishes robot-link transforms. The swerve controller's odometry TF output is disabled to avoid duplicate publishers.

The EKF fuses wheel velocity and IMU yaw rate in planar mode. Nav2 uses NavFn for global planning and holonomic DWB for local control. The simulation includes a bounded world with walls and obstacles.

## Configuration files

- `robot_description/urdf/robot.urdf.xacro`: robot geometry, joints, and simulated sensors
- `robot_description/rviz/robot.rviz`: RViz displays and tools
- `robot_control/config/controllers.yaml`: swerve controller parameters
- `robot_sim/worlds/mapping.world`: Gazebo environment
- `robot_estimation/config/ekf.yaml`: odometry and IMU fusion
- `robot_mapping/config/slam_toolbox.yaml`: online mapping
- `robot_navigation/config/nav2.yaml`: planning, control, costmaps, and velocity smoothing

## Build and test

From the workspace root with ROS 2 sourced:

```bash
cd ~/swerve_drive_amr_ws
colcon build --symlink-install
source install/setup.bash
colcon test --packages-select \
  robot_bringup robot_control robot_description \
  robot_estimation robot_mapping robot_navigation \
  robot_sim robot_teleop swerve_drive_controller
colcon test-result --verbose
```

Useful runtime checks:

```bash
ros2 control list_controllers
ros2 topic list
ros2 topic echo /odometry/filtered --once
ros2 run tf2_ros tf2_echo map base_footprint
```

## Scope and license

This repository is for **simulation only**. Hardware drivers, physical robot safety integration, and saved-map AMCL localization are not included.

Licensed under Apache-2.0. See [LICENSE](LICENSE).
