"""English and Vietnamese text for one run. English is the usual choice."""

_language = "en"

_LABELS = {
    "en": {
        "step": "Step",
        "ask": "Ask",
        "wait": "Wait",
        "ok": "Ok",
        "draw": "Draw",
        "hint": "Hint",
        "option": "Option",
        "warn": "WARNING",
        "problem": "Problem",
    },
    "vi": {
        "step": "Bước",
        "ask": "Hỏi",
        "wait": "Chờ",
        "ok": "Xong",
        "draw": "Vẽ",
        "hint": "Gợi ý",
        "option": "Lựa chọn",
        "warn": "CẢNH BÁO",
        "problem": "Lỗi",
    },
}

_TEXT = {
    "en": {
        "choose_image_mode": "Choose image processing mode.",
        "preparing_previews": "Preparing a preview for each mode...",
        "previews_ready": "Previews have been generated in {path}. Please view them and pick one mode.",
        "image_mode_dark": "0. Dark mode - Converts the image to grayscale, then uses OKLab. File: {path}",
        "image_mode_oklab": "1. OKLab - Clean colors and sharp details. File: {path}",
        "image_mode_adaptive": "2. Adaptive Diffusion - Improved color blending with edge protection. File: {path}",
        "image_mode_rgb": "3. Enhanced RGB - Stronger contrast, colors and fine details. File: {path}",
        "image_mode_inject": "4. Smooth inject into the game save. Crops square and shrinks with Lanczos. No clicking. Uses images/drawing.png. File: {path}",
        "ask_image_mode": "View the previews, then choose 1, 2, 3, or 4, or press Enter for {default}.",
        "warn_image_mode": "Please choose 1, 2, 3, or 4.",
        "using_image_mode": "Using {mode}.",
        "inject_mode_name": "Inject",
        "inject_overview": "Inject steps.",
        "inject_s1": "1. Type the path to the Primoria AppData\\DrawPixel folder.",
        "inject_s2": "2. The bot writes images/drawing.png into the newest drawing in that folder.",
        "inject_s3": "3. In the game, close the canvas without saving. This keeps a temporary save.",
        "inject_s4": "4. Open the same canvas again and check the picture.",
        "inject_s5": "5. Press save. The game then sends the picture to the server.",
        "inject_step_folder": "Step 1. Where is the DrawPixel folder?",
        "inject_folder_hint": "For example {path}. The Primoria or AppData folder works too.",
        "ask_inject_dir": "Type the path to the DrawPixel folder.",
        "ask_inject_dir_saved": "Press Enter to use {default}, or type a different path to the DrawPixel folder.",
        "inject_no_folder": "The DrawPixel folder was not found: {path}",
        "inject_missing_image": "The picture was not found: {path}",
        "inject_none": "No {grid} by {grid} drawing was found in {path}. Start a drawing of that size in the game first.",
        "inject_latest": "Step 2. The newest drawing is {name} in {path}.",
        "inject_now": "Now do this in the game.",
        "inject_local_note": "The game must load the file when the canvas opens. If the canvas was already open, close it first, then open it again.",
        "inject_preview": "Saved a preview of the picture that will be written: {path}",
        "ask_inject_confirm": "Write this picture into the drawing? Press Enter for yes, or N to cancel.",
        "inject_cancelled": "The drawing was not changed.",
        "ask_inject_flip": "Keep the top of the picture on top? Press Enter for yes, or N to turn it upside down.",
        "inject_written": "Wrote the picture into {path}. A backup is at {backup}.",
        "inject_bad_file": "That drawing could not be read: {reason}",
        "palette_required": "A calibrated game palette is required.",
        "language_set": "Using English.",
        "usual": " (usual)",
        "size_pair": "{width} by {height}",
        "choose_screen": "Choose your screen size.",
        "screen_option": "{index}. {width} by {height}{marker}",
        "ask_screen": "Type 1-{count}, or press Enter for {width} by {height}.",
        "warn_screen": "Please type 1-{count}, or one of: {sizes}.",
        "choose_canvas": "Choose the canvas size.",
        "canvas_option": "{index}. {size} by {size}{marker}",
        "ask_grid": "Type 1-{count} or a size, or press Enter for {default}.",
        "warn_grid": "Please type 1-{count}, or one of: {sizes}.",
        "choose_paint": "How should each color be chosen?",
        "paint_auto": "1. Automatic. The program clicks each color for you.",
        "paint_manual": "2. Manual. You click each color yourself.",
        "ask_paint": "Press Enter for automatic, or type 2 for manual.",
        "using_screen": "Using a {width} by {height} screen.",
        "saved_found": "Saved positions from last time:",
        "saved_screen": "Screen: {width} x {height}",
        "saved_top_left": "Canvas top-left: ({x}, {y})",
        "saved_bottom_right": "Canvas bottom-right: ({x}, {y})",
        "saved_palette": "Palette corner box: left {left}, top {top}, right {right}, bottom {bottom}",
        "saved_palette_none": "Palette corner box: not saved",
        "ask_use_saved": "Use these saved positions and skip marking the corners? Press Enter for yes, or N to mark them again.",
        "saved_written": "Positions saved to {path}.",
        "hint_scale": "Set the canvas height scale to 110% before you start.",
        "hint_saved": "Saved colors are in {path}.",
        "hint_saved_wrong": "If those colors look wrong, delete {path} and run this again.",
        "using_canvas": "Using a {grid} by {grid} canvas.",
        "loaded_colors": "Loaded {count} saved colors. Skipping the color scan.",
        "preparing": "Preparing your picture...",
        "colors_to_paint": "{count} colors to paint.",
        "squares_to_click": "{count} squares to click.",
        "mark_canvas": "Mark the canvas.",
        "hint_scale_best": "Set the canvas height scale to 110% for the best result.",
        "hover_top_left": "Hover the outer top-left corner of the canvas, where the grid meets the frame.",
        "hover_bottom_right": "Hover the outer bottom-right corner of the canvas, where the grid meets the frame.",
        "square_step": "Each square is about {step_x:.3f} across and {step_y:.3f} down.",
        "squares_match": "Square width and height match.",
        "ask_box_ok": "Does the red rectangle line up with the canvas? Press Enter if it does, or N to mark the corners again. This test is not 100% accurate, so the next step will test for errors.",
        "check_rows": "Painting the first two rows and the first two columns black to check the grid.",
        "select_black": "Select black, #000000, in the game, then press Enter.",
        "ask_rows_filled": "Did every square in the first two rows and the first two columns fill? If yes, clear the color and press Enter, or N to mark the corners again.",
        "rows_mark_again": "Mark the outer top-left and bottom-right corners of the canvas again.",
        "squares_unequal": "The squares are not equal. Width and height must match, or some lines will be skipped.",
        "hint_mark_again": "Set the canvas height scale so the grid is square, then mark the two corners again.",
        "canvas_edge_missing": "The canvas edge was not visible. Hover the corner squares again.",
        "canvas_grid_mismatch": "Those squares do not match a {grid} by {grid} canvas.",
        "ask_corner_skip": "Press Enter to mark both corners again, or type skip to use the hovered points.",
        "corners_adjusted": "Those squares were not the true corner cells. The pointer moved to the corrected corners.",
        "hint_corners_adjusted": "Aim at the center of the first and last squares on the next try.",
        "ask_corner_continue": "Press Enter to continue with the corrected corners. Type again to mark both corners once more.",
        "hint_table_unset": "The color table was not set, so you will click each color yourself.",
        "hint_click_yourself": "You will click each color yourself.",
        "hint_esc_stop": "Press Q at any time to stop painting immediately.",
        "ask_start": "Click the game canvas, then press Enter to start painting.",
        "painting_finished": "Painting finished.",
        "what_next": "What next?",
        "next_again": "1. Draw a new picture with the same settings",
        "next_new": "2. Start a new session (choose settings again)",
        "next_exit": "3. Exit",
        "ask_next": "Choose 1, 2 or 3: ",
        "painting_stopped": "PAINTING STOPPED. Q was pressed.",
        "capture_ask": "{message} Press Enter, then move the mouse if you need to.",
        "reading_spot": "Reading the spot in {i}...",
        "got_it": "Got it.",
        "square_count": "{count} squares",
        "clicking_swatch": "Clicking that color in the palette.",
        "cannot_choose": "The program cannot choose this color. Please choose it manually.",
        "select_color": "Select this color in the game, then press Enter. Painting starts {seconds} seconds later.",
        "painting_starts": "Painting starts in {i}...",
        "finished_color": "Finished this color.",
        "colors_on_screen": "{count} colors are already on screen.",
        "drag_down_rest": "Dragging the color list down for the rest.",
        "list_did_not_move": "The color list did not move. Click the color table once so the game is in front, then run this step again.",
        "moved_colors": "Moved. {added} new colors, {count} in total.",
        "drag_back_top": "Dragging the color list back to the top.",
        "list_at_end": "The color list is at the {end}.",
        "end_top": "top",
        "end_bottom": "bottom",
        "drag_up": "Dragging the color list up.",
        "drag_way": "Dragging the color list {way}. This color is number {number} on the list.",
        "drag_way_only": "Dragging the color list {way}.",
        "way_up": "up",
        "way_down": "down",
        "saved_colors": "Saved {count} colors to {path}.",
        "leave_screen": "Leave the drawing screen open, with the color list visible.",
        "hover_table": "Hover the top-left corner of the color table, just outside the first color.",
        "corner_off": "That corner is off the screen.",
        "try_again": "Try again? Press Enter to try again, N for no, or type manual.",
        "black_area": "That area came back black, so no colors could be read.",
        "point_again": "Leave the game window in front and point at the color table again. Press Enter to try again, N for no, or type manual.",
        "need_colors": "Need at least {count} colors in view.",
        "point_corner": "Point at the outer top-left corner of the color table. The game window should be {width} by {height}. Press Enter to try again, N for no, or type manual.",
        "automatic_mode": "Choose the color palette position.",
        "colors_saved_in": "Colors are already saved in {path}.",
        "read_colors": "Read the colors from the game.",
        "not_saved_yet": "They are not saved yet, so this run will read them once.",
        "window_full": "The game window should be {width} by {height}, so the color table is full size.",
        "monitor_different": "The monitor itself can be a different size.",
        "skip_pick_by_hand": "If you skip this, you will pick each color by hand.",
        "ask_read": "Read the colors from the game? Press Enter for yes, or N for no.",
        "found_colors": "Found {count} colors.",
        "ask_use": "Use these colors? Press Enter for yes, N to try again, or type manual.",
        "saved_preview": "Saved a preview image: {path}",
        "saved_check": "Saved a color-table check: {path}",
        "saved_palette_debug": "Saved a debug capture ({count} swatches found): {path}",
    },
    "vi": {
        "choose_image_mode": "Chọn chế độ xử lý hình ảnh.",
        "preparing_previews": "Đang tạo ảnh xem trước cho từng chế độ...",
        "previews_ready": "Ảnh xem trước đã được tạo trong {path}. Hãy xem và chọn một chế độ.",
        "image_mode_dark": "0. Chế độ tối - Chuyển ảnh sang thang xám rồi dùng OKLab. Tệp: {path}",
        "image_mode_oklab": "1. OKLab - Màu sắc gọn, đường nét rõ ràng. Tệp: {path}",
        "image_mode_adaptive": "2. Adaptive Diffusion - Phối màu tốt hơn, hạn chế mất chi tiết. Tệp: {path}",
        "image_mode_rgb": "3. RGB tăng cường - Tăng nhẹ độ tương phản, màu sắc và độ nét. Tệp: {path}",
        "image_mode_inject": "4. Ghi mịn vào tệp vẽ của game. Cắt vuông và thu nhỏ bằng Lanczos. Không bấm chuột. Dùng images/drawing.png. Tệp: {path}",
        "ask_image_mode": "Xem ảnh xem trước, rồi nhập 1, 2, 3 hoặc 4, hoặc nhấn Enter để dùng {default}.",
        "warn_image_mode": "Vui lòng chọn 1, 2, 3 hoặc 4.",
        "using_image_mode": "Đang sử dụng chế độ {mode}.",
        "inject_mode_name": "Ghi vào tệp vẽ",
        "inject_overview": "Các bước ghi hình.",
        "inject_s1": "1. Nhập đường dẫn tới thư mục Primoria\\AppData\\DrawPixel.",
        "inject_s2": "2. Bot ghi images/drawing.png vào bản vẽ mới nhất trong thư mục đó.",
        "inject_s3": "3. Trong game, đóng khung vẽ mà không lưu. Việc này giữ một bản lưu tạm.",
        "inject_s4": "4. Mở lại đúng khung vẽ đó và xem hình.",
        "inject_s5": "5. Nhấn lưu. Game sẽ gửi hình lên máy chủ.",
        "inject_step_folder": "Bước 1. Thư mục DrawPixel nằm ở đâu?",
        "inject_folder_hint": "Ví dụ {path}. Có thể nhập thư mục Primoria hoặc AppData.",
        "ask_inject_dir": "Nhập đường dẫn tới thư mục DrawPixel.",
        "ask_inject_dir_saved": "Nhấn Enter để dùng {default}, hoặc nhập đường dẫn khác tới thư mục DrawPixel.",
        "inject_no_folder": "Không thấy thư mục DrawPixel: {path}",
        "inject_missing_image": "Không thấy hình: {path}",
        "inject_none": "Không có bản vẽ {grid} x {grid} trong {path}. Hãy bắt đầu một bản vẽ cỡ đó trong game trước.",
        "inject_latest": "Bước 2. Bản vẽ mới nhất là {name} trong {path}.",
        "inject_now": "Bây giờ hãy làm trong game.",
        "inject_local_note": "Game phải đọc tệp khi khung vẽ mở. Nếu khung vẽ đã mở sẵn, hãy đóng rồi mở lại.",
        "inject_preview": "Đã lưu ảnh xem trước phần sẽ được ghi: {path}",
        "ask_inject_confirm": "Ghi hình này vào bản vẽ? Nhấn Enter để ghi, hoặc N để hủy.",
        "inject_cancelled": "Bản vẽ không bị thay đổi.",
        "ask_inject_flip": "Giữ phía trên của hình ở phía trên? Nhấn Enter để giữ, hoặc N để lật ngược.",
        "inject_written": "Đã ghi hình vào {path}. Bản sao lưu nằm ở {backup}.",
        "inject_bad_file": "Không đọc được bản vẽ: {reason}",
        "palette_required": "Cần có bảng màu đã được hiệu chỉnh.",
        "language_set": "Dùng tiếng Việt.",
        "usual": " (hay dùng)",
        "size_pair": "{width} x {height}",
        "choose_screen": "Chọn kích thước cửa sổ game.",
        "screen_option": "{index}. {width} x {height}{marker}",
        "ask_screen": "Gõ 1-{count}, hoặc nhấn Enter để dùng {width} x {height}.",
        "warn_screen": "Hãy gõ 1-{count}, hoặc một trong các kích thước: {sizes}.",
        "choose_canvas": "Chọn kích thước khung vẽ.",
        "canvas_option": "{index}. {size} x {size}{marker}",
        "ask_grid": "Gõ 1-{count} hoặc một kích thước, hoặc nhấn Enter để dùng {default}.",
        "warn_grid": "Hãy gõ 1-{count}, hoặc một trong các số: {sizes}.",
        "choose_paint": "Chọn màu bằng cách nào?",
        "paint_auto": "1. Tự động. Chương trình sẽ bấm từng màu cho bạn.",
        "paint_manual": "2. Thủ công. Bạn tự bấm từng màu.",
        "ask_paint": "Nhấn Enter để chọn tự động, hoặc gõ 2 để chọn thủ công.",
        "using_screen": "Dùng cửa sổ game {width} x {height}.",
        "saved_found": "Vị trí đã lưu từ lần trước:",
        "saved_screen": "Màn hình: {width} x {height}",
        "saved_top_left": "Góc trên bên trái của khung vẽ: ({x}, {y})",
        "saved_bottom_right": "Góc dưới bên phải của khung vẽ: ({x}, {y})",
        "saved_palette": "Vùng góc bảng màu: trái {left}, trên {top}, phải {right}, dưới {bottom}",
        "saved_palette_none": "Vùng góc bảng màu: chưa lưu",
        "ask_use_saved": "Dùng các vị trí đã lưu và bỏ qua bước đánh dấu góc? Nhấn Enter để đồng ý, hoặc gõ N để đánh dấu lại.",
        "saved_written": "Đã lưu vị trí vào {path}.",
        "hint_scale": "Đặt tỷ lệ chiều cao khung vẽ thành 110% trước khi bắt đầu.",
        "hint_saved": "Màu đã lưu nằm trong {path}.",
        "hint_saved_wrong": "Nếu các màu đó bị sai, xóa {path} rồi chạy lại.",
        "using_canvas": "Dùng khung vẽ {grid} x {grid}.",
        "loaded_colors": "Đã tải {count} màu đã lưu. Bỏ qua bước quét màu.",
        "preparing": "Đang chuẩn bị ảnh...",
        "colors_to_paint": "{count} màu sẽ được vẽ.",
        "squares_to_click": "{count} ô sẽ được bấm.",
        "mark_canvas": "Đánh dấu khung vẽ.",
        "hint_scale_best": "Đặt tỷ lệ chiều cao khung vẽ thành 110% để kết quả đúng nhất.",
        "hover_top_left": "Đưa chuột vào góc ngoài phía trên bên trái của khung vẽ, nơi lưới gặp khung.",
        "hover_bottom_right": "Đưa chuột vào góc ngoài phía dưới bên phải của khung vẽ, nơi lưới gặp khung.",
        "square_step": "Mỗi ô rộng khoảng {step_x:.3f} và cao khoảng {step_y:.3f}.",
        "squares_match": "Chiều rộng và chiều cao của ô khớp nhau.",
        "ask_box_ok": "Hình chữ nhật đỏ có khớp khung vẽ không? Nhấn Enter nếu khớp, hoặc gõ N để đánh dấu lại hai góc. Không cần nhất thiết khớp 100, bước tiếp theo sẽ test xem có bị lỗi không.",
        "check_rows": "Tô hai hàng đầu và hai cột đầu bằng màu đen để kiểm tra lưới.",
        "select_black": "Chọn màu đen #000000 trong game, rồi nhấn Enter.",
        "ask_rows_filled": "Mọi ô ở hai hàng đầu và hai cột đầu đã được tô chưa? Nếu rồi, xóa màu đó rồi nhấn Enter, hoặc gõ N để đánh dấu lại hai góc.",
        "rows_mark_again": "Đánh dấu lại góc ngoài trên bên trái và góc ngoài dưới bên phải của khung vẽ.",
        "squares_unequal": "Các ô không đều. Chiều rộng và chiều cao phải bằng nhau, nếu không một số dòng sẽ bị bỏ qua.",
        "hint_mark_again": "Chỉnh tỷ lệ chiều cao khung vẽ cho đến khi các ô vuông, rồi đánh dấu lại hai góc.",
        "canvas_edge_missing": "Không thấy mép khung vẽ. Hãy đưa chuột vào các ô góc lần nữa.",
        "canvas_grid_mismatch": "Các ô đó không khớp khung vẽ {grid} x {grid}.",
        "ask_corner_skip": "Nhấn Enter để đánh dấu lại hai góc, hoặc gõ bỏ qua để dùng các điểm vừa trỏ.",
        "corners_adjusted": "Các ô đó không phải ô góc thật. Chuột đã được đưa tới ô góc đã chỉnh.",
        "hint_corners_adjusted": "Lần sau hãy nhắm vào giữa ô đầu tiên và ô cuối cùng trên lưới.",
        "ask_corner_continue": "Nhấn Enter để tiếp tục với ô góc đã chỉnh. Gõ lai để đánh dấu hai góc một lần nữa.",
        "hint_table_unset": "Chưa xác định được bảng màu, nên bạn sẽ tự bấm từng màu.",
        "hint_click_yourself": "Bạn sẽ tự bấm từng màu.",
        "hint_esc_stop": "Nhấn Q bất cứ lúc nào để dừng vẽ ngay lập tức.",
        "ask_start": "Bấm vào khung vẽ trong game, rồi nhấn Enter để bắt đầu vẽ.",
        "painting_finished": "Đã vẽ xong.",
        "what_next": "Tiếp theo làm gì?",
        "next_again": "1. Vẽ tranh mới với cùng cài đặt",
        "next_new": "2. Bắt đầu phiên mới (chọn lại cài đặt)",
        "next_exit": "3. Thoát",
        "ask_next": "Chọn 1, 2 hoặc 3: ",
        "painting_stopped": "ĐÃ DỪNG VẼ. Bạn đã nhấn Q.",
        "capture_ask": "{message} Nhấn Enter, rồi di chuyển chuột nếu cần.",
        "reading_spot": "Đọc vị trí sau {i}...",
        "got_it": "Đã lấy vị trí.",
        "square_count": "{count} ô",
        "clicking_swatch": "Đang bấm màu đó trên bảng màu.",
        "cannot_choose": "Chương trình không chọn được màu này. Hãy chọn màu bằng tay.",
        "select_color": "Chọn màu này trong game, rồi nhấn Enter. Việc vẽ bắt đầu sau {seconds} giây.",
        "painting_starts": "Bắt đầu vẽ sau {i}...",
        "finished_color": "Xong màu này.",
        "colors_on_screen": "Đã có {count} màu trên màn hình.",
        "drag_down_rest": "Đang kéo danh sách màu xuống để lấy phần còn lại.",
        "list_did_not_move": "Danh sách màu không di chuyển. Bấm vào bảng màu một lần để game nằm phía trước, rồi làm lại bước này.",
        "moved_colors": "Đã kéo. Thêm {added} màu mới, tổng cộng {count} màu.",
        "drag_back_top": "Đang kéo danh sách màu về đầu.",
        "list_at_end": "Danh sách màu đang ở {end}.",
        "end_top": "đầu",
        "end_bottom": "cuối",
        "drag_up": "Đang kéo danh sách màu lên.",
        "drag_way": "Đang kéo danh sách màu {way}. Màu này là màu số {number} trong danh sách.",
        "drag_way_only": "Đang kéo danh sách màu {way}.",
        "way_up": "lên",
        "way_down": "xuống",
        "saved_colors": "Đã lưu {count} màu vào {path}.",
        "leave_screen": "Để màn hình vẽ mở, và để danh sách màu hiện trên màn hình.",
        "hover_table": "Đưa chuột vào góc trên bên trái của bảng màu, ngay sát bên ngoài màu đầu tiên.",
        "corner_off": "Góc đó nằm ngoài màn hình.",
        "try_again": "Thử lại? Nhấn Enter để thử lại, gõ N để dừng, hoặc gõ thu cong để chọn màu bằng tay.",
        "black_area": "Vùng đó trả về màu đen, nên không đọc được màu.",
        "point_again": "Để cửa sổ game ở phía trước và chỉ lại bảng màu. Nhấn Enter để thử lại, gõ N để dừng, hoặc gõ thu cong để chọn màu bằng tay.",
        "need_colors": "Cần thấy ít nhất {count} màu.",
        "point_corner": "Chỉ vào góc trên bên trái phía ngoài của bảng màu. Cửa sổ game phải là {width} x {height}. Nhấn Enter để thử lại, gõ N để dừng, hoặc gõ thu cong để chọn màu bằng tay.",
        "automatic_mode": "Chọn vị trí bảng màu.",
        "colors_saved_in": "Màu đã được lưu trong {path}.",
        "read_colors": "Đọc màu từ game.",
        "not_saved_yet": "Màu chưa được lưu, nên lần chạy này sẽ đọc chúng một lần.",
        "window_full": "Cửa sổ game phải là {width} x {height} thì bảng màu mới đủ kích thước.",
        "monitor_different": "Màn hình máy tính có thể có kích thước khác.",
        "skip_pick_by_hand": "Nếu bỏ qua bước này, bạn sẽ tự chọn từng màu.",
        "ask_read": "Đọc màu từ game? Nhấn Enter nếu có, hoặc gõ N nếu không.",
        "found_colors": "Tìm thấy {count} màu.",
        "ask_use": "Dùng các màu này? Nhấn Enter nếu có, gõ N để thử lại, hoặc gõ thu cong để chọn màu bằng tay.",
        "saved_preview": "Đã lưu ảnh xem trước: {path}",
        "saved_check": "Đã lưu ảnh kiểm tra bảng màu: {path}",
        "saved_palette_debug": "Đã lưu ảnh gỡ lỗi (tìm thấy {count} ô màu): {path}",
    },
}

_ACCENTS = str.maketrans(
    "àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ",
    "aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd",
)

_AUTO = {"", "1", "a", "auto", "automatic", "y", "yes", "co", "tu dong"}
_MANUAL_PAINT = {"2", "m", "manual", "n", "no", "khong", "ko", "thu cong", "chon tay"}
_NO = {"n", "no", "khong", "ko"}
_MANUAL = {"m", "manual", "thu cong", "chon tay"}
_SKIP = {"skip", "s", "bo qua"}
_REMARK = {"again", "retry", "remark", "mark", "lai", "lam lai", "danh dau lai"}


def language():
    """The language chosen for this run. `en` until the first prompt changes it."""
    return _language


def set_language(code):
    """Remember `en` or `vi` for every later line."""
    global _language
    if code not in _TEXT:
        raise ValueError(code)
    _language = code


def label(kind):
    """Console tag for the current language."""
    return _LABELS[_language][kind]


def t(key, **kwargs):
    """One line in the current language. A missing Vietnamese line falls back to English."""
    template = _TEXT[_language].get(key) or _TEXT["en"][key]
    return template.format(**kwargs)


def fold(text):
    """Lowercase an answer and drop Vietnamese accents, so `không` matches `khong`."""
    return str(text).strip().lower().replace("×", "x").translate(_ACCENTS)


def means_auto(choice):
    """True when this answer asks the program to click each color."""
    return fold(choice) in _AUTO


def means_manual_paint(choice):
    """True when this answer asks the person to click each color."""
    return fold(choice) in _MANUAL_PAINT


def means_yes(choice):
    """True for Enter, Y, yes, or có."""
    return fold(choice) in {"", "y", "yes", "co"}


def means_no(choice):
    """True for N, no, or không."""
    return fold(choice) in _NO


def means_manual(choice):
    """True for manual or thủ công."""
    return fold(choice) in _MANUAL


def means_skip(choice):
    """True when the hovered canvas points should be kept as they are."""
    return fold(choice) in _SKIP


def means_remark(choice):
    """True when the canvas corners should be marked again."""
    return fold(choice) in _REMARK


def means_stop(choice):
    """True when a retry should stop and colors will be picked by hand."""
    return means_no(choice) or means_manual(choice)


def choose_language():
    """First prompt. Shown in both languages, because no language has been chosen yet."""
    from drawbot.console import ask, say

    say("step", "Choose a language. / Chọn ngôn ngữ.", gap=True)
    say("option", "1. English (usual)")
    say("option", "2. Tiếng Việt")
    while True:
        choice = fold(ask(
            "Press Enter for English, or type 2 for Vietnamese. "
            "/ Nhấn Enter để dùng tiếng Anh, hoặc gõ 2 để dùng tiếng Việt."
        ))
        if choice in ("", "1", "en", "english", "anh", "tieng anh"):
            set_language("en")
            break
        if choice in ("2", "vi", "vn", "vietnamese", "viet", "tieng viet"):
            set_language("vi")
            break
        say(
            "warn",
            "Press Enter for English, or type 2 for Vietnamese. "
            "/ Nhấn Enter để dùng tiếng Anh, hoặc gõ 2 để dùng tiếng Việt.",
        )
    say("ok", t("language_set"))
