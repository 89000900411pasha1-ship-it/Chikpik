# app.py (Финальная версия)
import customtkinter
import threading
import sys
from core_logic import run_script

customtkinter.set_appearance_mode("dark")
customtkinter.set_default_color_theme("blue")

processed_count = 0
total_tasks = 0

class TextRedirector(object):
    def __init__(self, widget):
        self.widget = widget
    def write(self, str):
        if self.widget.winfo_exists():
            self.widget.insert("end", str)
            self.widget.see("end")
            self.widget.update_idletasks()
    def flush(self): pass

def update_progress_from_thread(event_type, data):
    app.after(0, _update_gui, event_type, data)

def _update_gui(event_type, data):
    global processed_count, total_tasks
    if event_type == "init":
        total_tasks = data
        processed_count = 0
    elif event_type == "increment":
        processed_count = data
    
    if total_tasks > 0:
        progress_bar.set(processed_count / total_tasks)
        progress_label.configure(text=f"Обработано: {processed_count} / {total_tasks}")
    else:
        progress_bar.set(0)
        progress_label.configure(text="Обработано: 0 / 0")

def reset_counter():
    log_textbox.delete("1.0", "end")
    print("--- Счетчик сброшен. Приложение готово. ---\n")
    _update_gui("init", 0)
    start_button.configure(state="normal", text="Запустить обработку")

def start_script_thread():
    start_button.configure(state="disabled", text="Обработка...")
    log_textbox.delete("1.0", "end")
    thread = threading.Thread(target=run_script_and_enable_button)
    thread.daemon = True
    thread.start()

def run_script_and_enable_button():
    try:
        run_script(progress_callback=update_progress_from_thread)
    finally:
        if app.winfo_exists():
            start_button.configure(state="normal", text="Запустить снова")

app = customtkinter.CTk()
app.title("Telegram Account Processor")
app.geometry("800x600")
app.grid_columnconfigure(0, weight=1); app.grid_rowconfigure(0, weight=1)

main_frame = customtkinter.CTkFrame(app)
main_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
main_frame.grid_columnconfigure(0, weight=1); main_frame.grid_rowconfigure(0, weight=1)

log_textbox = customtkinter.CTkTextbox(main_frame, wrap="word", font=("Courier New", 12))
log_textbox.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

progress_frame = customtkinter.CTkFrame(main_frame, fg_color="transparent")
progress_frame.grid(row=1, column=0, columnspan=2, padx=5, pady=(5, 0), sticky="ew")
progress_frame.grid_columnconfigure(0, weight=1)

progress_label = customtkinter.CTkLabel(progress_frame, text="Обработано: 0 / 0", font=("Arial", 12))
progress_label.grid(row=0, column=0, padx=(5,0), sticky="w")
progress_bar = customtkinter.CTkProgressBar(progress_frame); progress_bar.set(0)
progress_bar.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 5))

button_frame = customtkinter.CTkFrame(main_frame, fg_color="transparent")
button_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=(0, 10), sticky="ew")
button_frame.grid_columnconfigure(0, weight=3); button_frame.grid_columnconfigure(1, weight=1)

start_button = customtkinter.CTkButton(button_frame, text="Запустить обработку", command=start_script_thread, font=("Arial", 14, "bold"), height=40)
start_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))

reset_button = customtkinter.CTkButton(button_frame, text="Сброс", command=reset_counter, fg_color="#D32F2F", hover_color="#B71C1C", height=40)
reset_button.grid(row=0, column=1, sticky="ew", padx=(5, 0))

sys.stdout = TextRedirector(log_textbox)
sys.stderr = TextRedirector(log_textbox)
reset_counter()
app.mainloop()