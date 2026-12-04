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
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    navigation_share = Path(
        get_package_share_directory("robot_navigation")
    )
    nav2_bringup_share = Path(
        get_package_share_directory("nav2_bringup")
    )

    use_sim_time_argument = DeclareLaunchArgument(
        "use_sim_time",
        default_value="true",
        description="Use the simulation clock.",
    )

    autostart_argument = DeclareLaunchArgument(
        "autostart",
        default_value="true",
        description="Automatically activate Nav2.",
    )

    nav2_params_file_argument = DeclareLaunchArgument(
        "nav2_params_file",
        default_value=str(
            navigation_share / "config" / "nav2.yaml"
        ),
        description="Nav2 parameter file.",
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(
                nav2_bringup_share
                / "launch"
                / "navigation_launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": LaunchConfiguration(
                "use_sim_time"
            ),
            "params_file": LaunchConfiguration(
                "nav2_params_file"
            ),
            "autostart": LaunchConfiguration("autostart"),
            "use_composition": "False",
        }.items(),
    )

    return LaunchDescription(
        [
            use_sim_time_argument,
            autostart_argument,
            nav2_params_file_argument,
            navigation,
        ]
    )
