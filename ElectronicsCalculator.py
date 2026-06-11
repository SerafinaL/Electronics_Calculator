"""
Electronics calculator with a menu for various useful calculations
Menu:
1. Voltage divider
2. LED current
3. RC cutoff frequency
4. Op amp gain

To be added:
Thevenin voltage
Thevenin resistance
E12 resistor finder
File saving (save calc, y/n)

Graphs to be added using matplotlib:
RC charging curve
RC discharge curve
Bode plots?

RC time constant?
Cap or L reactance?
Resonant freq?
Voltage regulator power dissipation?
Battery life estimator?

GUI?
using tkinter

Other projects:
CSV data anaylser? Finds max, min, average etc
Resistor colour code decoder

"""
import math

# ========= Helpers =========

def get_positive_float(prompt):
    while True:
        try:
            value = float(input(prompt))

            if value <= 0:
                print("Value must be positive")
                continue

            return value
        except ValueError:
            print("Please enter a valid number.")


def get_float(prompt):
    while True: 
        try:
            value = float(input(prompt))
            return value
        
        except ValueError:
            print("Please enter a valid number.")

def get_supply_and_forward_voltage():

    while True:
        v_supply = get_float("Enter the supply voltage (V): ")
        v_forward = get_float("Enter the LED forward voltage (V): ")

        if v_supply > v_forward:
            return v_supply, v_forward

        print("Supply voltage must be greater than forward voltage.")






# ========= Calculations =========

def voltage_divider(r1, r2, vin):
    return vin * (r2 / (r1 + r2))


def led_current(v_supply, v_forward, resistance):
    return ((v_supply - v_forward) / resistance) * 1000


def rc_cutoff_frequency(resistance, capacitance):

    cutoff_freq = 1 / (2 * math.pi * resistance * capacitance)
    
    if cutoff_freq < 250:
        freq_range = 'bass'
    elif cutoff_freq < 4000:
        freq_range = 'mid'
    else:
        freq_range = 'treble'
    
    return cutoff_freq, freq_range

def inverting_op_amp_gain(rf, r1):
    return -rf / r1

def non_inverting_op_amp_gain(rf, r1):
    return 1 + (rf / r1)


# ========= Menus ========= 

def voltage_divider_menu():
        r1 = get_positive_float("Enter the first resistance (ohms): ")
        r2 = get_positive_float("Enter the second resistance (ohms): ")
        vin = get_float("Enter the input voltage (V): ")
        
        vout = voltage_divider(r1, r2, vin)
        print(f"Output voltage: {vout:.2f} V")


def led_current_menu():

    v_supply, v_forward = get_supply_and_forward_voltage()
    r = get_positive_float("Enter the resistance (ohms): ")

    current = led_current(v_supply, v_forward, r)

    print(f"LED current: {current:.2f} mA")


def rc_cutoff_frequency_menu():

        resistance = get_positive_float("Enter resistance in ohms: ")
        capacitance = get_positive_float("Enter capacitance in farads: ")

        freq, freq_range = rc_cutoff_frequency(resistance, capacitance)
        print(f"Cutoff frequency: {freq:.2f} Hz")
        print(f"Frequency range: {freq_range}")

def op_amp_gain_menu():
    rf = get_positive_float("Enter feedback resistance in ohms: ")
    r1 = get_positive_float("Enter r1 in ohms: ")
    vin = get_float("Enter input voltage (V): ")

    while True:
        amp_type = input("Enter '1' for inverting or '2' for non-inverting configuration: ")
        
        if amp_type == '1':
            gain = inverting_op_amp_gain(rf, r1, vin)
            break
        elif amp_type == '2':
            gain = non_inverting_op_amp_gain(rf, r1, vin)
            break
        else:
            print('Invalid option.')
    
    vout = gain * vin
   
    print(f"Voltage gain: {gain:.2f}")
    print(f"Output voltage: {vout:.2f} V")


# ========= Main Program =========

menu_options = {
    "1": {
        "name": "Voltage Divider",
        "function": voltage_divider_menu
    },
    "2": {
        "name": "LED Current",
        "function": led_current_menu
    },
    "3": {
        "name": "RC Cutoff Frequency",
        "function": rc_cutoff_frequency_menu
    },
    "4": {"name": "Op Amp Gain",
          "function": op_amp_gain_menu}
}


while True:
    print("\n--- Electronics Calculator ---")
    print("0. Exit")
    for key, option in menu_options.items():
        print(f"{key}. {option['name']}")

    choice = input("Select an option: ")

    if choice == "0":
        print("Goodbye!")
        break

    elif choice in menu_options:
        try:
            menu_options[choice]["function"]()
        except ValueError as error:
            print(f"Input error: {error}")

    else:
        print("Invalid option.")