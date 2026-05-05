#Author: Barry Boyce
#Date: 4/24/26

import platform
import subprocess
import sys

from ollama_model import check_ollama, check_model

MODEL = "granite4:3b"

def is_ollama_installed() -> tuple[bool, str | None]:
    try:
        output = check_ollama()
        return True, output
    except RuntimeError:
        return False, None


def is_model_installed(model_name: str) -> bool:
    try:
        model_output = check_ollama()
        check_model(model_name, model_output)
        return True
    except RuntimeError:
        return False


def install_ollama() -> None:
    os_name = platform.system()

    print(f"Detected operating system: {os_name}")
#installs for windows
    if os_name == "Windows":
        print("Installing Ollama for Windows...")

        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                "irm https://ollama.com/install.ps1 | iex",
            ],
            check=True,
        )
#installs for mac
    elif os_name == "Darwin":
        print("Installing Ollama for macOS...")

        subprocess.run(
            [
                "bash",
                "-c",
                "curl -fsSL https://ollama.com/install.sh | sh",
            ],
            check=True,
        )
#installs for linux
    elif os_name == "Linux":
        print("Installing Ollama for Linux...")

        subprocess.run(
            [
                "bash",
                "-c",
                "curl -fsSL https://ollama.com/install.sh | sh",
            ],
            check=True,
        )

    else:
        raise RuntimeError(f"Unsupported operating system: {os_name}")

#installs model
def install_model(model_name: str = MODEL) -> None:
    print(f"Pulling Ollama model: {model_name}")

    subprocess.run(
        ["ollama", "pull", model_name],
        check=True,
    )

#setup
def setup_ollama(model_name: str = MODEL) -> None:
    ollama_installed, _ = is_ollama_installed()

    if not ollama_installed:
        print("Ollama is not installed.")
        install_ollama()
    else:
        print("Ollama is already installed.")

    if not is_model_installed(model_name):
        print(f"Model {model_name} is not installed.")
        install_model(model_name)
    else:
        print(f"Model {model_name} is already installed.")

    print("Ollama setup complete.")


if __name__ == "__main__":
    try:
        setup_ollama()
    except subprocess.CalledProcessError as e:
        print(f"Ollama setup failed while running command: {e.cmd}")
        sys.exit(1)
    except RuntimeError as e:
        print(f"Ollama setup failed: {e}")
        sys.exit(1)