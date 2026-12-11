# Pixel Draw Bot

## Language / Ngôn ngữ

Choose a language for this page. The same guide is written twice.

- [English](#english)
- [Tiếng Việt](#tieng-viet)

Bạn có thể đọc hướng dẫn này bằng tiếng Anh hoặc tiếng Việt. Nội dung của hai bản là như nhau.

## English

Pixel Draw Bot paints `images/drawing.png` onto the Primoria drawing canvas. It clicks one grid square at a time, using the colors from the in-game hex picker.

Get the project folder first. Two ways are in [Get the code](#get-the-code). Then, from that folder, install the libraries and run the bot:

```text
pip install -r requirements.txt
python draw-bot.py
```

The game window should be **1920×1080** or **2560×1440**. Set the canvas height scale to **110%** so the grid is square. The monitor can be a different size from the game window.

### Get the code

Copy the project with Git, or download a ZIP from GitHub. Either way gives you the same files. Afterward, open a terminal in the project folder. The later steps expect you to be in that folder.

#### Download ZIP (For non-tech users)

1. Open the project page: [https://github.com/shiro102/pixel-draw-bot-primoria](https://github.com/shiro102/pixel-draw-bot-primoria).
2. Click the green **Code** button.
3. Click **Download ZIP**.
4. Find `pixel-draw-bot-primoria-main.zip` in your Downloads folder.
5. In File Explorer, right-click that file, choose **Extract All…**, then click **Extract**.
6. Open the new folder named `pixel-draw-bot-primoria-main`. That is the project folder. Open a terminal there for the steps below.

#### With Git (For tech users)

Git is the program that copies the project from GitHub. Install it once, then use the clone commands.

1. Open [https://git-scm.com/download/win](https://git-scm.com/download/win).
2. The Windows installer starts downloading. The page also has a link you can click to download that installer yourself.
3. Run the downloaded file. Its name starts with `Git-` and ends with `.exe`.
4. Click **Next** through the installer. On the **Adjusting your PATH environment** step, leave **Git from the command line and also from 3rd-party software** selected. That choice is already marked, and it makes `git` work in the terminal.
5. Click **Install**, then **Finish**.
6. Close any terminal you already have open, then open a new one. A terminal that was already running will not see Git.
7. Check that Git is available:

   ```text
   git --version
   ```

   You should see a version number, such as `git version 2.47.1`.

8. Move to the folder where you want the project, then copy it:

   ```text
   git clone https://github.com/shiro102/pixel-draw-bot-primoria.git
   cd pixel-draw-bot-primoria
   ```

`cd` enters the project folder. Stay there for the install and run steps below.

### What you need

- Windows.
- Python 3, installed from the Microsoft Store (steps below).
- The libraries in `requirements.txt` (Pillow, PyAutoGUI, and NumPy), installed with the command in the steps below.
- Primoria open on the drawing screen, with the hex color table visible.
- Your picture saved as `images/drawing.png`. That name is fixed.

#### Install Python from the Microsoft Store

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

#### Install the libraries

`requirements.txt` lists the libraries the bot needs. Install them once, from the project folder.

1. In File Explorer, open the project folder. You should see `draw-bot.py` and `requirements.txt` in the file list.
2. Click the address bar. That is the box at the top that shows the folder path.
3. Type `powershell` and press Enter. A window opens, already in this folder.
4. Copy the next line, click the window, paste it, and press Enter:

   ```text
   pip install -r requirements.txt
   ```

5. Wait until the text stops scrolling. The last lines include `Successfully installed`.
6. Leave this window open. You will start the bot from it later.

If the window says `pip` is not recognized, Python was not visible to that window yet. Close it and repeat from step 2.

Keep this window in front until the bot asks you to click the game. After painting starts, leave the mouse alone except to stop the run.

### Files

Pictures live in the `images` folder. The color list stays in the project folder.

| File | What it is |
| --- | --- |
| `images/drawing.png` | The picture to paint. Replace this file with your own art. |
| `images/preview/preview.png` | A large copy of the grid the bot will paint. Written every run. |
| `images/preview/preview_inject.png` | The picture choice 4 will write into the game file. Empty cells are transparent. |
| `images/palette/palette_preview.png` | A check image from a color scan, with a magenta dot on each swatch. |
| `images/palette/palette_capture_debug.png` | The last failed color-table grab. Magenta dots mark swatches the bot did find. |
| `palette_colors.csv` | The 250 picker colors, saved so later runs skip the scan. |

### Before you start

1. Open Primoria and go to the drawing canvas.
2. Set the game window to **1920×1080** or **2560×1440**. Use the same size you will type at the screen-size prompt. The window should be its normal full size, not a shrunk or scaled window, so the hex table matches the size the bot expects.
3. Set the **canvas height scale to 110%**. At that scale the squares are equal in width and height. If they are not, the bot walks off the row and skips lines.
4. Put the picture you want in the `images` folder and name it `drawing.png`. Make that file square first. The bot keeps the picture's shape, centers it on the grid, and leaves the extra rows or columns empty.
5. Leave the hex color table open on the drawing screen. Automatic mode has to see it and click it.

   <img src="images/example/example-base.png" alt="Primoria drawing screen with the hex color table open and the canvas height scale at 110%" width="700" height="400">

### Run

Open a terminal in this folder and start the bot:

```text
python draw-bot.py
```

You can also run `python -m drawbot`. Both do the same thing.

The console tags each line: **Step**, **Ask**, **Wait**, **Ok**, **Draw**, **Hint**, **WARNING**, or **Problem**. In Vietnamese those tags are **Bước**, **Hỏi**, **Chờ**, **Xong**, **Vẽ**, **Gợi ý**, **CẢNH BÁO**, and **Lỗi**. A warning line is printed in capitals. Type answers after the `>` prompt. Press Enter to accept the usual choice when the prompt says you can.

The prompts come in this order. The examples below are the English wording. Vietnamese uses the same steps and the same numbers.

#### 1. Language

```text
1. English (usual)
2. Tiếng Việt
```

This question is shown in both languages. Press Enter for English. Type `2` for Vietnamese.

Every line after this is in the language you picked. You can still answer with Enter, `1`, `2`, and `N`. In Vietnamese, `thu cong` means the same as `manual`.

#### 2. Screen size

```text
1. 1920 by 1080 (usual)
2. 2560 by 1440
```

Press Enter for 1920×1080, type `2` for 2560×1440, or type the size (`1920x1080`, `2560 by 1440`).

This is the game window, not the monitor. The bot uses it to size the photo of the hex table and to decide how far to drag that list.

#### 3. Canvas size

```text
1. 16 by 16
2. 32 by 32 (usual)
3. 64 by 64
4. 128 by 128
```

Press Enter for 32×32, type `1`–`4`, or type `16`, `32`, `64`, or `128`.

This is the Primoria grid you will paint on. A larger grid takes longer, because every painted square is its own click.

#### 4. Picker colors

The bot loads `palette_colors.csv` when that file is already here. A normal file has **250 colors**. It then skips the on-screen scan and says how many colors it loaded.

If the file is missing, the bot asks whether to read the colors from the game.

- Press Enter to scan.
- Type `N` to skip. You will pick every color by hand while painting.

The scan works like this:

1. Leave the drawing screen open, with the color list visible.
2. Hover the **top-left corner of the hex table**, just outside the first color.

   <img src="images/example/example-hex-corner.png" alt="Mouse here at the top-left corner of the hex color table, just outside the first color" width="700" height="400">

3. Press Enter. You have **5 seconds** to settle the mouse. The bot then photographs that area.
4. At least 20 hexes must be in view. If the photo is black, too small, or missing hexes, the bot asks you to try again. Press Enter to retry, `N` to stop, or type `manual` to pick colors by hand.
5. The bot clicks the picker so the game is in front, then **drags the list downward with the left mouse button**. It does not use the wheel. The wheel zooms the picture.
6. It keeps dragging until a drag no longer moves the list, then drags back to the top.
7. It writes `palette_colors.csv` and `images/palette/palette_preview.png`.

Open `images/palette/palette_preview.png` if you want to check the scan. Magenta dots should sit on the hexes, not on buttons or empty panel.

The bot then asks **Use these colors?**

- Press Enter to use them.
- Type `N` to point at the table and scan again.
- Type `manual` to pick each color yourself.

The CSV is ordered from the **top of the picker to the bottom**. Each game row has five colors. `line` is that row. `index` is the order down the list (`0` is the first color). `hex`, `r`, `g`, and `b` are the color.

If the saved colors are wrong, delete `palette_colors.csv` and run the bot again. The next run will scan the table and write a new file. Do not edit the order of the rows. Automatic scrolling depends on that top-to-bottom order.

#### 5. The picture

The bot then prepares `images/drawing.png` and writes `images/preview/preview.png`. You do not get a separate pause for this. The next prompt waits while you look at the preview.

What the preparation does:

- Near-white pixels that touch the outside of the picture become empty. White that sits inside the outline, such as a character’s face, stays and will be painted.
- Extra empty margin is cropped away.
- Contrast, color, and sharpness are raised a little so the resized art stays readable.
- The picture is fitted inside the grid without stretching, then centered. Make `images/drawing.png` square first so the drawing fills the canvas.
- Each pixel is mapped to the nearest color in `palette_colors.csv`.

`images/preview/preview.png` is the grid scaled up 20 times, on a light gray background, so painted white is still visible. Empty space around the drawing is not painted. Compare this file with what you expect before you mark the canvas. If it looks wrong, close the bot, fix `images/drawing.png` or the CSV, and run again.

The bot then asks which mode to use.

1. OKLab.
2. Adaptive Diffusion.
3. Enhanced RGB.

Those three paint by clicking, after you mark the canvas. Their previews are `images/preview/preview_oklab.png`, `preview_adaptive.png`, and `preview_rgb.png`.

4. Inject into the game save. No clicking and no canvas marking. It uses `images/drawing.png` and the canvas size you chose. Start a drawing of that size in the game first, so a save file exists. The steps:

   1. Type the path to the Primoria `AppData\DrawPixel` folder, for example `D:\Games\Primoria\AppData\DrawPixel`. The `AppData` or `Primoria` folder also works. Press Enter to use `D:\Games\Primoria\AppData\DrawPixel`.
   2. The bot picks the **newest** drawing in that folder with the matching size and writes `images/preview/preview_inject.png`, with empty cells transparent. Press Enter to write the picture into that drawing, or `N` to leave the file alone. The next question keeps the top of the picture on top. Type `N` if it would come out upside down.
   3. In the game, **close the canvas without saving**. This keeps a temporary save.
   4. **Open the same canvas again** and check that the picture is there.
   5. **Press save.** The game sends the picture to the server and removes the local file.

   The picture is fitted and centered. Its own colors are written, not the hex-table colors. Transparent pixels stay empty. The original file is copied first to the same name with `.bak` added. An earlier backup is never replaced, so a second run writes `.bak1`. The bot then stops. If the canvas was already open when you injected, the game keeps its own copy and can write it over the file, so always close the canvas and open it again.

For choices 1 to 3, the console then reports how many colors and how many squares this run will click. Colors are painted **from the top of the saved picker list to the bottom**, so each color family is finished before the next.

#### 6. Mark the canvas

The bot needs the outer corners of the canvas so it can measure the step between cells.

1. Set the canvas height scale to **110%** if you have not already.
2. Hover the **outer top-left corner of the canvas**, where the grid meets the frame.
3. Press Enter, then leave the mouse there. The bot counts down from 5 and reads the position.
4. Hover the **outer bottom-right corner of the canvas**, where the last square meets the frame, and do the same.

   <img src="images/example/example-canvas-corner-selected.png" alt="Canvas height scale at 110%, with arrows marking that control and the bottom-right corner of the grid" width="700" height="400">

It prints the step, for example how many screen pixels each square is across and down. Width and height must match, with about half a square of slack. If they do not:

- The bot warns you and asks for both corners again.
- Change the canvas height scale until the grid is square, then mark the corners again.

Aim for those two outer corners of the grid, not the center of a square and not the outside of the yellow scroll bars. The span between them is the full canvas you chose (16, 32, 64, or 128 squares). Each click lands half a square in from the corner.

When the width and height match, the red rectangle stays on the canvas. Press Enter if it lines up, or type `N` to mark the two corners again. After you accept it, the bot selects black (`#000000`) and clicks every cell in the first two rows and the first two columns. It then asks whether every one of those cells filled.

- If they did, clear that black and press Enter. The bot continues.
- Type `N` if any cell was missed. Mark the two corners again.

#### 7. Automatic or manual color selection

```text
1. Automatic. The program clicks each color for you.
2. Manual. You click each color yourself.
```

Press Enter for automatic. Type `2` for manual.

**Automatic.** If the colors were loaded from the CSV, the bot still needs to know where the hex table is on screen. Hover the **top-left corner of the hex table**, just outside the first color, then press Enter and wait for the 5-second countdown. The same checks apply as during a scan: the game window size must match, and enough hexes must be visible. If that step fails and you decline to retry, the bot falls back to manual selection.

**Manual.** The bot will not touch the hex table. For each color it stops, shows the color, and waits for you.

#### 8. Start painting

Click the game canvas so Primoria is the window in front, then press Enter in the terminal.

Stay out of the way after that. The bot moves the mouse for the rest of the run.

### How painting works

Colors are painted from the top of the saved picker list to the bottom, so each color family is finished before the next. For each color the console prints the hex code in that color, then how many squares use it.

**Automatic mode**

1. The bot clicks the picker once so the drag hits the game, not the terminal.
2. It looks at the hexes currently on screen and compares them with the next color’s place in `palette_colors.csv`.
3. It drags **only up or down toward that color**, with the left mouse button held down. A smaller index is higher on the list.
4. It stops that direction when a drag no longer moves the list.
5. If the color was the other way, it drags back.
6. It clicks the swatch. The first swatch is clicked twice, because the first click can also be the click that focuses the game.
7. It clicks every square of that color. The first click is half a square in from the top-left corner you marked, and each later square uses the measured step.

**Manual mode**

For each color:

1. The console shows the hex and the square count.
2. Select that color in the game yourself.
3. Press Enter. Painting of that color starts **3 seconds** later.
4. The bot clicks every square of that color, then waits for the next color.

When every group is done, the console says **Painting finished.**

### Stop a run

Move the mouse to the **top-left corner of the screen**. That trips PyAutoGUI’s fail-safe and aborts the clicks. You can also close the terminal.

If you stop in the middle, the squares already clicked stay painted. Start a new run only on a clear canvas, or you will paint over what is already there.

### If something looks wrong

**The colors in the game do not match the preview.** Delete `palette_colors.csv` and run again so the bot scans the hex table. Check `images/palette/palette_preview.png` before you accept the new colors.

**The scan says it needs more colors, or the photo is black.** The game window must be the size you chose for the screen, and it must be in front. Hover the outer top-left corner of the hex table, just outside the first color, not the middle of a swatch. Leave the mouse still during the countdown. Open `images/palette/palette_capture_debug.png` to see what the bot photographed and how many swatches it found.

**The list does not scroll.** Click the color table once so the game is in front, then run that step again. The bot drags with the left button. Do not scroll the list with the wheel while it is working. The wheel zooms the picture.

**Width and height do not match.** Set the canvas height scale to 110% and mark the two canvas corners again. Hover the outer top-left corner of the grid and the outer bottom-right corner.

**Lines are skipped or the picture walks sideways.** The two corners were not on the true outer corners of the grid, or the grid size does not match the canvas. Run again with the same canvas size you selected in the game.

**White showed up in the wrong place.** White outside the drawing is removed. White inside a closed outline is kept on purpose. If a white area is open to the edge of the picture, it is treated as background and will not be painted.

**You want to paint a different picture.** Replace `images/drawing.png`, run the bot again, and check `images/preview/preview.png` before you let it click.

### Timing

These pauses are built in:

| Pause | Length |
| --- | --- |
| Countdown before a mouse position is read | 5 seconds |
| Pause after you pick a color by hand | 3 seconds |
| Pause between canvas clicks | 0.03 seconds |
| Pause after a swatch click | 0.2 seconds |

A 128×128 canvas with many colors takes a long time. Count the squares printed after the preview if you want an idea of the length of the run.

### How the code is arranged

`drawbot/cli.py` is the run order: language, screen, canvas, colors, picture, corners, then paint.

| Module | Role |
| --- | --- |
| `draw-bot.py` | Starts the program. Screen scaling is set before any mouse library loads. |
| `drawbot/cli.py` | Asks the questions and calls the other steps in order. |
| `drawbot/i18n.py` | English and Vietnamese text, and the language chosen at the start. |
| `drawbot/image_prep.py` | Crops the picture, removes outside white, resizes it onto the grid, maps colors, and writes `images/preview/preview.png`. |
| `drawbot/canvas_save.py` | Reads a DrawPixel save and writes a picture into it when you choose mode 4. |
| `drawbot/palette.py` | Loads or scans the picker, drags the hex list, and finds the swatch to click. |
| `drawbot/swatches.py` | Finds the hexes in a screenshot of the picker. |
| `drawbot/painter.py` | Clicks each swatch, then clicks every square of that color. |
| `drawbot/config.py` | Screen sizes, canvas sizes, file names, and timing. |
| `drawbot/console.py` | Colored Step, Ask, Wait, and other tags. |
| `drawbot/platform.py` | Mouse position, grid step, and the top-left abort. |

## Tiếng Việt

<a id="tieng-viet"></a>

Pixel Draw Bot là công cụ tự động vẽ ảnh `images/drawing.png` lên khung vẽ trong Primoria. Bot lần lượt tô từng ô trên lưới bằng các màu có sẵn trong bảng màu lục giác của game.

Trước tiên, bạn cần tải dự án về máy theo một trong hai cách ở mục [Lấy mã nguồn](#lay-ma-nguon). Sau đó, trong thư mục dự án, cài các thư viện rồi chạy bot:

```text
pip install -r requirements.txt
python draw-bot.py
```

Cửa sổ game nên có độ phân giải **1920×1080** hoặc **2560×1440**. Chỉnh tỷ lệ chiều cao khung vẽ lên **110%** để mỗi ô trên lưới là một hình vuông. Độ phân giải màn hình máy tính không nhất thiết phải trùng với độ phân giải cửa sổ game.

### Lấy mã nguồn

<a id="lay-ma-nguon"></a>

Bạn có thể tải dự án dưới dạng tệp ZIP từ GitHub hoặc dùng Git để sao chép mã nguồn về máy. Cả hai cách đều cho ra cùng một bộ tệp. Sau khi tải xong, hãy mở cửa sổ dòng lệnh (terminal) tại thư mục dự án để thực hiện các bước tiếp theo.

#### Tải tệp ZIP (Dành cho người chưa quen dùng dòng lệnh)

1. Truy cập trang dự án: [https://github.com/shiro102/pixel-draw-bot-primoria](https://github.com/shiro102/pixel-draw-bot-primoria).
2. Nhấn nút **Code** màu xanh lá.
3. Chọn **Download ZIP**.
4. Tìm tệp `pixel-draw-bot-primoria-main.zip` trong thư mục Downloads (Tải xuống).
5. Trong File Explorer, nhấp chuột phải vào tệp ZIP, chọn **Extract All…** (Giải nén tất cả…), sau đó nhấn **Extract** (Giải nén).
6. Mở thư mục `pixel-draw-bot-primoria-main` vừa được giải nén. Đây chính là thư mục dự án. Hãy mở terminal tại thư mục này để tiếp tục các bước bên dưới.

#### Dùng Git (Dành cho người đã quen dùng dòng lệnh)

Git là công cụ giúp bạn sao chép mã nguồn từ GitHub về máy. Bạn chỉ cần cài đặt Git một lần, sau đó dùng lệnh `git clone` để tải dự án.

1. Truy cập [https://git-scm.com/download/win](https://git-scm.com/download/win).
2. Bộ cài Git cho Windows sẽ tự động được tải xuống. Bạn cũng có thể nhấn vào liên kết tải xuống trên trang nếu cần.
3. Mở tệp vừa tải về. Tên tệp bắt đầu bằng `Git-` và có đuôi `.exe`.
4. Nhấn **Next** (Tiếp theo) qua các bước cài đặt. Khi đến mục **Adjusting your PATH environment**, giữ nguyên tùy chọn mặc định **Git from the command line and also from 3rd-party software** để có thể sử dụng lệnh `git` trong terminal.
5. Nhấn **Install** (Cài đặt), sau đó nhấn **Finish** (Hoàn tất).
6. Đóng các terminal đang mở rồi mở lại một terminal mới để cập nhật môi trường sau khi cài Git.
7. Kiểm tra xem Git đã được cài đặt thành công chưa:

   ```text
   git --version
   ```

   Nếu thành công, terminal sẽ hiển thị phiên bản Git, chẳng hạn `git version 2.47.1`.

8. Di chuyển đến thư mục mà bạn muốn lưu dự án, sau đó chạy hai lệnh sau:

   ```text
   git clone https://github.com/shiro102/pixel-draw-bot-primoria.git
   cd pixel-draw-bot-primoria
   ```

Lệnh `cd` giúp bạn chuyển vào thư mục dự án. Hãy tiếp tục thực hiện các bước cài đặt và chạy bot ngay tại thư mục này.

### Yêu cầu trước khi sử dụng

- Máy tính chạy Windows.
- Python 3, cài đặt từ Microsoft Store theo hướng dẫn bên dưới.
- Các thư viện trong `requirements.txt` (Pillow, PyAutoGUI và NumPy), cài bằng lệnh ở các bước bên dưới.
- Game Primoria đã mở ở giao diện vẽ và đang hiển thị bảng màu lục giác.
- Ảnh cần vẽ được lưu tại `images/drawing.png`. Bạn phải giữ nguyên tên tệp này.

#### Cài đặt Python từ Microsoft Store

1. Mở **Microsoft Store**.
2. Tìm **Python 3.13**. Nếu không tìm thấy, hãy tìm **Python 3.12**.
3. Chọn ứng dụng do **Python Software Foundation** phát hành.
4. Nhấn **Get** (Tải) hoặc **Install** (Cài đặt) và chờ quá trình cài đặt hoàn tất.
5. Đóng các terminal đang mở rồi mở một terminal mới. Những terminal mở trước khi cài đặt sẽ chưa nhận diện được Python vừa cài từ Microsoft Store.
6. Kiểm tra xem Python đã được cài đặt thành công chưa:

   ```text
   python --version
   ```

   Nếu thành công, terminal sẽ hiển thị phiên bản Python, chẳng hạn `Python 3.13.x`.

#### Cài đặt các thư viện

Tệp `requirements.txt` liệt kê các thư viện mà bot cần. Bạn chỉ cần cài đặt chúng một lần trong thư mục dự án.

1. Mở thư mục dự án trong File Explorer. Bạn sẽ thấy tệp `draw-bot.py` và `requirements.txt` trong thư mục này.
2. Nhấn vào thanh địa chỉ ở phía trên cửa sổ, nơi hiển thị đường dẫn đến thư mục hiện tại.
3. Gõ `powershell` rồi nhấn Enter. Một cửa sổ PowerShell sẽ mở ra ngay tại thư mục dự án.
4. Sao chép lệnh bên dưới, dán vào cửa sổ PowerShell rồi nhấn Enter:

   ```text
   pip install -r requirements.txt
   ```

5. Chờ quá trình cài đặt hoàn tất. Khi thành công, bạn sẽ thấy dòng thông báo `Successfully installed` ở cuối.
6. Giữ cửa sổ này mở để chạy bot ở các bước tiếp theo.

Nếu xuất hiện lỗi `pip is not recognized`, terminal hiện tại có thể chưa nhận diện được Python. Hãy đóng cửa sổ và thực hiện lại từ bước 2.

Khi chạy bot, hãy giữ cửa sổ terminal ở phía trước cho đến khi bot yêu cầu bạn nhấp vào game. Sau khi bot bắt đầu vẽ, không sử dụng chuột, trừ khi bạn muốn dừng quá trình vẽ.

### Các tệp trong dự án

Các tệp ảnh được lưu trong thư mục `images`, còn danh sách màu được lưu ngay tại thư mục gốc của dự án.

| Tệp | Mô tả |
| --- | --- |
| `images/drawing.png` | Ảnh gốc cần vẽ. Thay tệp này bằng ảnh của bạn. |
| `images/preview/preview.png` | Ảnh xem trước được phóng to để bạn kiểm tra hình mà bot sẽ vẽ. Tệp được tạo lại mỗi lần chạy. |
| `images/preview/preview_inject.png` | Hình mà lựa chọn 4 sẽ ghi vào tệp của game. Ô trống là trong suốt. |
| `images/palette/palette_preview.png` | Ảnh dùng để kiểm tra kết quả quét bảng màu. Mỗi ô màu được đánh dấu bằng một chấm hồng tím (magenta). |
| `images/palette/palette_capture_debug.png` | Lần chụp bảng màu gần nhất bị lỗi. Chấm magenta là các ô màu bot đã nhận ra. |
| `palette_colors.csv` | Danh sách 250 màu trong game, được lưu lại để bot không phải quét bảng màu ở những lần chạy sau. |

### Trước khi bắt đầu

1. Mở Primoria và vào giao diện vẽ.
2. Đặt độ phân giải cửa sổ game thành **1920×1080** hoặc **2560×1440**, trùng với độ phân giải bạn sẽ chọn khi chạy bot. Giữ cửa sổ game ở đúng kích thước này, không thu nhỏ hoặc thay đổi tỷ lệ hiển thị, để bảng màu có kích thước đúng như bot dự kiến.
3. Chỉnh **tỷ lệ chiều cao khung vẽ lên 110%** để chiều rộng và chiều cao của mỗi ô trên lưới bằng nhau. Nếu các ô không vuông, bot có thể vẽ lệch hàng hoặc bỏ sót một số hàng.
4. Chuẩn bị ảnh có tỷ lệ 1:1 (ảnh vuông), đặt vào thư mục `images` và đổi tên thành `drawing.png`. Bot sẽ giữ nguyên tỷ lệ ảnh, căn giữa trên lưới và không tô các hàng hoặc cột còn trống.
5. Giữ bảng màu lục giác mở trên giao diện vẽ để bot có thể nhận diện và chọn màu trong chế độ tự động.

   <img src="images/example/example-base.png" alt="Giao diện vẽ trong Primoria với bảng màu lục giác đang mở và tỷ lệ chiều cao khung vẽ được đặt ở mức 110%" width="700" height="400">

### Cách chạy bot

Mở terminal tại thư mục dự án và chạy lệnh:

```text
python draw-bot.py
```

Bạn cũng có thể dùng lệnh `python -m drawbot`. Hai lệnh này có chức năng như nhau.

Mỗi dòng thông báo trong terminal đều có nhãn tương ứng: **Bước**, **Hỏi**, **Chờ**, **Xong**, **Vẽ**, **Gợi ý**, **CẢNH BÁO** hoặc **Lỗi**. Nếu chọn tiếng Anh, các nhãn này lần lượt là **Step**, **Ask**, **Wait**, **Ok**, **Draw**, **Hint**, **WARNING** và **Problem**. Các dòng cảnh báo được hiển thị bằng chữ in hoa. Nhập câu trả lời sau dấu `>`, hoặc nhấn Enter để dùng lựa chọn mặc định nếu bot cho phép.

Bot sẽ lần lượt yêu cầu bạn thiết lập các thông tin dưới đây. Dù chọn tiếng Anh hay tiếng Việt, thứ tự các bước và số thứ tự của các lựa chọn đều giống nhau.

#### 1. Chọn ngôn ngữ

```text
1. English (usual)
2. Tiếng Việt
```

Câu hỏi đầu tiên được hiển thị bằng cả hai ngôn ngữ. Nhấn Enter để dùng tiếng Anh hoặc nhập `2` để chuyển sang tiếng Việt.

Tất cả thông báo sau đó sẽ được hiển thị bằng ngôn ngữ bạn đã chọn. Bạn vẫn có thể dùng Enter, `1`, `2` và `N` để trả lời. Khi sử dụng tiếng Việt, bạn có thể nhập `thu cong` thay cho `manual` để chọn chế độ thủ công.

#### 2. Chọn độ phân giải cửa sổ game

```text
1. 1920 x 1080 (hay dùng)
2. 2560 x 1440
```

Nhấn Enter để chọn 1920×1080, nhập `2` để chọn 2560×1440, hoặc nhập trực tiếp độ phân giải (`1920x1080`, `2560x1440`).

Lưu ý: đây là độ phân giải của cửa sổ game, không phải độ phân giải màn hình máy tính. Bot sử dụng thông tin này để xác định kích thước vùng chụp bảng màu và khoảng cách cần kéo để cuộn danh sách màu.

#### 3. Chọn kích thước khung vẽ

```text
1. 16 x 16
2. 32 x 32 (hay dùng)
3. 64 x 64
4. 128 x 128
```

Nhấn Enter để chọn 32×32, nhập số thứ tự từ `1` đến `4`, hoặc nhập trực tiếp `16`, `32`, `64` hay `128`.

Đây là kích thước lưới mà bot sẽ vẽ trong Primoria. Khung vẽ càng lớn thì thời gian vẽ càng lâu, vì bot phải nhấp chuột riêng cho từng ô cần tô.

#### 4. Thiết lập bảng màu

Nếu đã có tệp `palette_colors.csv`, bot sẽ tải danh sách màu từ tệp này. Một bảng màu đầy đủ thường có **250 màu**. Bot sẽ bỏ qua bước quét trực tiếp trong game và thông báo số lượng màu đã tải được.

Nếu chưa có tệp này, bot sẽ hỏi bạn có muốn quét bảng màu trong game hay không.

- Nhấn Enter để bắt đầu quét bảng màu.
- Nhập `N` để bỏ qua. Khi vẽ, bạn sẽ phải tự chọn từng màu trong game.

Quá trình quét bảng màu diễn ra như sau:

1. Giữ giao diện vẽ mở và đảm bảo bảng màu đang hiển thị trên màn hình.
2. Đưa con trỏ chuột đến **góc trên bên trái của bảng màu lục giác**, ngay sát mép ngoài của ô màu đầu tiên.

   <img src="images/example/example-hex-corner.png" alt="Vị trí đặt con trỏ chuột ở góc trên bên trái của bảng màu lục giác, ngay sát mép ngoài của ô màu đầu tiên" width="700" height="400">

3. Nhấn Enter. Bạn có **5 giây** để đặt con trỏ vào đúng vị trí và giữ nguyên. Sau khi đếm ngược, bot sẽ chụp ảnh vùng bảng màu.
4. Phải có ít nhất 20 ô màu lục giác hiển thị trong vùng chụp. Nếu ảnh chụp bị đen, vùng chụp quá nhỏ hoặc không có đủ ô màu, bot sẽ yêu cầu thử lại. Nhấn Enter để thử lại, nhập `N` để dừng hoặc nhập `thu cong` để tự chọn màu khi vẽ.
5. Bot nhấp vào bảng màu để đưa cửa sổ game lên phía trước, sau đó **giữ nút chuột trái và kéo danh sách xuống**. Bot không dùng con lăn chuột vì thao tác này sẽ làm phóng to hoặc thu nhỏ hình vẽ.
6. Bot tiếp tục kéo cho đến khi danh sách không còn di chuyển được nữa, sau đó kéo trở lại đầu danh sách.
7. Bot lưu kết quả vào hai tệp `palette_colors.csv` và `images/palette/palette_preview.png`.

Bạn có thể mở `images/palette/palette_preview.png` để kiểm tra kết quả quét. Các chấm hồng tím phải nằm trên các ô màu lục giác, không nằm trên nút bấm hay vùng trống của bảng màu.

Sau đó, bot sẽ hỏi **Dùng các màu này?**

- Nhấn Enter để xác nhận sử dụng bảng màu vừa quét.
- Nhập `N` để xác định lại vị trí bảng màu và quét lại.
- Nhập `thu cong` để tự chọn từng màu khi vẽ.

Các màu trong tệp CSV được sắp xếp theo thứ tự **từ trên xuống dưới của bảng màu**. Mỗi hàng trong game có năm màu. Cột `line` biểu thị hàng chứa màu, còn `index` là số thứ tự của màu trong danh sách (bắt đầu từ `0`). Các cột `hex`, `r`, `g` và `b` chứa thông tin mã màu HEX và các thành phần RGB tương ứng.

Nếu bảng màu đã lưu không chính xác, hãy xóa `palette_colors.csv` rồi chạy lại bot. Bot sẽ quét lại bảng màu và tạo tệp mới. Không thay đổi thứ tự các dòng trong tệp CSV, vì cơ chế cuộn tự động dựa vào thứ tự màu từ trên xuống dưới.

#### 5. Xử lý ảnh và kiểm tra ảnh xem trước

Bot sẽ tự động xử lý ảnh `images/drawing.png` và tạo tệp `images/preview/preview.png`. Bot không dừng riêng ở bước này, nhưng bạn có thể kiểm tra ảnh xem trước trong lúc bot chờ bạn trả lời câu hỏi tiếp theo.

Trong quá trình xử lý, bot sẽ:

- Loại bỏ các vùng màu gần trắng nối liền với mép ngoài của ảnh. Những vùng màu trắng nằm bên trong đường viền kín, chẳng hạn như khuôn mặt của nhân vật, vẫn được giữ lại và tô màu.
- Cắt bỏ phần lề trống xung quanh ảnh.
- Tăng nhẹ độ tương phản, màu sắc và độ sắc nét để các chi tiết vẫn rõ ràng sau khi thu nhỏ ảnh.
- Điều chỉnh kích thước ảnh cho vừa với lưới, giữ nguyên tỷ lệ và căn giữa để ảnh không bị biến dạng. Nên chuẩn bị `images/drawing.png` dưới dạng ảnh vuông để tận dụng tối đa diện tích khung vẽ.
- Chuyển từng điểm ảnh sang màu gần giống nhất trong `palette_colors.csv`.

Tệp `images/preview/preview.png` là ảnh xem trước của lưới được phóng to gấp 20 lần trên nền xám nhạt, giúp bạn dễ dàng phân biệt những ô được tô màu trắng với phần để trống. Bot sẽ không tô các vùng trống xung quanh hình. Hãy kiểm tra ảnh xem trước trước khi xác định vị trí khung vẽ. Nếu kết quả chưa đúng như mong muốn, hãy dừng bot, chỉnh lại `images/drawing.png` hoặc tệp CSV rồi chạy lại.

Sau đó, bot hỏi bạn muốn dùng chế độ nào.

1. OKLab.
2. Adaptive Diffusion.
3. RGB tăng cường.

Ba chế độ này vẽ bằng cách bấm chuột, sau khi bạn xác định vị trí khung vẽ. Ảnh xem trước của chúng là `images/preview/preview_oklab.png`, `preview_adaptive.png` và `preview_rgb.png`.

4. Ghi vào tệp vẽ của game. Không bấm chuột và không đánh dấu khung vẽ. Bot dùng `images/drawing.png` và kích thước khung vẽ bạn đã chọn. Hãy bắt đầu một bản vẽ cỡ đó trong game trước, để có tệp lưu. Các bước:

   1. Nhập đường dẫn tới thư mục `AppData\DrawPixel` của Primoria, ví dụ `D:\Games\Primoria\AppData\DrawPixel`. Có thể nhập thư mục `AppData` hoặc `Primoria`. Nhấn Enter để dùng `D:\Games\Primoria\AppData\DrawPixel`.
   2. Bot chọn bản vẽ **mới nhất** trong thư mục đó có đúng kích thước và ghi `images/preview/preview_inject.png`, các ô trống là trong suốt. Nhấn Enter để ghi hình vào bản vẽ, hoặc `N` để giữ nguyên tệp. Câu hỏi tiếp theo giữ phía trên của hình ở phía trên. Gõ `N` nếu hình sẽ bị lật ngược.
   3. Trong game, **đóng khung vẽ mà không lưu**. Việc này giữ một bản lưu tạm.
   4. **Mở lại đúng khung vẽ đó** và kiểm tra hình đã hiện chưa.
   5. **Nhấn lưu.** Game gửi hình lên máy chủ và xóa tệp trên máy.

   Hình được căn giữa, giữ nguyên tỷ lệ. Bot ghi đúng màu của hình, không dùng màu trong bảng lục giác. Ô trong suốt vẫn để trống. Tệp gốc được sao chép trước thành cùng tên và thêm `.bak`. Bản sao lưu cũ không bao giờ bị ghi đè, nên lần chạy thứ hai ghi `.bak1`. Sau đó bot dừng lại. Nếu khung vẽ đang mở sẵn khi bạn ghi, game giữ bản của nó và có thể ghi đè lên tệp, nên hãy luôn đóng khung vẽ rồi mở lại.

Với lựa chọn 1 đến 3, terminal sẽ thông báo tổng số màu và số ô cần tô trong lần vẽ này. Bot tô **từ đầu danh sách màu đã lưu xuống cuối**, nên xong một nhóm màu trước khi sang nhóm tiếp theo.

#### 6. Xác định vị trí khung vẽ

Bot cần hai góc ngoài của khung vẽ để tính khoảng cách giữa các ô.

1. Chỉnh tỷ lệ chiều cao khung vẽ lên **110%** nếu bạn chưa thiết lập ở bước trước.
2. Đưa con trỏ chuột vào **góc ngoài phía trên bên trái của khung vẽ**, nơi lưới gặp khung.
3. Nhấn Enter rồi giữ con trỏ ở đúng vị trí đó. Bot sẽ đếm ngược 5 giây trước khi ghi nhận tọa độ chuột.
4. Thực hiện tương tự với **góc ngoài phía dưới bên phải của khung vẽ**, nơi ô cuối cùng gặp khung.

   <img src="images/example/example-canvas-corner-selected.png" alt="Tỷ lệ chiều cao khung vẽ được đặt ở mức 110%, với các mũi tên chỉ vị trí điều chỉnh và ô ở góc dưới bên phải của lưới" width="700" height="400">

Bot sẽ hiển thị khoảng cách giữa các ô theo chiều ngang và chiều dọc, tính bằng pixel trên màn hình. Hai chiều phải bằng nhau trong giới hạn sai số cho phép khoảng nửa ô. Nếu không đạt yêu cầu:

- Bot sẽ hiển thị cảnh báo và yêu cầu bạn xác định lại vị trí của cả hai ô.
- Điều chỉnh tỷ lệ chiều cao khung vẽ cho đến khi các ô trở thành hình vuông, sau đó xác định lại hai vị trí.

Hãy đặt con trỏ đúng vào hai góc ngoài của lưới, không đặt vào tâm một ô và không đặt ra ngoài thanh cuộn màu vàng. Khoảng cách giữa hai điểm là toàn bộ khung vẽ bạn đã chọn (16, 32, 64 hoặc 128 ô). Mỗi lần bấm nằm cách góc nửa ô.

Khi chiều rộng và chiều cao khớp nhau, hình chữ nhật đỏ vẫn hiện trên khung vẽ. Nhấn Enter nếu nó khớp, hoặc gõ `N` để đánh dấu lại hai góc. Sau khi bạn chấp nhận, bot chọn màu đen (`#000000`) và bấm toàn bộ ô ở hai hàng đầu và hai cột đầu. Sau đó bot hỏi mọi ô đó đã được tô chưa.

- Nếu đã tô đủ, xóa màu đen đó rồi nhấn Enter. Bot tiếp tục.
- Gõ `N` nếu còn ô trống. Đánh dấu lại hai góc.

#### 7. Chọn chế độ chọn màu tự động hoặc thủ công

```text
1. Tự động. Chương trình sẽ bấm từng màu cho bạn.
2. Thủ công. Bạn tự bấm từng màu.
```

Nhấn Enter để chọn chế độ tự động hoặc nhập `2` để chọn chế độ thủ công.

**Tự động:** Nếu danh sách màu được tải từ tệp CSV, bot vẫn cần xác định vị trí bảng màu lục giác trên màn hình. Đưa con trỏ đến **góc trên bên trái của bảng màu**, ngay sát mép ngoài của ô màu đầu tiên, rồi nhấn Enter và giữ nguyên vị trí trong 5 giây đếm ngược. Các điều kiện kiểm tra giống như khi quét bảng màu: độ phân giải cửa sổ game phải khớp và phải hiển thị đủ số ô màu cần thiết. Nếu bot không xác định được bảng màu và bạn chọn không thử lại, bot sẽ tự chuyển sang chế độ chọn màu thủ công.

**Thủ công:** Bot sẽ không thao tác trên bảng màu. Trước khi vẽ mỗi màu, bot sẽ dừng lại, hiển thị màu cần chọn và chờ bạn xác nhận.

#### 8. Bắt đầu vẽ

Nhấp vào khung vẽ trong game để đưa cửa sổ Primoria lên phía trước, sau đó nhấn Enter trong terminal để bắt đầu.

Từ thời điểm này, hãy để bot tự điều khiển chuột cho đến khi hoàn tất quá trình vẽ.

### Bot hoạt động như thế nào?

Bot tô từ đầu danh sách màu đã lưu xuống cuối, nên xong một nhóm màu trước khi sang nhóm tiếp theo. Với mỗi màu, terminal sẽ hiển thị mã HEX bằng chính màu tương ứng, kèm theo số lượng ô cần tô.

**Chế độ tự động**

1. Bot nhấp vào bảng màu một lần để đảm bảo thao tác kéo tiếp theo được thực hiện trong game thay vì trong terminal.
2. Bot nhận diện các ô màu lục giác đang hiển thị và đối chiếu với vị trí của màu tiếp theo trong `palette_colors.csv`.
3. Bot giữ nút chuột trái và **chỉ kéo danh sách lên hoặc xuống theo hướng có màu cần tìm**. Giá trị `index` càng nhỏ thì màu càng nằm gần đầu danh sách.
4. Bot ngừng kéo theo hướng đó khi danh sách không còn di chuyển.
5. Nếu màu cần tìm nằm ở hướng còn lại, bot sẽ kéo ngược lại.
6. Bot nhấp vào ô màu cần chọn. Ô màu đầu tiên được nhấp hai lần vì lần nhấp đầu tiên có thể chỉ có tác dụng đưa cửa sổ game lên phía trước.
7. Bot lần lượt tô tất cả các ô cần dùng màu đó. Lần bấm đầu tiên cách góc trên bên trái mà bạn đã đánh dấu nửa ô, và các ô sau dùng khoảng cách đã đo.

**Chế độ thủ công**

Với mỗi màu, bạn thực hiện như sau:

1. Xem mã HEX và số lượng ô cần tô được hiển thị trong terminal.
2. Tự chọn màu tương ứng trong game.
3. Nhấn Enter. Bot sẽ bắt đầu tô màu sau **3 giây**.
4. Bot tô tất cả các ô cần dùng màu đó, sau đó dừng lại để chờ bạn chọn màu tiếp theo.

Khi hoàn tất tất cả các nhóm màu, terminal sẽ hiển thị thông báo **Đã vẽ xong.**

### Cách dừng bot

Đưa con trỏ chuột vào **góc trên bên trái của màn hình** để kích hoạt cơ chế dừng khẩn cấp (fail-safe) của PyAutoGUI và ngắt quá trình vẽ. Bạn cũng có thể đóng cửa sổ terminal để dừng bot.

Nếu dừng giữa chừng, những ô đã tô vẫn được giữ nguyên trong game. Khi muốn chạy lại, hãy sử dụng khung vẽ trống để tránh vẽ đè lên hình hiện có.

### Khắc phục sự cố

**Màu trong game không giống với ảnh xem trước.** Xóa `palette_colors.csv` rồi chạy lại bot để quét lại bảng màu. Kiểm tra `images/palette/palette_preview.png` trước khi xác nhận sử dụng bảng màu mới.

**Bot báo không đủ số ô màu hoặc ảnh chụp bảng màu bị đen.** Đảm bảo cửa sổ game có đúng độ phân giải đã chọn khi chạy bot và không bị cửa sổ khác che khuất. Đặt con trỏ ở góc trên bên trái, sát mép ngoài của ô màu đầu tiên, không đặt giữa ô màu. Giữ nguyên vị trí chuột trong thời gian đếm ngược. Mở `images/palette/palette_capture_debug.png` để xem ảnh bot vừa chụp và số ô màu đã nhận ra.

**Danh sách màu không cuộn được.** Nhấp vào bảng màu một lần để đưa cửa sổ game lên phía trước, sau đó thử lại bước đó. Bot cuộn danh sách bằng cách giữ và kéo chuột trái. Không sử dụng con lăn chuột khi bot đang hoạt động, vì thao tác này sẽ phóng to hoặc thu nhỏ hình vẽ.

**Chiều rộng và chiều cao của ô không bằng nhau.** Chỉnh tỷ lệ chiều cao khung vẽ lên 110%, sau đó đánh dấu lại hai góc ngoài của khung vẽ. Đưa chuột vào góc ngoài phía trên bên trái và góc ngoài phía dưới bên phải của lưới.

**Bot vẽ bỏ sót hàng hoặc hình bị lệch sang một bên.** Có thể bạn đã chọn sai hai góc ngoài của lưới, hoặc kích thước lưới đã chọn trong bot không trùng với khung vẽ trong game. Hãy chạy lại bot và chọn đúng kích thước khung vẽ đang sử dụng.

**Vùng màu trắng không hiển thị như mong muốn.** Các vùng màu trắng nằm ngoài hình vẽ sẽ được loại bỏ, còn các vùng màu trắng nằm trong đường viền kín sẽ được giữ lại. Nếu một vùng trắng nối liền với mép ngoài của ảnh, bot sẽ xem đó là phần nền và không tô màu.

**Bạn muốn vẽ một ảnh khác.** Thay tệp `images/drawing.png` bằng ảnh mới, chạy lại bot và kiểm tra `images/preview/preview.png` trước khi bắt đầu vẽ.

### Thời gian vẽ và các khoảng chờ

Bot đã được thiết lập sẵn các khoảng chờ sau:

| Thao tác | Thời gian chờ |
| --- | --- |
| Đếm ngược trước khi ghi nhận tọa độ chuột | 5 giây |
| Chờ sau khi bạn chọn màu thủ công | 3 giây |
| Khoảng cách thời gian giữa hai lần nhấp chuột trên khung vẽ | 0,03 giây |
| Chờ sau khi nhấp vào một ô trong bảng màu | 0,2 giây |

Khung vẽ 128×128 có nhiều màu sẽ mất khá nhiều thời gian để hoàn thành. Bạn có thể dựa vào tổng số ô cần tô mà bot hiển thị sau khi tạo ảnh xem trước để ước tính thời gian vẽ.

### Cấu trúc mã nguồn

Tệp `drawbot/cli.py` điều phối toàn bộ quy trình theo thứ tự: chọn ngôn ngữ, chọn độ phân giải, chọn kích thước khung vẽ, thiết lập bảng màu, xử lý ảnh, xác định vị trí khung vẽ và bắt đầu vẽ.

| Mô-đun | Chức năng |
| --- | --- |
| `draw-bot.py` | Khởi động chương trình và thiết lập tỷ lệ hiển thị màn hình trước khi nạp các thư viện điều khiển chuột. |
| `drawbot/cli.py` | Hiển thị các câu hỏi và điều phối từng bước theo đúng thứ tự. |
| `drawbot/i18n.py` | Quản lý nội dung tiếng Anh, tiếng Việt và ngôn ngữ được chọn khi khởi động. |
| `drawbot/image_prep.py` | Cắt ảnh, loại bỏ nền trắng bên ngoài, điều chỉnh kích thước ảnh cho vừa với lưới, ánh xạ màu và tạo `images/preview/preview.png`. |
| `drawbot/canvas_save.py` | Đọc một tệp DrawPixel và ghi hình vào tệp đó khi bạn chọn chế độ 4. |
| `drawbot/palette.py` | Tải hoặc quét bảng màu, cuộn danh sách và tìm ô màu cần chọn. |
| `drawbot/swatches.py` | Nhận diện các ô màu lục giác trong ảnh chụp bảng màu. |
| `drawbot/painter.py` | Chọn từng màu và điều khiển chuột để tô các ô tương ứng trên khung vẽ. |
| `drawbot/config.py` | Lưu cấu hình độ phân giải, kích thước khung vẽ, tên tệp và các khoảng chờ. |
| `drawbot/console.py` | Hiển thị các nhãn thông báo có màu như Bước, Hỏi, Chờ và các nhãn khác trong terminal. |
| `drawbot/platform.py` | Xử lý tọa độ chuột, khoảng cách giữa các ô trên lưới và cơ chế dừng khẩn cấp ở góc trên bên trái màn hình. |
