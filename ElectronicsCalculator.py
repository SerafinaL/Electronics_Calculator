"""
Electronics calculator with a menu for various useful calculations
Menu:
1. Voltage divider
2. LED current
3. RC cutoff frequency
4. Op amp gain
5. Capacitative reactance
6. Inductive reactance
7. LC resonance
8. Nearest E12 series resistance
9. Resistor band colours decoder
10. Resistor band colours encoder
11. Voltage Ratio to dB
12. dB to Voltage Ratio
13. Power Ratio to dB
14. dB to Power Ratio
15. Number Prefix Converter

NEXT STEPS:
Be able to input numbers such as 10 m, 100u using the number prefix converter
fix other functions to be able to output numbers in prefix format

To be added:
Function to add prefixes, such as 4700000 -> 4.7 Mohms (for printing
resistor colour code for example)
Parallel resistance/series cap combiner
File saving (save calc, y/n)

Graphs to be added using matplotlib:
RC charging curve
RC discharge curve
Bode plots?

RC time constant?
Cap or L reactance?
Voltage regulator power dissipation?
Battery life estimator?

GUI?
using tkinter

Other projects:
CSV data anaylser? Finds max, min, average etc

"""
import math

DIGITS = {"b": 0, "br": 1, "r": 2, "o": 3, "y": 4, "g": 5, "blu": 6, "v": 7,
          "grey": 8, "w": 9}
MULTIPLIERS = {"b": 1, "br": 10, "r": 100, "o": 10**3, "y": 10**4, "g": 10**5, "blu": 10**6,
             "v": 10**7, "grey": 10**8, "w": 10**9, "go": 0.1, "s": 0.01}
TOLERANCES = {"br": 1, "r": 2, "o": 3, "y": 4, "g": 0.5, "blu": 0.25, "v": 0.1,
               "grey": 0.05, "go": 5, "s": 10}
TEMP_COEFF = {"b": 250, "br": 100, "r": 50, "o": 15, "y": 25, "g": 20, "blu": 10,
               "v": 5, "grey": 1}

DIGITS_TO_COLOURS = {}
for colour, digit in DIGITS.items():
    DIGITS_TO_COLOURS[str(digit)] = colour
MULTIPLIERS_TO_COLOURS = {}
for colour, multiplier in MULTIPLIERS.items():
    MULTIPLIERS_TO_COLOURS[multiplier] = colour
TOLERANCES_TO_COLOURS = {}
for colour, tolerance in TOLERANCES.items():
    TOLERANCES_TO_COLOURS[tolerance] = colour
TEMP_COEFF_TO_COLOURS = {}
for colour, temp_coeff in TEMP_COEFF.items():
    TEMP_COEFF_TO_COLOURS[temp_coeff] = colour

ABBR_TO_COLOUR = {"b": "black", "br": "brown", "r": "red", "o": "orange", "y": "yellow", "g": "green", "blu": "blue",
             "v": "violet", "grey": "grey", "w": "white", "go": "gold", "s": "silver"}

PREFIXES = {
    -15: "f",
    -12: "p",
    -9: "n",
    -6: "µ",
    -3: "m",
     0: "",
     3: "k",
     6: "M",
     9: "G",
    12: "T",
    15: "P"
}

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

# keep asking until they enter an integer or a ratio in the form a/b
# convert the input string to a float (deal with the division if present)
# try/except block
def get_ratio(prompt):
    while True:
        try:
            value = input(prompt)

            if "/" in value:
                numerator, denominator = value.split("/")
                return float(numerator) / float(denominator)

            return float(value)

        except ValueError:
            print("Please enter a valid number or ratio such as 3/2.")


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

def capacitive_reactance(f, c):
    return 1 / (2 * math.pi * f * c)

def inductive_reactance(f, l):
    return 2 * math.pi * f * l

def lc_resonance(l, c):
    return 1 / (2 * math.pi * math.sqrt(l * c))

def inverting_op_amp_gain(rf, r1):
    return -rf / r1

def non_inverting_op_amp_gain(rf, r1):
    return 1 + (rf / r1)

def generate_e12_series():
    E12_BASE = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
    e12_values = []

    for decade in [1, 10, 100, 1000, 10000]:
        for value in E12_BASE:
            e12_values.append(value * decade)
    
    return e12_values

def e12_series_resistor_finder(resistance):
    e12_series = generate_e12_series()

    if resistance <= e12_series[0]:
        return e12_series[0]
    
    if resistance >= e12_series[-1]:
        return e12_series[-1]
    
    for lower, upper in zip(e12_series, e12_series[1:]):
        if lower <= resistance <=upper:
            if resistance - lower < upper - resistance:
                return lower
            else:
                return upper
    
# Resistor colour code decoder
# Make dictionaries with key as colour, value as digits/tolerances
# User inputs colours using initials for speed : b (black), br (brown), r (red),
# o (orange), y (yellow), g (green), blu (blue), v (violet), grey, w (white), go (gold), s (silver)
# User inputs 4/5/6 colours 
# Colours separated by spaces, need to be split
# If 4/5 bands: Last colour is tolerance (if br, +- 1%, if r, +- 2% etc)
#               Second last colour is multiplier
#               Remaining colours are significant digits, ie. bands[:-2]
# If 6 ...
# Go from bands list to number
# Print number * multiplier and the tolerance

def resistor_decoder(bands):
    
    if len(bands) in (4,5):
        tolerance = TOLERANCES[bands[-1]]
        multiplier = MULTIPLIERS[bands[-2]]
    elif len(bands) == 6:
        temp_coeff = TEMP_COEFF[bands[-1]]
        tolerance = TOLERANCES[bands[-2]]
        multiplier = MULTIPLIERS[bands[-3]]
    else:
        raise ValueError("Number of bands must be 4, 5 or 6")

    # sig_bands could be ["y", "v"]
    if len(bands) in (4, 5):
        sig_bands = bands[:-2]
    else:
        sig_bands = bands[:-3]

    sig_digits = 0
    # for each colour, add its digit from the dictionary to the number sig_digits
    for colour in sig_bands:
        sig_digits = sig_digits * 10 + DIGITS[colour]

    resistance = sig_digits * multiplier

    temp_coeff = 0
    
    return resistance, tolerance, temp_coeff

# Resistor colour code encoder
# User inputs number, tolerance and temp coeff, number of bands (4,5 or 6)
# Scale the number until it has the correct number of significant digits
    # For N significant digits, the valid range is
    # 10^(N-1) <= scaled < 10^N
# Whatever you divided out becomes the multiplier
# Convert the digits to colours
# Convert multiplier to colour
# Convert tolerance to colour
# Convert temp coeff to colour
# return list of colours

# dealing with cases such as 999 4 band: becomes 99.9, rounds to 100,
# so instead of 100*10
# sig_digits should be 10 and multiplier 100 
# if sig_digits length > no_sig_digits,
# divide sig_digits by 10 and multiply the multiplier by 10

def resistor_encoder(number, tolerance, temp_coeff, no_bands):
    
    if no_bands == 4:
        no_sig_digits = 2
        if not (0.1 <= number <= 99 * 10**9):
            raise ValueError("Number outside range (0.1 - 99 * 10^9)")
    elif no_bands in (5, 6):
        no_sig_digits = 3
        if not (0.1 <= number <= 999 * 10**9):
            raise ValueError("Number outside range (0.1 - 999 * 10^9)")
    else:
        raise ValueError("Number of bands must be 4, 5 or 6")

    scaled = number
    multiplier = 1

    while scaled >= 10 ** no_sig_digits:
        scaled /= 10
        multiplier *= 10

    while scaled < 10 ** (no_sig_digits - 1):
        scaled *= 10
        multiplier /= 10
    
    scaled = round(scaled)

    if len(str(scaled)) > no_sig_digits:
        scaled /= 10
        multiplier *= 10

    scaled = int(scaled)
    scaled = str(scaled)

    bands =[]

    for digit in scaled:
        bands.append(DIGITS_TO_COLOURS[digit])
    
    bands.append(MULTIPLIERS_TO_COLOURS[multiplier])

    bands.append(TOLERANCES_TO_COLOURS[tolerance])

    if temp_coeff != 0:
        bands.append(TEMP_COEFF_TO_COLOURS[temp_coeff])

    return bands # list of coloured bands


def voltage_ratio_to_dB(voltage_ratio):
    return 20 * math.log(abs(voltage_ratio), 10)

def dB_to_voltage_ratio(dB):
    return math.pow(10, (dB/20))

def power_ratio_to_dB(power_ratio):
    return 10 * math.log(abs(power_ratio), 10)

def dB_to_power_ratio(dB):
    return math.pow(10, (dB/10))

# Convert numbers to Prefix number:
# Only certain multipliers have prefixes (1,2,3,6,9,12,15) -> every 1000

# get the exponent by getting the log_10(number)
# ie. 10 to the power of what gives that number?  ex. log 10(12000) = 4.079
# round down the result

# the engineering exponent is the nearest lower multiple of 3
# // rounds down (ex. 4//3 = 1, 1 * 3 = 3)

# find the scaled number (divide by engineering_exponent)

def number_to_prefixed_number(number): 

    if number == 0:
        return "0"
    
    exponent = math.floor(math.log10(abs(number)))

    engineering_exponent = (exponent // 3) * 3

    if engineering_exponent < -15 or engineering_exponent > 15:
        return "No prefix available for this number"

    scaled = number / (10 ** engineering_exponent)

    prefix = PREFIXES[engineering_exponent]

    return f'{scaled:g}{prefix}'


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

def capacitive_reactance_menu():
    frequency = get_positive_float("Enter a frequency in Hz: ")
    capacitance = get_positive_float("Enter a capacitance in F: ")

    reactance = capacitive_reactance(frequency, capacitance)
    print(f"Capacitative reactance: {reactance:.2f} ohms ")

def inductive_reactance_menu():
    frequency = get_positive_float("Enter a frequency in Hz: ")
    inductance = get_positive_float("Enter an inductance in Henry: ")

    reactance = inductive_reactance(frequency, inductance)
    print(f"Inductive reactance: {reactance:.2f} ohms ")

def lc_resonance_menu():
    inductance = get_positive_float("Enter an inductance in Henry: ")
    capacitance = get_positive_float("Enter a capacitance in F: ")

    resonance = lc_resonance(inductance, capacitance) 
    print(f"LC resonance: {resonance:.2f} Hz ")

def op_amp_gain_menu():
    rf = get_positive_float("Enter feedback resistance in ohms: ")
    r1 = get_positive_float("Enter r1 in ohms: ")
    vin = get_float("Enter input voltage (V): ")

    while True:
        amp_type = input("Enter '1' for inverting or '2' for non-inverting configuration: ")
        
        if amp_type == '1':
            gain = inverting_op_amp_gain(rf, r1)
            break
        elif amp_type == '2':
            gain = non_inverting_op_amp_gain(rf, r1)
            break
        else:
            print('Invalid option.')
    
    vout = gain * vin
   
    print(f"Voltage gain: {gain:.2f}")
    print(f"Output voltage: {vout:.2f} V")

def e12_series_resistor_finder_menu():
    resistance = get_positive_float("Enter a resistance (ohms): ")
    nearest = e12_series_resistor_finder(resistance)
    print(f"Nearest E12 series resistance: {nearest} ohms")

def resistor_decoder_menu():

    bands = (input("Enter resistor band colours separated by spaces (" \
    "b = black, br = brown, r = red, o = orange, y = yellow, g = green," \
    "blu = blue, v = violet, grey = grey, w = white, go = gold, s = silver): ")).split()

    resistance, tolerance, temp_coeff = resistor_decoder(bands)

    resistor = f"{resistance:.2f} +-{tolerance}%"
    if temp_coeff != 0:
        resistor += f", {temp_coeff} ppm/K"

    print(resistor)

def resistor_encoder_menu():

    number = get_positive_float("Enter the resistance: ")
    tolerance = get_positive_float("Enter the tolerance: ")
    temp_coeff = get_float("Enter the temperature coefficient (enter 0 if none): ")
    no_bands = get_positive_float("Enter the number of bands (4, 5 or 6): ")

    bands = resistor_encoder(number, tolerance, temp_coeff, no_bands)
    
    full_bands = []
    # create a list of full colour names called full_bands
    for abbreviation in bands:
        full_bands.append(ABBR_TO_COLOUR[abbreviation])
    
    # now full_bands is a list of full colour names

    # full_bands needs to changed to be a string with each name sep by commas
    bands_string = ', '.join(full_bands)

    resistance, tolerance, temp_coeff = resistor_decoder(bands)

    resistor = f"{resistance:.2f} +-{tolerance}%"
    if temp_coeff != 0:
        resistor += f", {temp_coeff} ppm/K"

    print(f"Colour code: {bands_string}. Value: {resistor}")

def voltage_ratio_to_dB_menu():
    voltage_ratio = get_ratio("Enter a voltage ratio: ")
    dB = voltage_ratio_to_dB(voltage_ratio)
    print(f"{dB:.4f} dB")

def dB_to_voltage_ratio_menu():
    dB = get_ratio("Enter a value in dB: ")
    voltage_ratio = dB_to_voltage_ratio(dB)
    print(f"{voltage_ratio:.4f} dB")

def power_ratio_to_dB_menu():
    power_ratio = get_ratio("Enter a power ratio: ")
    dB = power_ratio_to_dB(power_ratio)
    print(f"{dB:.4f} dB")

def dB_to_power_ratio_menu():
    dB = get_ratio("Enter a value in dB: ")
    power_ratio = dB_to_power_ratio(dB)
    print(f"{power_ratio:.4f} dB")

def number_to_prefixed_number_menu():
    number = get_float("Enter a number: ")

    return number_to_prefixed_number(number)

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
          "function": op_amp_gain_menu
    },
    
    "5": {"name": "Capacitative Reactance",
          "function": capacitive_reactance_menu
    },

    "6": {"name": "Inductive Reactance",
          "function": inductive_reactance_menu
    },
    
    "7": {"name": "LC Resonant Frequency",
          "function": lc_resonance_menu
    },

    "8": {"name": "Nearest E12 Series Resistance",
          "function": e12_series_resistor_finder_menu
    },
    "9": {"name": "Resistor Band Colours Decoder",
          "function": resistor_decoder_menu
    },
    "10": {"name": "Resistor Band Colours Encoder",
          "function": resistor_encoder_menu
    },
    "11": {"name": "Voltage Ratio to dB",
          "function": voltage_ratio_to_dB_menu
    },
    "12": {"name": "dB to Voltage Ratio",
          "function": dB_to_voltage_ratio_menu
    },
    "13": {"name": "Power Ratio to dB",
          "function": power_ratio_to_dB_menu
    },
    "14": {"name": "dB to Power Ratio",
          "function": dB_to_power_ratio_menu
    },
    "15": {"name": "Convert Number to Prefixed Number",
          "function": number_to_prefixed_number_menu
    }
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
