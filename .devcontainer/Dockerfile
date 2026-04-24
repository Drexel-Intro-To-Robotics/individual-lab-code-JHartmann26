#FROM osrf/ros:noetic-desktop-full
FROM nag92/drexel_lab_core:latest
#FROM my_build
#FROM drexel_labs
# # Minimal setup

ARG DEBIAN_FRONTEND=noninteractive

SHELL [ "/bin/bash" , "-c" ]

RUN apt-get update \
 && apt-get install -y --no-install-recommends locales lsb-release curl gnupg2 ca-certificates \
 && locale-gen en_US en_US.UTF-8 \
 && update-locale LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 \
 && rm -rf /var/lib/apt/lists/*

ENV LANG=en_US.UTF-8
ENV LC_ALL=en_US.UTF-8

RUN rm -f /etc/apt/sources.list.d/ros-latest.list \
 && curl -fsSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc \
 | gpg --dearmor -o /usr/share/keyrings/ros-archive-keyring.gpg \
 && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros/ubuntu focal main" \
 > /etc/apt/sources.list.d/ros1-latest.list

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
    ros-noetic-joint-trajectory-controller \
    python3-rosdep \
    gedit \
    git \
    vim \
    net-tools \
 && rm -rf /var/lib/apt/lists/*

RUN echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
RUN echo "if [ -f /opt/ros/noetic/setup.zsh ]; then source /opt/ros/noetic/setup.zsh; fi" >> ~/.zshrc

# Install turtlebot stuff

# # Build the Catkin workspace and ensure it's sourced
RUN source /opt/ros/noetic/setup.bash \
 && cd /turtlebot3_ws \
 && catkin_make \
 && source /turtlebot3_ws/devel/setup.bash
RUN echo "source /turtlebot3_ws/devel/setup.bash" >> ~/.bashrc
RUN echo "if [ -f /turtlebot3_ws/devel/setup.zsh ]; then source /turtlebot3_ws/devel/setup.zsh; fi" >> ~/.zshrc

# RUN echo "export ROS_HOSTNAME=10.0.0.184" >> ~/.bashrc
# RUN echo "export ROS_MASTER_URI=http://10.0.0.184:11311" >> ~/.bashrc


RUN echo "export ROS_HOSTNAME=localhost" >> ~/.bashrc
RUN echo "export ROS_MASTER_URI=http://localhost:11311" >> ~/.bashrc
RUN echo "export ROS_HOSTNAME=localhost" >> ~/.zshrc
RUN echo "export ROS_MASTER_URI=http://localhost:11311" >> ~/.zshrc
RUN echo "export QT_X11_NO_MITSHM=1" >> ~/.bashrc
RUN echo "export QT_X11_NO_MITSHM=1" >> ~/.zshrc
RUN echo "export LIBGL_ALWAYS_INDIRECT=1" >> ~/.bashrc
RUN echo "export LIBGL_ALWAYS_INDIRECT=1" >> ~/.zshrc


RUN echo "export OPENCR_PORT=/dev/ttyACM0" >> ~/.bashrc
RUN echo "export OPENCR_MODEL=om_with_tb3_noetic" >> ~/.bashrc
RUN  echo "export LDS_MODEL=LDS-02" >> ~/.bashrc
RUN echo "export OPENCR_PORT=/dev/ttyACM0" >> ~/.zshrc
RUN echo "export OPENCR_MODEL=om_with_tb3_noetic" >> ~/.zshrc
RUN echo "export LDS_MODEL=LDS-02" >> ~/.zshrc
# Set the working folder at startup
# RUN echo "if [ -f ${WORKSPACE}/install/setup.bash ]; then source ${WORKSPACE}/install/setup.bash; fi" >> /home/ros/.bashrc

# RUN apt install -y chrony
# RUN echo "allow 192.168.0.191/24 >>  /etc/chrony/chrony.conf
# RUN echo "local stratum 10 >>  /etc/chrony/chrony.conf
WORKDIR /catkin_ws
