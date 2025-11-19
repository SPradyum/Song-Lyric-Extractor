import requests
import json
import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
import pyperclip
import os

# ----------------------- Utility Functions -----------------------

def save_last_search(artist, song):
    data = {"artist": artist, "song": song}
    with open("last_search.json", "w") as f:
        json.dump(data, f)

def load_last_search():
    if os.path.exists("last_search.json"):
        with open("last_search.json", "r") as f:
            return json.load(f)
    return {"artist": "", "song": ""}

# ----------------------- Retry Logic ------------------------------

def fetch_with_retry(url, retries=3, timeout=12):
    """Fetches URL with retry logic to handle slow API or timeouts."""
    for attempt in range(retries):
        try:
            return requests.get(url, timeout=timeout)
        except requests.exceptions.Timeout:
            if attempt == retries - 1:
                raise
        except Exception:
            if attempt == retries - 1:
                raise
    return None

# ----------------------- Main Lyrics Extraction --------------------

def extract_lyrics():
    artist_name = artist_var.get().strip().title()
    song_name = song_var.get().strip()

    if not artist_name or not song_name:
        messagebox.showwarning("Missing Input", "Please enter both artist and song name.")
        return

    status_label.config(text="Searching...", fg="gold")
    root.update()

    # Primary API
    url_primary = f"https://api.lyrics.ovh/v1/{artist_name}/{song_name}"
    
    # Backup API (More reliable)
    url_backup = f"https://some-random-api.com/lyrics?title={song_name}"

    lyrics = None

    # ------- Try Primary API -------
    try:
        response = fetch_with_retry(url_primary)
        data = response.json()
        lyrics = data.get("lyrics", None)
    except:
        lyrics = None

    # ------- Try Backup API -------
    if not lyrics:
        try:
            response = fetch_with_retry(url_backup)
            data = response.json()
            lyrics = data.get("lyrics", None)
        except:
            lyrics = None

    # ------- Final Check -------
    if not lyrics:
        messagebox.showerror(
            "Lyrics Not Found",
            "Unable to retrieve lyrics from both servers.\nPlease try again later."
        )
        status_label.config(text="Failed ❌", fg="red")
        return

    # ------- Display Lyrics -------
    lyrics_box.config(state="normal")
    lyrics_box.delete(1.0, tk.END)
    lyrics_box.insert(tk.END, lyrics)
    lyrics_box.config(state="disabled")

    save_last_search(artist_name, song_name)

    status_label.config(text="Lyrics Loaded ✔", fg="lightgreen")


# ----------------------- Extra Features ----------------------------

def save_lyrics_file():
    lyrics = lyrics_box.get(1.0, tk.END).strip()
    if not lyrics:
        messagebox.showwarning("Empty", "No lyrics to save.")
        return

    file = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text Files", "*.txt")]
    )
    if file:
        with open(file, "w", encoding="utf-8") as f:
            f.write(lyrics)
        messagebox.showinfo("Saved", "Lyrics saved successfully!")

def copy_to_clipboard():
    lyrics = lyrics_box.get(1.0, tk.END).strip()
    if lyrics:
        pyperclip.copy(lyrics)
        messagebox.showinfo("Copied", "Lyrics copied to clipboard!")

def clear_all():
    artist_var.set("")
    song_var.set("")
    lyrics_box.config(state="normal")
    lyrics_box.delete(1.0, tk.END)
    lyrics_box.config(state="disabled")
    status_label.config(text="Ready", fg="white")

def toggle_theme():
    global dark_mode
    dark_mode = not dark_mode

    bg = "#1e1e1e" if dark_mode else "#ECF2FF"
    fg = "white" if dark_mode else "black"
    entry_bg = "#2b2b2b" if dark_mode else "white"

    root.config(bg=bg)
    top_frame.config(bg=bg)
    input_frame.config(bg=bg)
    lyrics_frame.config(bg=bg)

    labels = [title_label, artist_label, song_label]
    for lbl in labels:
        lbl.config(bg=bg, fg=fg)

    artist_entry.config(bg=entry_bg, fg=fg)
    song_entry.config(bg=entry_bg, fg=fg)
    lyrics_box.config(bg=entry_bg, fg=fg)
    
    theme_btn.config(text=("Light Mode" if dark_mode else "Dark Mode"))

# ----------------------- UI Setup ----------------------------------

root = tk.Tk()
root.title("Lyrics Finder - Enhanced Edition")
root.geometry("780x540")
root.resizable(False, False)

dark_mode = True

memory = load_last_search()

# Frames
top_frame = tk.Frame(root, bg="#1e1e1e")
top_frame.pack(fill="x", pady=10)

input_frame = tk.Frame(root, bg="#1e1e1e")
input_frame.pack(pady=5)

lyrics_frame = tk.Frame(root, bg="#1e1e1e")
lyrics_frame.pack(pady=10)

# Title
title_label = tk.Label(top_frame, text="🎶 Lyrics Finder", 
                       font=("Segoe UI", 20, "bold"), fg="white", bg="#1e1e1e")
title_label.pack()

# Artist Input
artist_label = tk.Label(input_frame, text="Artist:", font=("Segoe UI", 12), fg="white", bg="#1e1e1e")
artist_label.grid(row=0, column=0, padx=8, pady=5)

artist_var = tk.StringVar(value=memory["artist"])
artist_entry = tk.Entry(input_frame, textvariable=artist_var, font=("Segoe UI", 12), width=35)
artist_entry.grid(row=0, column=1, padx=8)

# Song Input
song_label = tk.Label(input_frame, text="Song:", font=("Segoe UI", 12), fg="white", bg="#1e1e1e")
song_label.grid(row=1, column=0, padx=8, pady=5)

song_var = tk.StringVar(value=memory["song"])
song_entry = tk.Entry(input_frame, textvariable=song_var, font=("Segoe UI", 12), width=35)
song_entry.grid(row=1, column=1, padx=8)

# Buttons Row
button_frame = tk.Frame(input_frame, bg="#1e1e1e")
button_frame.grid(row=2, column=0, columnspan=2, pady=10)

tk.Button(button_frame, text="Search Lyrics", width=15, command=extract_lyrics).grid(row=0, column=0, padx=6)
tk.Button(button_frame, text="Save", width=10, command=save_lyrics_file).grid(row=0, column=1, padx=6)
tk.Button(button_frame, text="Copy", width=10, command=copy_to_clipboard).grid(row=0, column=2, padx=6)
tk.Button(button_frame, text="Clear", width=10, command=clear_all).grid(row=0, column=3, padx=6)

theme_btn = tk.Button(button_frame, text="Light Mode", width=12, command=toggle_theme)
theme_btn.grid(row=0, column=4, padx=6)

# Lyrics Box
lyrics_box = ScrolledText(lyrics_frame, width=85, height=18, font=("Consolas", 11), state="disabled")
lyrics_box.pack()

# Status Bar
status_label = tk.Label(root, text="Ready", bg="#1e1e1e", fg="white",
                        font=("Segoe UI", 10), anchor="w")
status_label.pack(fill="x")

# Bind Enter Key
root.bind("<Return>", lambda event: extract_lyrics())

toggle_theme()
root.mainloop()
