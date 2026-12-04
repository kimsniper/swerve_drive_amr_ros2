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
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    mapping_share = Path(
        get_package_share_directory("robot_mapping")
    )

    use_sim_time_argument = DeclareLaunchArgument(
        "use_sim_time",
        default_value="true",
        description="Use the simulation clock.",
    )

    slam_config_argument = DeclareLaunchArgument(
        "slam_config",
        default_value=str(
            mapping_share / "config" / "slam_toolbox.yaml"
        ),
        description="SLAM Toolbox parameter file.",
    )

    slam_toolbox = Node(
        package="slam_toolbox",
        executable="async_slam_toolbox_node",
        name="slam_toolbox",
        output="screen",
        parameters=[
            LaunchConfiguration("slam_config"),
            {
                "use_sim_time": LaunchConfiguration(
                    "use_sim_time"
                )
            },
        ],
    )

    map_saver_server = Node(
        package="nav2_map_server",
        executable="map_saver_server",
        name="map_saver_server",
        output="screen",
        parameters=[
            {
                "use_sim_time": LaunchConfiguration(
                    "use_sim_time"
                ),
                "save_map_timeout": 5.0,
                "free_thresh_default": 0.196,
                "occupied_thresh_default": 0.65,
            }
        ],
    )

    lifecycle_manager = Node(
        package="nav2_lifecycle_manager",
        executable="lifecycle_manager",
        name="lifecycle_manager_slam",
        output="screen",
        parameters=[
            {
                "use_sim_time": LaunchConfiguration(
                    "use_sim_time"
                ),
                "autostart": True,
                "node_names": ["map_saver_server"],
            }
        ],
    )

    return LaunchDescription(
        [
            use_sim_time_argument,
            slam_config_argument,
            slam_toolbox,
            map_saver_server,
            lifecycle_manager,
        ]
    )
