from quotes import get_quotes
import customtkinter as ctk

quotes = get_quotes()
time_left = 60
i = 0
timer_id = None
is_running = False
total_correct_chars = 0
total_typed_chars = 0


def load_highest_score():
    try:
        with open("user-informathion.txt", "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
            return int(first_line) if first_line else 0
    except (FileNotFoundError, ValueError):
        return 0


def save_highest_score(score):
    with open("user-informathion.txt", "w", encoding="utf-8") as f:
        f.write(str(score))


highest_score = load_highest_score()

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

screen = ctk.CTk()
screen.title("Speed Typing Test")
screen.geometry("800x500")
screen.grid_columnconfigure((0, 1, 2), weight=1)


def set_quote_text(quote_text):
    quotes_box.configure(state="normal")
    quotes_box.delete("1.0", "end")
    quotes_box.insert("1.0", quote_text)
    quotes_box.tag_add("pending", "1.0", "end")
    quotes_box.configure(state="disabled")


def colorize_quote(current_quote, typed):
    quotes_box.configure(state="normal")
    for tag in ("correct", "wrong", "pending"):
        quotes_box.tag_remove(tag, "1.0", "end")

    for idx in range(len(current_quote)):
        start = f"1.{idx}"
        end = f"1.{idx + 1}"
        if idx < len(typed):
            tag = "correct" if typed[idx] == current_quote[idx] else "wrong"
        else:
            tag = "pending"
        quotes_box.tag_add(tag, start, end)

    quotes_box.configure(state="disabled")


def count_down():
    global time_left, timer_id
    if time_left > 0:
        time_left -= 1
        timer_label.configure(text=f"Time: {time_left}s")
        timer_id = screen.after(1000, count_down)
    else:
        finish_test()


def start_test():
    global is_running, timer_id
    if is_running:
        return
    is_running = True

    start_button.configure(state="disabled", text="Running", fg_color="#16a34a")
    user_input.configure(state="normal", border_color="#3b82f6", border_width=2)
    user_input.delete(0, "end")
    user_input.focus_set()

    if timer_id is not None:
        screen.after_cancel(timer_id)
    count_down()


def reset_test():
    global time_left, i, timer_id, is_running, total_correct_chars, total_typed_chars
    if timer_id is not None:
        screen.after_cancel(timer_id)
        timer_id = None
    is_running = False
    time_left = 60
    i = 0
    total_correct_chars = 0
    total_typed_chars = 0

    start_button.configure(state="normal", text="Start", fg_color="#3B8ED0")
    timer_label.configure(text=f"Time: {time_left}s")
    set_quote_text(quotes[i])

    user_input.configure(state="normal", border_width=1)
    user_input.delete(0, "end")
    user_input.configure(state="disabled")


def finish_test():
    global is_running, highest_score, timer_id, total_correct_chars, total_typed_chars
    is_running = False
    timer_id = None

    current_quote = quotes[i]
    typed = user_input.get()
    if typed:
        correct_in_partial = sum(
            1 for idx, ch in enumerate(typed) if idx < len(current_quote) and ch == current_quote[idx]
        )
        total_correct_chars += correct_in_partial
        total_typed_chars += len(typed)

    start_button.configure(state="normal", text="Start", fg_color="#3B8ED0")
    user_input.configure(state="disabled", border_width=1)

    wpm = round(total_correct_chars / 5)
    accuracy = round((total_correct_chars / total_typed_chars) * 100) if total_typed_chars > 0 else 0

    if wpm > highest_score:
        highest_score = wpm
        save_highest_score(highest_score)
        highest_score_label.configure(text=f"Best WPM: {highest_score}")

    set_quote_text(f"Time's up!\nWPM: {wpm} | Accuracy: {accuracy}%")
    quotes_box.configure(state="normal")
    quotes_box.tag_remove("pending", "1.0", "end")
    quotes_box.tag_add("correct", "1.0", "end")
    quotes_box.configure(state="disabled")


def advance_quote(event=None):
    global i, total_correct_chars, total_typed_chars
    if not is_running:
        return "break"

    current_quote = quotes[i]
    typed = user_input.get()
    if not typed:
        return "break"

    correct_in_quote = sum(
        1 for idx, ch in enumerate(typed) if idx < len(current_quote) and ch == current_quote[idx]
    )
    total_correct_chars += correct_in_quote
    total_typed_chars += len(typed)

    i = (i + 1) % len(quotes)
    user_input.delete(0, "end")
    set_quote_text(quotes[i])
    return "break"


def main_func(event=None):
    global i, total_correct_chars, total_typed_chars
    if not is_running:
        return

    current_quote = quotes[i]
    typed = user_input.get()

    colorize_quote(current_quote, typed)

    if typed == current_quote:
        total_correct_chars += len(current_quote)
        total_typed_chars += len(typed)
        i = (i + 1) % len(quotes)
        user_input.delete(0, "end")
        set_quote_text(quotes[i])


top_frame = ctk.CTkFrame(screen, corner_radius=12)
top_frame.grid(row=0, column=0, columnspan=3, padx=24, pady=24, sticky="ew")
top_frame.grid_columnconfigure(2, weight=1)

start_button = ctk.CTkButton(master=top_frame, text="Start", width=120, height=36, command=start_test)
start_button.grid(column=0, row=0, padx=(16, 10), pady=14)

reset_button = ctk.CTkButton(
    master=top_frame,
    text="Reset",
    width=120,
    height=36,
    fg_color="#374151",
    hover_color="#4b5563",
    command=reset_test,
)
reset_button.grid(column=1, row=0, padx=10, pady=14)

highest_score_label = ctk.CTkLabel(
    master=top_frame,
    text=f"Best WPM: {highest_score}",
    font=ctk.CTkFont(size=15, weight="bold"),
)
highest_score_label.grid(column=2, row=0, padx=(10, 20), pady=14, sticky="e")

screen.grid_rowconfigure(1, weight=1)

quotes_frame = ctk.CTkFrame(screen, corner_radius=12)
quotes_frame.grid(row=1, column=0, columnspan=3, padx=24, pady=24, sticky="nsew")
quotes_frame.grid_columnconfigure(0, weight=1)
quotes_frame.grid_rowconfigure(0, weight=1)

quotes_box = ctk.CTkTextbox(
    master=quotes_frame,
    font=ctk.CTkFont(size=20, weight="bold"),
    wrap="word",
    fg_color="transparent",
    border_width=0,
    activate_scrollbars=False,
)
quotes_box.grid(column=0, row=0, padx=20, pady=14, sticky="nsew")
quotes_box.tag_config("correct", foreground="#22c55e")
quotes_box.tag_config("wrong", foreground="#ef4444")
quotes_box.tag_config("pending", foreground="#d1d5db")
set_quote_text(quotes[i])

user_input = ctk.CTkEntry(
    master=screen,
    corner_radius=12,
    height=44,
    placeholder_text="Type as fast and accurately as you can...",
    font=ctk.CTkFont(size=20, weight="bold"),
    state="disabled",
)
user_input.grid(
    column=0,
    row=2,
    padx=24,
    pady=(0, 10),
    columnspan=3,
    sticky="ew",
)
user_input.bind("<KeyRelease>", main_func)
user_input.bind("<Return>", advance_quote)

timer_label = ctk.CTkLabel(
    master=screen,
    text=f"Time: {time_left}s",
    font=ctk.CTkFont(size=14, weight="bold"),
)
timer_label.grid(column=0, row=3, columnspan=3, padx=24, pady=(0, 18), sticky="e")

screen.mainloop()