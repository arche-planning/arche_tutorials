#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arche Maintainers
"""Wrapper so `ros2 run arche_examples mobile_manipulator_demo.py` works."""
import sys
from arche_examples.mobile_manipulator_demo import main

if __name__ == '__main__':
    sys.exit(main())
