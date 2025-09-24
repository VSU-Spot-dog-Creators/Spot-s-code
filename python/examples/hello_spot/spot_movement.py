import queue
import sounddevice as sd
import vosk
import json
from bosdyn.client import create_standard_sdk
from bosdyn.client.robot_command import (
    RobotCommandClient,
    blocking_stand,
    blocking_sit,
    RobotCommandBuilder,
)
from bosdyn.client.lease import LeaseKeepAlive
from bosdyn.client.util import authenticate
import time

# --------------------
# OFFLINE SPEECH SETUP
# --------------------
q = queue.Queue()


def callback(indata, frames, time, status):
    if status:
        print(status, flush=True)
    q.put(bytes(indata))


# Load Vosk model (download beforehand)
model = vosk.Model(
    "C:\\Users\\alber\\Senior_project\\spot-sdk\\python\\examples\\hello_spot\\vosk-model-small-en-us-0.15"
)


def listen_for_command():
    with sd.RawInputStream(
        samplerate=16000, blocksize=8000, dtype="int16", channels=1, callback=callback
    ):
        rec = vosk.KaldiRecognizer(model, 16000)
        print(
            "Say a command (stand / sit / lay down / walk / turn left / turn right / stop)..."
        )

        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                text = result.get("text", "").lower()
                if text:
                    print(f"Heard: {text}")
                    return text


# --------------------
# SPOT MOVEMENT FUNCTIONS
# --------------------
def move_forward(command_client: RobotCommandClient, duration=2.0, speed=0.2):
    cmd = RobotCommandBuilder.synchro_velocity_command(v_x=speed, v_y=0.0, v_rot=0.0)
    command_client.robot_command(cmd)
    time.sleep(duration)
    command_client.robot_command(RobotCommandBuilder.stop_command())


def turn_left(command_client: RobotCommandClient, duration=1.5, angular_speed=0.5):
    cmd = RobotCommandBuilder.synchro_velocity_command(v_x=0.0, v_y=0.0, v_rot=angular_speed)
    command_client.robot_command(cmd)
    time.sleep(duration)
    command_client.robot_command(RobotCommandBuilder.stop_command())


def turn_right(command_client: RobotCommandClient, duration=1.5, angular_speed=0.5):
    cmd = RobotCommandBuilder.synchro_velocity_command(v_x=0.0, v_y=0.0, v_rot=-angular_speed)
    command_client.robot_command(cmd)
    time.sleep(duration)
    command_client.robot_command(RobotCommandBuilder.stop_command())


# --------------------
# SPOT CONTROL
# --------------------
def main():
    sdk = create_standard_sdk("SpotVoiceControl")
    robot = sdk.create_robot("192.168.80.3")  # Spot's IP
    authenticate(robot)
    robot.time_sync.wait_for_sync()

    lease_client = robot.ensure_client("lease")
    command_client = robot.ensure_client(RobotCommandClient.default_service_name)

    with LeaseKeepAlive(lease_client, must_acquire=True, return_at_exit=True):
        robot.power_on(timeout_sec=20)
        assert robot.is_powered_on(), "Robot failed to power on."

        print("Spot is ready! Listening for commands...")

        while True:
            command = listen_for_command()

            if "stand" in command:
                print("Spot standing...")
                blocking_stand(command_client, timeout_sec=10)

            elif "sit" in command or "down" in command or "lay" in command:
                print("Spot sitting/laying...")
                blocking_sit(command_client, timeout_sec=10)

            elif "walk" in command or "forward" in command:
                print("Spot walking forward...")
                move_forward(command_client, duration=2.0)

            elif "turn left" in command:
                print("Spot turning left...")
                turn_left(command_client, duration=1.5)

            elif "turn right" in command:
                print("Spot turning right...")
                turn_right(command_client, duration=1.5)

            elif "stop" in command or "off" in command or "power down" in command:
                print("Powering off...")
                robot.power_off(cut_immediately=False)
                break


if __name__ == "__main__":
    main()
