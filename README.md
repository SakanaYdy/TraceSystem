# TraceSystem Usage Guide

## Overview
TraceSystem is an Android Legacy System Understanding Agent based on the V1 Technical Roadmap.
It analyzes Android projects to extract structure, components, and risks.

## Directory Structure
*   `analyzer/`: Core analysis logic (Project structure, Static analysis, Risk model).
*   `models/`: Data models for the intermediate representation.
*   `output/`: Generated reports (JSON & Markdown).
*   `main.py`: Entry point script.
*   `Implementation_Plan.md`: Detailed implementation plan.
*   `技术路线.md`: Original roadmap.

## How to Run
```bash
python main.py --target <path_to_android_project> --output <path_to_output_dir>
```

## Example
```bash
python main.py --target "d:\nju\源代码解析\SourceCode\test\smartplanner" --output "d:\nju\源代码解析\TraceSystem\output"
```

## Output
*   `project_structure.json`: Machine-readable analysis result.
*   `risk_report.md`: Human-readable risk assessment.
