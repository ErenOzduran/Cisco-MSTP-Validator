# Cisco MSTP Validator

**Developer:** Eren Ozduran
**Language:** Python3
**License:** MIT

# Overview
**Cisco MSTP Validator** is a Python-based network automation tool designed to verify Multiple Spanning Tree Protocol (MSTP) configurations on Cisco IOS switches. 

Instead of manually checking each switch via console, this script automates the validation process by connecting to devices over a serial interface, parsing CLI outputs, and comparing them against standard Cisco default parameters (Root Priority, Revision Number, and VLAN-Instance Mapping).

This project demonstrates **Network Automation**, **Serial Communication**, and **Regex Parsing** capabilities using Python.

# Features
* **Automated Serial Connection:** Handles serial communication with Cisco switches (User & Privileged EXEC modes).
* **Configuration Validation:**
    * Verifies STP Mode (MSTP).
    * Checks Instance 0 Root Priority (Default: 32768).
    * Validates MST Revision Number.
    * Confirms VLAN-to-Instance mappings (Instance 0 default coverage).
* **Dynamic Parsing:** Uses Regular Expressions (Regex) to parse `show spanning-tree` outputs robustly.
* **Cross-Platform:** Works on Linux (e.g., `/dev/ttyUSB0`) and Windows (e.g., `COM3`).

# Prerequisites
* Python 3.6+
* Physical connection to a Cisco Switch (Console Cable)
* `pyserial` library

# Installation

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/ErenOzduran/Cisco-MSTP-Validator.git](https://github.com/ErenOzduran/Cisco-MSTP-Validator.git)
    cd Cisco-MSTP-Validator
    ```

2.  **Install Dependencies**
    ```bash
    pip install pyserial
    ```

# Configuration

Edit the `mstp_config1.py` file to define your switch connection parameters.

```python
switches = {
    "Switch_1": {
        "serial_port": "/dev/ttyUSB0",  # Update for your system (e.g., COM3 for Windows)
        "baudrate": 9600                # Standard Cisco Console Baud Rate
    }
}
```

# Usage 
```sudo python3 mstp_validator.py
```

# Example Output
🔌 Switch_1 → Initializing connection (/dev/ttyUSB0 @ 9600)...
Switch_1 → Privileged EXEC mode (#) ready.
--- MSTP VALIDATION: STEP 1 (CISCO) ---
Switch_1 →  OK: Default STP mode is MSTP.
Switch_1 →  OK: Default Instance 0 priority is correct (32768).
Switch_1 →  Current Revision Number: 0
Switch_1 → OK: Default Revision is 0.
Switch_1 →  OK: Instance 0 VLAN Mapping is correct (Default/All VLANs).
Switch_1 → Connection closed.

**Disclaimer**
This tool is intended for educational and testing purposes. Always test automation scripts in a lab environment before deploying them to production networks.
