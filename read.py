import serial
from collections import deque

PORT = "COM11"
BAUDRATE = 115200

# =========================
# Adjustable settings
# =========================
WINDOW_SIZE = 3
BREATH_THRESHOLD = 2000

PRINT_EVERY = 20   # Print live values only once every 20 readings

ser = serial.Serial(port=PORT, baudrate=BAUDRATE, timeout=1)

sensor1_buffer = deque(maxlen=WINDOW_SIZE)
sensor2_buffer = deque(maxlen=WINDOW_SIZE)

cycle_count = 0
above_threshold = False

sample_count = 0

print(f"Connected to: {ser.name}")
print("Reading 2 sensor ADC data with moving average filter...")
print("Breathing cycle counting started. Press Ctrl+C to stop.\n")

try:
    while True:
        line_bytes = ser.readline()

        try:
            line = line_bytes.decode("utf-8").strip()
        except UnicodeDecodeError:
            continue

        if not line:
            continue

        try:
            sensor1_str, sensor2_str = line.split(",")

            sensor1_raw = int(sensor1_str)
            sensor2_raw = int(sensor2_str)

            # print(f"Raw S1={sensor1_raw} | Raw S2={sensor2_raw}")

            sensor1_buffer.append(sensor1_raw)
            sensor2_buffer.append(sensor2_raw)

            sensor1_filtered = sum(sensor1_buffer) / len(sensor1_buffer)
            sensor2_filtered = sum(sensor2_buffer) / len(sensor2_buffer)

            # print(f"Filtered S1={sensor1_filtered:.2f} | Filtered S2={sensor2_filtered:.2f}")

            weight_1 = 0.8
            weight_2 = 0.2

            combined_signal = sensor1_filtered * weight_1 + sensor2_filtered * weight_2

            # Count samples
            sample_count += 1

            # =========================
            # Breathing cycle detection
            # =========================
            if combined_signal > BREATH_THRESHOLD and not above_threshold:
                above_threshold = True

            elif combined_signal <= BREATH_THRESHOLD and above_threshold:
                cycle_count += 1
                above_threshold = False

                # Always print when a breathing cycle is complete
                print(f"BREATHING CYCLE COUNT: {cycle_count}")

            # =========================
            # Reduced live display
            # # =========================
            # if sample_count % PRINT_EVERY == 0:
            # print(
            #     f"S1 Filtered={sensor1_filtered:.2f} | "
            #     f"S2 Filtered={sensor2_filtered:.2f} | "
            #     f"Combined={combined_signal:.2f}"
            # )

        except ValueError:
            print(f"Invalid data: {line}")

except KeyboardInterrupt:
    print("\nStopping...")

finally:
    ser.close()
    print("Serial port closed.")