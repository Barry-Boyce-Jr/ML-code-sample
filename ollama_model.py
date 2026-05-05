# Author: Barry Boyce
# Date: 3/29/2026

from ollama import chat, ChatResponse
import subprocess

def check_ollama() -> str:
    try:
        result = subprocess.run(
            ["ollama", "list"],
            stdout = subprocess.PIPE,
            stderr = subprocess.PIPE,
            text = True,
            check = True,
        )
        return result.stdout
    except Exception:
        raise RuntimeError("Ollama application is not detected on this system")
    
def check_model(model_name: str, model_output: str) -> None:
    if model_name not in model_output:
        raise RuntimeError(f"Model '{model_name}' is not installed in Ollama application")

def send_prompt(prompt: str, model_name: str = "granite4:3b") -> str:
    model_output = check_ollama()
    check_model(model_name, model_output)
    
    response = chat(
        model = model_name,
        messages = [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )
    return response.message.content