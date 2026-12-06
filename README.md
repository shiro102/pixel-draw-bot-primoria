# Pixel Draw Bot

Pixel Draw Bot paints `images/drawing.png` onto the Primoria drawing canvas. It clicks one grid square at a time, using the colors from the in-game hex picker.

Run it from this folder:

```text
python draw-bot.py
```

The game window should be **1920×1080** or **2560×1440**. Set the canvas height scale to **110%** so the grid is square. The monitor can be a different size from the game window.

## What you need

- Windows.
- Python 3, installed from the Microsoft Store (steps below).
- [Pillow](https://pypi.org/project/pillow/) and [PyAutoGUI](https://pypi.org/project/PyAutoGUI/).
- Primoria open on the drawing screen, with the hex color table visible.
- Your picture saved as `images/drawing.png`. That name is fixed.

### Install Python from the Microsoft Store

1. Open the **Microsoft Store**.
2. Search for **Python 3.13**. If that is not listed, search for **Python 3.12**.
3. Select the result published by the **Python Software Foundation**.
4. Click **Get** or **Install**, and wait until it finishes.
5. Close any terminal you already have open, then open a new one. Store installs are not visible in a terminal that was already running.
6. Check that Python is available:

   ```text
   python --version
   ```

   You should see a version number, such as `Python 3.13.x`.

### Install the two libraries

In that same terminal, from this folder, install Pillow and PyAutoGUI:

```text
pip install pillow pyautogui
```

Keep this terminal in front until the bot asks you to click the game. After painting starts, leave the mouse alone except to stop the run.

## Files

Pictures live in the `images` folder. The color list stays in the project folder.

| File | What it is |
| --- | --- |
| `images/drawing.png` | The picture to paint. Replace this file with your own art. |
| `images/preview.png` | A large copy of the grid the bot will paint. Written every run. |
| `images/palette_preview.png` | A check image from a color scan, with a magenta dot on each swatch. |
| `palette_colors.csv` | The 250 picker colors, saved so later runs skip the scan. |

## Before you start

1. Open Primoria and go to the drawing canvas.
2. Set the game window to **1920×1080** or **2560×1440**. Use the same size you will type at the first prompt. The window should be its normal full size, not a shrunk or scaled window, so the hex table matches the size the bot expects.
3. Set the **canvas height scale to 110%**. At that scale the squares are equal in width and height. If they are not, the bot walks off the row and skips lines.
4. Put the picture you want in the `images` folder and name it `drawing.png`. Make that file square first. The bot keeps the picture's shape, centers it on the grid, and leaves the extra rows or columns empty.
5. Leave the hex color table open on the drawing screen. Automatic mode has to see it and click it.

   <img src="images/example-base.png" alt="Primoria drawing screen with the hex color table open and the canvas height scale at 110%" width="700" height="400">

## Run

Open a terminal in this folder and start the bot:

```text
python draw-bot.py
```

You can also run `python -m drawbot`. Both do the same thing.

The console tags each line: **Step**, **Ask**, **Wait**, **Ok**, **Draw**, **Hint**, **Warning**, or **Problem**. Type answers after the `>` prompt. Press Enter to accept the usual choice when the prompt says you can.

The prompts come in this order.

### 1. Screen size

```text
1. 1920 by 1080 (usual)
2. 2560 by 1440
```

Press Enter for 1920×1080, type `2` for 2560×1440, or type the size (`1920x1080`, `2560 by 1440`).

This is the game window, not the monitor. The bot uses it to size the photo of the hex table and to decide how far to drag that list.

### 2. Canvas size

```text
1. 16 by 16
2. 32 by 32 (usual)
3. 64 by 64
4. 128 by 128
```

Press Enter for 32×32, type `1`–`4`, or type `16`, `32`, `64`, or `128`.

This is the Primoria grid you will paint on. A larger grid takes longer, because every painted square is its own click.

### 3. Picker colors

The bot loads `palette_colors.csv` when that file is already here. A normal file has **250 colors**. It then skips the on-screen scan and says how many colors it loaded.

If the file is missing, the bot asks whether to read the colors from the game.

- Press Enter to scan.
- Type `N` to skip. You will pick every color by hand while painting.

The scan works like this:

1. Leave the drawing screen open, with the color list visible.
2. Hover the **top-left corner of the hex table**, just outside the first color.

   <img src="images/example-hex-corner.png" alt="Mouse here at the top-left corner of the hex color table, just outside the first color" width="700" height="400">

3. Press Enter. You have **5 seconds** to settle the mouse. The bot then photographs that area.
4. At least 20 hexes must be in view. If the photo is black, too small, or missing hexes, the bot asks you to try again. Press Enter to retry, `N` to stop, or type `manual` to pick colors by hand.
5. The bot clicks the picker so the game is in front, then **drags the list downward with the left mouse button**. It does not use the wheel. The wheel zooms the picture.
6. It keeps dragging until a drag no longer moves the list, then drags back to the top.
7. It writes `palette_colors.csv` and `images/palette_preview.png`.

Open `images/palette_preview.png` if you want to check the scan. Magenta dots should sit on the hexes, not on buttons or empty panel.

The bot then asks **Use these colors?**

- Press Enter to use them.
- Type `N` to point at the table and scan again.
- Type `manual` to pick each color yourself.

The CSV is ordered from the **top of the picker to the bottom**. Each game row has five colors. `line` is that row. `index` is the order down the list (`0` is the first color). `hex`, `r`, `g`, and `b` are the color.

If the saved colors are wrong, delete `palette_colors.csv` and run the bot again. The next run will scan the table and write a new file. Do not edit the order of the rows. Automatic scrolling depends on that top-to-bottom order.

### 4. The picture

The bot then prepares `images/drawing.png` and writes `images/preview.png`. You do not get a separate pause for this. The next prompt waits while you look at the preview.

What the preparation does:

- Near-white pixels that touch the outside of the picture become empty. White that sits inside the outline, such as a character’s face, stays and will be painted.
- Extra empty margin is cropped away.
- Contrast, color, and sharpness are raised a little so the resized art stays readable.
- The picture is fitted inside the grid without stretching, then centered. Make `images/drawing.png` square first so the drawing fills the canvas.
- Each pixel is mapped to the nearest color in `palette_colors.csv`.

`images/preview.png` is the grid scaled up 20 times, on a light gray background, so painted white is still visible. Empty space around the drawing is not painted. Compare this file with what you expect before you mark the canvas. If it looks wrong, close the bot, fix `images/drawing.png` or the CSV, and run again.

The console then reports how many colors and how many squares this run will click. Colors are painted **largest group first**.

### 5. Mark the canvas

The bot needs the center of two squares so it can measure the step between them.

1. Set the canvas height scale to **110%** if you have not already.
2. Hover the **center of the top-left square**.
3. Press Enter, then leave the mouse there. The bot counts down from 5 and reads the position.
4. Hover the **center of the bottom-right square** and do the same.

   <img src="images/example-canvas-corner-selected.png" alt="Canvas height scale at 110%, with arrows marking that control and the bottom-right corner of the grid" width="700" height="400">

It prints the step, for example how many screen pixels each square is across and down. Width and height must match, with about half a square of slack. If they do not:

- The bot warns you and asks for both corners again.
- Change the canvas height scale until the grid is square, then mark the corners again.

Aim for the center of each square, not the corner of the canvas and not the line between squares. Those two points are the first and last cells of the grid you chose (16, 32, 64, or 128).

### 6. Automatic or manual color selection

```text
1. Automatic. The program clicks each color for you.
2. Manual. You click each color yourself.
```

Press Enter for automatic. Type `2` for manual.

**Automatic.** If the colors were loaded from the CSV, the bot still needs to know where the hex table is on screen. Hover the **top-left corner of the hex table**, just outside the first color, then press Enter and wait for the 5-second countdown. The same checks apply as during a scan: the game window size must match, and enough hexes must be visible. If that step fails and you decline to retry, the bot falls back to manual selection.

**Manual.** The bot will not touch the hex table. For each color it stops, shows the color, and waits for you.

### 7. Start painting

Click the game canvas so Primoria is the window in front, then press Enter in the terminal.

Stay out of the way after that. The bot moves the mouse for the rest of the run.

## How painting works

Colors are painted largest group first. For each color the console prints the hex code in that color, then how many squares use it.

**Automatic mode**

1. The bot clicks the picker once so the drag hits the game, not the terminal.
2. It looks at the hexes currently on screen and compares them with the next color’s place in `palette_colors.csv`.
3. It drags **only up or down toward that color**, with the left mouse button held down. A smaller index is higher on the list.
4. It stops that direction when a drag no longer moves the list.
5. If the color was the other way, it drags back.
6. It clicks the swatch. The first swatch is clicked twice, because the first click can also be the click that focuses the game.
7. It clicks every square of that color, from the top-left cell you marked, using the measured step.

**Manual mode**

For each color:

1. The console shows the hex and the square count.
2. Select that color in the game yourself.
3. Press Enter. Painting of that color starts **3 seconds** later.
4. The bot clicks every square of that color, then waits for the next color.

When every group is done, the console says **Painting finished.**

## Stop a run

Move the mouse to the **top-left corner of the screen**. That trips PyAutoGUI’s fail-safe and aborts the clicks. You can also close the terminal.

If you stop in the middle, the squares already clicked stay painted. Start a new run only on a clear canvas, or you will paint over what is already there.

## If something looks wrong

**The colors in the game do not match the preview.** Delete `palette_colors.csv` and run again so the bot scans the hex table. Check `images/palette_preview.png` before you accept the new colors.

**The scan says it needs more colors, or the photo is black.** The game window must be the size you chose at the first prompt, and it must be in front. Hover the outer top-left corner of the hex table, just outside the first color, not the middle of a swatch. Leave the mouse still during the countdown.

**The list does not scroll.** Click the color table once so the game is in front, then run that step again. The bot drags with the left button. Do not scroll the list with the wheel while it is working. The wheel zooms the picture.

**Width and height do not match.** Set the canvas height scale to 110% and mark the two square centers again. Hover the center of the top-left cell and the center of the bottom-right cell.

**Lines are skipped or the picture walks sideways.** The two corners were not on the true first and last squares, or the grid size does not match the canvas. Run again with the same canvas size you selected in the game.

**White showed up in the wrong place.** White outside the drawing is removed. White inside a closed outline is kept on purpose. If a white area is open to the edge of the picture, it is treated as background and will not be painted.

**You want to paint a different picture.** Replace `images/drawing.png`, run the bot again, and check `images/preview.png` before you let it click.

## Timing

These pauses are built in:

| Pause | Length |
| --- | --- |
| Countdown before a mouse position is read | 5 seconds |
| Pause after you pick a color by hand | 3 seconds |
| Pause between canvas clicks | 0.03 seconds |
| Pause after a swatch click | 0.2 seconds |

A 128×128 canvas with many colors takes a long time. Count the squares printed after the preview if you want an idea of the length of the run.

## How the code is arranged

`drawbot/cli.py` is the run order: screen, canvas, colors, picture, corners, then paint.

| Module | Role |
| --- | --- |
| `draw-bot.py` | Starts the program. Screen scaling is set before any mouse library loads. |
| `drawbot/cli.py` | Asks the questions and calls the other steps in order. |
| `drawbot/image_prep.py` | Crops the picture, removes outside white, resizes it onto the grid, maps colors, and writes `images/preview.png`. |
| `drawbot/palette.py` | Loads or scans the picker, drags the hex list, and finds the swatch to click. |
| `drawbot/swatches.py` | Finds the hexes in a screenshot of the picker. |
| `drawbot/painter.py` | Clicks each swatch, then clicks every square of that color. |
| `drawbot/config.py` | Screen sizes, canvas sizes, file names, and timing. |
| `drawbot/console.py` | Colored Step, Ask, Wait, and other tags. |
| `drawbot/platform.py` | Mouse position, grid step, and the top-left abort. |
