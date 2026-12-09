# Auto-scroll-screenshot
Auto scroll and capture screenshots, useful for Pinterest and other extensive web pages.


This desktop tool takes a screenshot of the visible screen, scrolls up or down, pauses for the page to settle, and takes another screenshot. It saves each shot as a numbered PNG in a new folder. You can set the number of shots, the scroll amount, and both delays.
Run it on MX Linux

Open a terminal in the folder where you downloaded the script. Set up its dependencies once.

sudo apt install python3-tk python3-venv
python3 -m venv .scrollshot-env
.scrollshot-env/bin/python -m pip install pyautogui Pillow

Launch it with this command each time.

.scrollshot-env/bin/python Scroll_Screenshot.py

Click Start capture, switch to the window you want, and leave the pointer over the part that scrolls. Move the pointer to a screen corner to stop early. If the screenshots skip content, lower Wheel clicks per scroll.

On Linux, use an X11 session in Xfce or KDE Plasma. I verified the capture sequence and stop behavior with simulated input. Live desktop capture remains untested.
Will not work with wayland.
