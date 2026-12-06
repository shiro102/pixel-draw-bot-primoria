"""`python -m drawbot` entry. DPI awareness is enabled before any screen library loads."""
import drawbot.platform  # sets DPI, then loads pyautogui
from drawbot.cli import main

if __name__ == "__main__":
    main()
