import subprocess
from time import sleep
from urllib.error import URLError
from urllib.request import urlopen

from consts import *

global server


def construct_command(model: str) -> list[str]:
    """
    Constructs the llama launch command for the given model
    """
    cmd = ["llama", "serve"]
    cmd.append("-m")
    cmd.append(MODEL_CONFIGS[model]["weights"])
    for opt in SERVER_CONFIGS:
        cmd.append("--" + opt)
        cmd.append(SERVER_CONFIGS[opt])
    for opt in MODEL_CONFIGS[model]["llama-options"]:
        cmd.append("--" + opt)
        cmd.append(MODEL_CONFIGS[model]["llama-options"][opt])
    return cmd


def start_server(model: str):
    cmd = construct_command(model)
    global server
    server = subprocess.Popen(cmd)

    for _ in range(15): # 15s to start
        try:
            with urlopen(f"http://localhost:{SERVER_PORT}/health", timeout=1) as response:
                if response.status == 200:
                    return
        except (URLError, TimeoutError):
            pass  # llama is probably still starting
        sleep(1)

    # probably some issues
    server.terminate()
    exit(1)


def end_server():
    global server
    server.terminate()
