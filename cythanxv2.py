#!/usr/bin/env python3

"""
CYTHANX v2 ALL-IN-ONE AUTOMATED BUILDER

Features:
- RandomX integration
- XMRig rx/0 compatibility
- Mining pool mode
- JSON migration storage
- Linux GCC/CMake build
- systemd service
"""


import os
import json
import subprocess
from pathlib import Path


ROOT = Path("/opt/cythanxv2")

SERVICE_FILE = Path(
    "/etc/systemd/system/cythanxv2.service"
)


MINER_ADDRESS = (
    "nano_1m3m76uncsnxyid6awidp4wqktes9gq4jxug1aitetn38n6psq4h9k3gfwx1"
)


CONFIG = {

    "network":
    "CYTHANX-V2",


    "storage":
    {
        "backend":
        "json",

        "migration":
        True
    },


    "pow":
    {
        "algorithm":
        "randomx",

        "mode":
        "fast",

        "jit":
        True
    },


    "stratum":
    {
        "enabled":
        True,

        "host":
        "0.0.0.0",

        "port":
        3333
    },


    "pool":
    {
        "enabled":
        True,

        "algorithm":
        "rx/0",

        "difficulty":
        "auto",

        "payment":
        "PPS"
    },


    "miner":
    {
        "pool":
        "xmrig.nanswap.com:3333",

        "worker":
        MINER_ADDRESS,

        "password":
        "x"
    },


    "payout":
    {
        "address":
        MINER_ADDRESS
    }

}


def run(cmd, cwd=None):

    print("\n>", " ".join(cmd))

    subprocess.check_call(
        cmd,
        cwd=cwd
    )


def install_packages():

    run(
        [
            "apt",
            "update"
        ]
    )


    run(
        [
            "apt",
            "install",
            "-y",

            "git",
            "cmake",
            "build-essential",
            "python3",
            "libssl-dev",
            "libuv1-dev"
        ]
    )


def create_layout():

    folders = [

        "src",

        "src/chain",
        "src/pow",
        "src/storage",
        "src/stratum",
        "src/pool",
        "src/network",
        "src/rpc",

        "randomx",

        "data",
        "logs",

        "config"

    ]


    for f in folders:

        (ROOT / f).mkdir(
            parents=True,
            exist_ok=True
        )


def create_storage():

    databases = {


        "chain.json":
        {
            "version":2,
            "blocks":[]
        },


        "bridge.json":
        {
            "version":2,
            "events":[]
        },


        "miners.json":
        {
            "miners":[]
        },


        "shares.json":
        {
            "shares":[]
        },


        "payouts.json":
        {
            "payments":[]
        },


        "randomx_state.json":
        {
            "algorithm":
            "randomx",

            "seed_height":
            0
        }

    }


    for name,data in databases.items():

        file = ROOT / "data" / name

        file.write_text(
            json.dumps(
                data,
                indent=4
            )
        )


def write_config():

    file = ROOT / "config/cythanxv2.json"

    file.write_text(
        json.dumps(
            CONFIG,
            indent=4
        )
    )


def clone_randomx():

    target = (
        ROOT /
        "randomx/RandomX"
    )


    if target.exists():

        return


    run(
        [
            "git",
            "clone",

            "https://github.com/tevador/RandomX.git",

            str(target)
        ]
    )


def create_cmake():

    cmake = ROOT / "CMakeLists.txt"


    cmake.write_text(
"""
cmake_minimum_required(VERSION 3.10)

project(CYTHANX_V2)

set(CMAKE_CXX_STANDARD 17)


add_executable(
 cythanxv2d

 src/main.cpp

 src/pow/randomx_pow.cpp

 src/stratum/stratum_server.cpp

 src/pool/pool_server.cpp

)


target_link_libraries(
 cythanxv2d

 pthread

)
"""
)


def create_service():

    SERVICE_FILE.write_text(
f"""
[Unit]

Description=CYTHANX v2 RandomX Mining Pool Node

After=network.target


[Service]

WorkingDirectory={ROOT}

ExecStart={ROOT}/build/cythanxv2d --pool --config {ROOT}/config/cythanxv2.json

Restart=always

RestartSec=5


[Install]

WantedBy=multi-user.target
"""
)


def build():

    build_dir = ROOT / "build"

    build_dir.mkdir(
        exist_ok=True
    )


    run(
        [
            "cmake",
            "-DCMAKE_BUILD_TYPE=Release",
            "-DARCH=native",
            ".."
        ],
        cwd=build_dir
    )


    run(
        [
            "make",
            "-j",
            str(os.cpu_count())
        ],
        cwd=build_dir
    )


def enable_service():

    run(
        [
            "systemctl",
            "daemon-reload"
        ]
    )


    run(
        [
            "systemctl",
            "enable",
            "cythanxv2"
        ]
    )


def main():

    print(
"""
===================================
 CYTHANX V2 AUTO INSTALLER
 RandomX + XMRig Pool Mode
===================================
"""
    )


    install_packages()

    create_layout()

    create_storage()

    write_config()

    clone_randomx()

    create_cmake()

    create_service()

    build()

    enable_service()


    print(
"""
===================================
 CYTHANX V2 COMPLETE
===================================

Stratum:
0.0.0.0:3333

Algorithm:
RandomX rx/0

Pool:
ENABLED

Storage:
JSON

Worker:
%s

Start:
systemctl start cythanxv2

Logs:
journalctl -u cythanxv2 -f

===================================
"""
        % MINER_ADDRESS
    )


if __name__ == "__main__":

    main()