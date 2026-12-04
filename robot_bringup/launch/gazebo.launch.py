# Copyright 2026 Mezael Docoy
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    RegisterEventHandler,
)
from launch.event_handlers import OnProcessExit
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
)
from launch_ros.actions import Node


def generate_launch_description():
    description_share = Path(
        get_package_share_directory("robot_description")
    )
    control_share = Path(
        get_package_share_directory("robot_control")
    )
    sim_share = Path(
        get_package_share_directory("robot_sim")
    )
    gazebo_share = Path(
        get_package_share_directory("gazebo_ros")
    )

    robot_xacro = description_share / "urdf" / "robot.urdf.xacro"
    controllers_file = control_share / "config" / "controllers.yaml"
    rviz_config = description_share / "rviz" / "robot.rviz"
    default_world = sim_share / "worlds" / "mapping.world"

    rviz_argument = DeclareLaunchArgument(
        "rviz",
        default_value="false",
        description="Start RViz2 with the robot configuration.",
    )

    world_argument = DeclareLaunchArgument(
        "world",
        default_value=str(default_world),
        description="Gazebo world file.",
    )

    slam_argument = DeclareLaunchArgument(
        "slam",
        default_value="false",
        description="Start SLAM Toolbox in mapping mode.",
    )

    cmd_vel_adapter_argument = DeclareLaunchArgument(
        "cmd_vel_adapter",
        default_value="false",
        description="Convert Nav2 Twist commands to TwistStamped.",
    )

    nav2_argument = DeclareLaunchArgument(
        "nav2",
        default_value="false",
        description="Start Nav2 navigation servers.",
    )

    robot_description = {
        "robot_description": Command(
            [
                FindExecutable(name="xacro"),
                " ",
                str(robot_xacro),
                " ",
                "controllers_file:=",
                str(controllers_file),
            ]
        )
    }

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(gazebo_share / "launch" / "gazebo.launch.py")
        ),
        launch_arguments={
            "verbose": "true",
            "world": LaunchConfiguration("world"),
        }.items(),
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[robot_description],
    )

    spawn_robot = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-entity",
            "swerve_drive_amr",
            "-topic",
            "robot_description",
            "-x",
            "0.0",
            "-y",
            "0.0",
            "-z",
            "0.15",
        ],
        output="screen",
    )

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "60",
        ],
        output="screen",
    )

    swerve_drive_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "swerve_drive_controller",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "60",
        ],
        output="screen",
    )

    spawn_joint_state_broadcaster = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[joint_state_broadcaster_spawner],
        )
    )

    spawn_swerve_drive_controller = RegisterEventHandler(
        OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[swerve_drive_controller_spawner],
        )
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", str(rviz_config)],
        parameters=[{"use_sim_time": True}],
        output="screen",
        condition=IfCondition(LaunchConfiguration("rviz")),
    )

    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(
                Path(
                    get_package_share_directory(
                        "robot_estimation"
                    )
                )
                / "launch"
                / "localization.launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": "true",
        }.items(),
    )

    mapping = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(
                Path(
                    get_package_share_directory("robot_mapping")
                )
                / "launch"
                / "mapping.launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": "true",
        }.items(),
        condition=IfCondition(LaunchConfiguration("slam")),
    )

    twist_stamper = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(
                Path(
                    get_package_share_directory(
                        "robot_navigation"
                    )
                )
                / "launch"
                / "cmd_vel_adapter.launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": "true",
        }.items(),
        condition=IfCondition(
            LaunchConfiguration("cmd_vel_adapter")
        ),
    )

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(
                Path(
                    get_package_share_directory(
                        "robot_navigation"
                    )
                )
                / "launch"
                / "navigation.launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": "true",
            "autostart": "true",
        }.items(),
        condition=IfCondition(LaunchConfiguration("nav2")),
    )

    return LaunchDescription(
        [
            rviz_argument,
            world_argument,
            slam_argument,
            cmd_vel_adapter_argument,
            nav2_argument,
            gazebo,
            robot_state_publisher,
            spawn_robot,
            spawn_joint_state_broadcaster,
            spawn_swerve_drive_controller,
            rviz,
            localization,
            mapping,
            twist_stamper,
            nav2,
        ]
    )
