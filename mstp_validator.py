import serial
import time
import re
from mstp_config1 import switches

# ==============================================================================
# Cisco IOS MSTP Automation Script
# ==============================================================================
# Description: This script connects to Cisco switches via serial console,
# validates the default MSTP configuration (Mode, Root Priority, VLAN Mapping),
# and prints the results to the console.
# ==============================================================================

def read_all_available(ser):
    output = ""
    while ser.in_waiting > 0:
        output += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
    return output

def check_mst_mode(output):
    if "spanning tree enabled protocol mstp" in output.lower():
        return True
    return False

def check_instance_vlan_mapping_cisco(output):
    match = re.search(r"instance\s+0\s+vlans\s+mapped:\s+([\d\-,]+)", output, re.IGNORECASE)
    
    if match:
        vlan_str = match.group(1)
        if "1-4094" in vlan_str or "1-409" in vlan_str:
            return True, vlan_str
        else:
            return False, vlan_str
    return False, "Not Found"

def check_root_priority_cisco(output):
    match = re.search(r"priority\s+(32768)", output, re.IGNORECASE)
    if match:
        return True
    return False

def get_connection(sw_name, switches):
    port = switches[sw_name]["serial_port"]
    baud = switches[sw_name].get("baudrate", 9600)

    try:
        ser = serial.Serial(port=port, baudrate=baud, timeout=1)
    except serial.SerialException as e:
        print(f"ERROR: Could not access port {port}. Details: {e}")
        return

    time.sleep(1)
    ser.reset_input_buffer()
    print(f"\n{sw_name} → Initializing connection ({port} @ {baud})...")

    ser.write(b"\r\n")
    time.sleep(1)
    
    admin_sent = False
    
    for _ in range(5):
        output = read_all_available(ser).lower()
        
        if "username:" in output:
            print(f"{sw_name} → Username prompt detected, sending 'admin'...")
            ser.write(b"admin\r\n") 
            time.sleep(1)
        
        elif "password:" in output:
            print(f"{sw_name} → Password prompt detected, sending password...")
            ser.write(b"cisco\r\n") 
            time.sleep(1)
            
        elif ">" in output:
            print(f"{sw_name} → User exec mode detected (>), entering enable mode...")
            ser.write(b"enable\r\n")
            time.sleep(1)
            
        elif "#" in output:
            print(f"{sw_name} → Privileged EXEC mode (#) ready.")
            ser.write(b"terminal length 0\r\n") 
            time.sleep(0.5)
            read_all_available(ser) 
            break
        
        else:
            ser.write(b"\r\n")
            time.sleep(1)

    print(f" --- CISCO MSTP VALIDATION: STEP 1 ---")
    
    ser.write(b"show spanning-tree summary\r\n")
    time.sleep(2)
    output = read_all_available(ser)
    
    if check_mst_mode(output):
        print(f"{sw_name} → OK: Default STP mode is MSTP.")
    else:
        print(f"{sw_name} → FAIL: Default STP mode is NOT MSTP.")

    ser.write(b"show spanning-tree mst 0\r\n") 
    time.sleep(2)
    output = read_all_available(ser)

    if check_root_priority_cisco(output):
        print(f"{sw_name} → OK: Default Instance 0 priority is correct (32768).")
    else:
        print(f"{sw_name} → FAIL: Default Instance 0 priority is incorrect.")

    ser.write(b"show spanning-tree mst configuration\r\n")
    time.sleep(2)
    output = read_all_available(ser)

    match_revision = re.search(r"revision\s+(\d+)", output, re.IGNORECASE)
    if match_revision:
        revision = match_revision.group(1)
        print(f"{sw_name} → Current Revision Number: {revision}")
        if revision == "0":
             print(f"{sw_name} → ✅ OK: Default Revision is 0.")
    else:
        print(f"{sw_name} → FAIL: Could not read Revision Number.")

    match_name = re.search(r"name\s+\[(.*)\]", output, re.IGNORECASE)
    if match_name:
        region_name = match_name.group(1)
        print(f"{sw_name} → MST Region Name: '{region_name}'")
    else:
        print(f"{sw_name} → FAIL: Could not read Region Name.")

    is_valid_map, map_str = check_instance_vlan_mapping_cisco(output)
    if is_valid_map:
        print(f"{sw_name} → OK: Instance 0 VLAN Mapping is correct (Default/All VLANs).")
    else:
        print(f"{sw_name} → FAIL: Instance 0 VLAN Mapping format unexpected: {map_str}")

    ser.close()
    print(f"{sw_name} → Connection closed.\n")

def main():
    if not switches:
        print("No switch configuration found in 'mstp_config1.py'.")
        return
        
    for sw_name in switches:
        get_connection(sw_name, switches)

if __name__ == "__main__":
    main()