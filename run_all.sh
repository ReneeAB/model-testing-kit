#!/bin/bash
# Runs all four launch checks and saves a dated report.

PYTHON=".venv/bin/python3"
REPORT="report_$(date +%d-%m-%Y_%H-%M).txt"

{
  echo "MODEL LAUNCH KIT REPORT"
  echo "Date: $(date)"
  echo

  for script in models_check json_check tool_check error_check; do
    echo "=============================="
    echo "CHECK: $script"
    echo "=============================="
    $PYTHON "$script.py" | tr ',' '\n'
    echo
  done
} | tee "$REPORT"

echo "Saved to $REPORT"
