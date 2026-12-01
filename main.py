import os
import sys
import json
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
import io
import pygetwindow as gw
import pyautogui

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

MEDIA_EXTENSIONS = (
    '.mp3', '.flac', '.wav', '.aac', '.ogg', '.opus', '.m4a', '.wma', '.alac', '.aiff', '.dsf', '.dff',
    '.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.ts', '.mpg', '.mpeg'
)

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

class AtomPlayerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Atom Player - FFplay GUI")
        self.geometry("950x680")
        self.minsize(850, 600)

        app_dir = get_app_dir()
        self.ffplay_path = os.path.join(app_dir, "ffplay.exe")
        self.ffprobe_path = os.path.join(app_dir, "ffprobe.exe")
        self.ffmpeg_path = os.path.join(app_dir, "ffmpeg.exe")

        if not os.path.exists(self.ffplay_path):
            self.ffplay_path = "ffplay"
        if not os.path.exists(self.ffprobe_path):
            self.ffprobe_path = "ffprobe"
        if not os.path.exists(self.ffmpeg_path):
            self.ffmpeg_path = "ffmpeg"

        self.playlist = []
        self.current_index = -1
        self.ffplay_process = None
        self.is_paused = False

        self.setup_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    def setup_ui(self):
        self.banner_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.banner_frame.pack(fill="x", padx=15, pady=(10, 5))

        banner_file = get_resource_path("banner.png")
        if os.path.exists(banner_file):
            try:
                pil_img = Image.open(banner_file)
                w, h = pil_img.size
                new_w = 900
                new_h = int(h * (new_w / w))
                if new_h > 120:
                    new_h = 120
                    new_w = int(w * (new_h / h))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))
                self.banner_label = ctk.CTkLabel(self.banner_frame, image=ctk_img, text="")
                self.banner_label.pack()
            except Exception:
                self.banner_label = ctk.CTkLabel(self.banner_frame, text="ATOM PLAYER", font=ctk.CTkFont(size=24, weight="bold"))
                self.banner_label.pack()
        else:
            self.banner_label = ctk.CTkLabel(self.banner_frame, text="ATOM PLAYER", font=ctk.CTkFont(size=24, weight="bold"))
            self.banner_label.pack()

        self.top_controls = ctk.CTkFrame(self)
        self.top_controls.pack(fill="x", padx=15, pady=5)

        self.btn_open_file = ctk.CTkButton(self.top_controls, text="Ucitaj Datoteku", command=self.load_file)
        self.btn_open_file.pack(side="left", padx=10, pady=8)

        self.btn_open_folder = ctk.CTkButton(self.top_controls, text="Ucitaj Folder", command=self.load_folder)
        self.btn_open_folder.pack(side="left", padx=5, pady=8)

        self.lbl_status = ctk.CTkLabel(self.top_controls, text="Spremno za reprodukciju", text_color="gray")
        self.lbl_status.pack(side="right", padx=15)

        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.pack(fill="both", expand=True, padx=15, pady=5)

        self.left_panel = ctk.CTkFrame(self.main_area, width=320)
        self.left_panel.pack(side="left", fill="both", expand=False, padx=(0, 10))
        self.left_panel.pack_propagate(False)

        ctk.CTkLabel(self.left_panel, text="Playlista", font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(8, 4))

        self.playlist_box = tk.Listbox(
            self.left_panel, bg="#2b2b2b", fg="white", selectbackground="#1f538d",
            borderwidth=0, highlightthickness=0, font=("Segoe UI", 10)
        )
        self.playlist_box.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.playlist_box.bind("<Double-Button-1>", self.on_playlist_double_click)

        self.right_panel = ctk.CTkFrame(self.main_area)
        self.right_panel.pack(side="right", fill="both", expand=True)

        self.info_top = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.info_top.pack(fill="x", padx=15, pady=15)

        self.art_frame = ctk.CTkFrame(self.info_top, width=180, height=180)
        self.art_frame.pack(side="left", padx=(0, 15))
        self.art_frame.pack_propagate(False)

        self.art_label = ctk.CTkLabel(self.art_frame, text="Nema slike", text_color="gray")
        self.art_label.pack(expand=True)
        self.tags_frame = ctk.CTkFrame(self.info_top, fg_color="transparent")
        self.tags_frame.pack(side="left", fill="both", expand=True)

        self.lbl_media_type = ctk.CTkLabel(
            self.tags_frame, text="TIP: -", font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#1f538d", corner_radius=6, padx=10, pady=2
        )
        self.lbl_media_type.pack(anchor="w", pady=(0, 8))

        self.lbl_title = ctk.CTkLabel(self.tags_frame, text="Naslov: -", font=ctk.CTkFont(size=15, weight="bold"), wraplength=350, justify="left")
        self.lbl_title.pack(anchor="w", pady=2)

        self.lbl_artist = ctk.CTkLabel(self.tags_frame, text="Izvodac: -", font=ctk.CTkFont(size=13), wraplength=350, justify="left")
        self.lbl_artist.pack(anchor="w", pady=2)

        self.lbl_album = ctk.CTkLabel(self.tags_frame, text="Album: -", font=ctk.CTkFont(size=13), wraplength=350, justify="left")
        self.lbl_album.pack(anchor="w", pady=2)

        self.lbl_duration = ctk.CTkLabel(self.tags_frame, text="Trajanje: -", font=ctk.CTkFont(size=13))
        self.lbl_duration.pack(anchor="w", pady=2)

        self.tech_frame = ctk.CTkFrame(self.right_panel)
        self.tech_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        ctk.CTkLabel(self.tech_frame, text="Tehnicki metapodaci (FFprobe)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=12, pady=(8, 5))

        self.lbl_container = ctk.CTkLabel(self.tech_frame, text="Kontejner: -", font=ctk.CTkFont(size=13))
        self.lbl_container.pack(anchor="w", padx=12, pady=2)

        self.lbl_video_info = ctk.CTkLabel(self.tech_frame, text="Video: -", font=ctk.CTkFont(size=13))
        self.lbl_video_info.pack(anchor="w", padx=12, pady=2)

        self.lbl_audio_codec = ctk.CTkLabel(self.tech_frame, text="Audio Codec & Bitrate: -", font=ctk.CTkFont(size=13))
        self.lbl_audio_codec.pack(anchor="w", padx=12, pady=2)

        self.lbl_audio_spec = ctk.CTkLabel(self.tech_frame, text="Kanali & Sample Rate: -", font=ctk.CTkFont(size=13))
        self.lbl_audio_spec.pack(anchor="w", padx=12, pady=2)

        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.pack(fill="x", padx=15, pady=(5, 15))

        btn_container = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        btn_container.pack(pady=10)

        self.btn_prev = ctk.CTkButton(btn_container, text="Prethodna", width=110, command=self.play_prev)
        self.btn_prev.pack(side="left", padx=5)

        self.btn_play = ctk.CTkButton(btn_container, text="Play", width=100, fg_color="#28a745", hover_color="#218838", command=self.play_current)
        self.btn_play.pack(side="left", padx=5)

        self.btn_pause = ctk.CTkButton(btn_container, text="Pause / Resume", width=130, command=self.toggle_pause)
        self.btn_pause.pack(side="left", padx=5)

        self.btn_stop = ctk.CTkButton(btn_container, text="Stop", width=100, fg_color="#dc3545", hover_color="#c82333", command=self.stop_playback)
        self.btn_stop.pack(side="left", padx=5)

        self.btn_next = ctk.CTkButton(btn_container, text="Sljedeca", width=110, command=self.play_next)
        self.btn_next.pack(side="left", padx=5)

    def load_file(self):
        file_path = filedialog.askopenfilename(
            title="Odaberi audio ili video datoteku",
            filetypes=[("Svi podrzani mediji", " ".join(f"*{ext}" for ext in MEDIA_EXTENSIONS)), ("Sve datoteke", "*.*")]
        )
        if file_path:
            self.playlist = [file_path]
            self.update_playlist_ui()
            self.current_index = 0
            self.playlist_box.selection_set(0)
            self.play_current()

    def load_folder(self):
        folder_path = filedialog.askdirectory(title="Odaberi folder s medijima")
        if folder_path:
            files = []
            for root, _, filenames in os.walk(folder_path):
                for f in sorted(filenames):
                    if f.lower().endswith(MEDIA_EXTENSIONS):
                        files.append(os.path.join(root, f))
            if not files:
                messagebox.showinfo("Atom Player", "U odabranom folderu nisu pronadene audio/video datoteke.")
                return
            self.playlist = files
            self.update_playlist_ui()
            self.current_index = 0
            self.playlist_box.selection_set(0)
            self.play_current()

    def update_playlist_ui(self):
        self.playlist_box.delete(0, tk.END)
        for idx, path in enumerate(self.playlist):
            self.playlist_box.insert(tk.END, f"{idx + 1}. {os.path.basename(path)}")

    def on_playlist_double_click(self, event):
        selection = self.playlist_box.curselection()
        if selection:
            self.current_index = selection[0]
            self.play_current()
    def stop_playback(self):
        if self.ffplay_process and self.ffplay_process.poll() is None:
            self.ffplay_process.terminate()
            try:
                self.ffplay_process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.ffplay_process.kill()
        self.ffplay_process = None
        self.is_paused = False
        self.lbl_status.configure(text="Zaustavljeno")

    def play_current(self):
        if not self.playlist or self.current_index < 0 or self.current_index >= len(self.playlist):
            return

        self.stop_playback()
        file_path = self.playlist[self.current_index]

        self.playlist_box.selection_clear(0, tk.END)
        self.playlist_box.selection_set(self.current_index)
        self.playlist_box.activate(self.current_index)
        self.playlist_box.see(self.current_index)

        threading.Thread(target=self.analyze_metadata, args=(file_path,), daemon=True).start()

        window_title = f"Atom Player - {os.path.basename(file_path)}"
        cmd = [
            self.ffplay_path,
            "-window_title", window_title,
            "-autoexit",
            file_path
        ]
        try:
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            self.ffplay_process = subprocess.Popen(cmd, creationflags=creationflags)
            self.is_paused = False
            self.lbl_status.configure(text=f"Reproducira: {os.path.basename(file_path)}")
        except FileNotFoundError:
            messagebox.showerror("Greska", "Nije pronaden ffplay.exe! Stavi ga u isti folder gdje je AtomPlayer.exe.")

    def toggle_pause(self):
        if self.ffplay_process and self.ffplay_process.poll() is None:
            try:
                windows = gw.getWindowsWithTitle("Atom Player - ")
                if windows:
                    win = windows[0]
                    win.activate()
                    pyautogui.press('p')
                    self.is_paused = not self.is_paused
                    self.lbl_status.configure(text="Pauzirano" if self.is_paused else "Reproducira")
            except Exception:
                pass

    def play_next(self):
        if self.playlist and self.current_index < len(self.playlist) - 1:
            self.current_index += 1
            self.play_current()

    def play_prev(self):
        if self.playlist and self.current_index > 0:
            self.current_index -= 1
            self.play_current()

    def analyze_metadata(self, file_path):
        cmd = [
            self.ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            file_path
        ]
        try:
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=creationflags)
            data = json.loads(result.stdout)
            self.after(0, lambda: self.update_metadata_ui(file_path, data))
        except Exception:
            self.after(0, lambda: self.lbl_status.configure(text="Greska pri citanju metapodataka"))

        self.extract_album_art(file_path)

    def extract_album_art(self, file_path):
        cmd = [
            self.ffmpeg_path,
            "-v", "quiet",
            "-i", file_path,
            "-an", "-vcodec", "png",
            "-frames:v", "1",
            "-f", "image2pipe", "-"
        ]
        try:
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=creationflags)
            if res.stdout:
                pil_img = Image.open(io.BytesIO(res.stdout))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(170, 170))
                self.after(0, lambda: self.art_label.configure(image=ctk_img, text=""))
                return
        except Exception:
            pass

        self.after(0, lambda: self.art_label.configure(image=None, text="Nema slike"))

    def update_metadata_ui(self, file_path, data):
        fmt = data.get("format", {})
        streams = data.get("streams", [])
        tags = fmt.get("tags", {})

        tags_lower = {k.lower(): v for k, v in tags.items()}
        title = tags_lower.get("title", os.path.basename(file_path))
        artist = tags_lower.get("artist", "Nepoznat izvodac")
        album = tags_lower.get("album", "Nepoznat album")

        duration_sec = float(fmt.get("duration", 0))
        mins, secs = divmod(int(duration_sec), 60)
        hours, mins = divmod(mins, 60)
        dur_str = f"{hours:02d}:{mins:02d}:{secs:02d}" if hours > 0 else f"{mins:02d}:{secs:02d}"

        container = fmt.get("format_name", "Nepoznato").upper()
        total_bitrate = fmt.get("bit_rate")
        total_br_str = f"{int(total_bitrate) // 1000} kbps" if total_bitrate else "N/A"

        video_stream = None
        audio_stream = None

        for s in streams:
            codec_type = s.get("codec_type")
            disposition = s.get("disposition", {})
            if codec_type == "video" and disposition.get("attached_pic", 0) == 0 and not video_stream:
                video_stream = s
            elif codec_type == "audio" and not audio_stream:
                audio_stream = s

        if video_stream:
            self.lbl_media_type.configure(text="VIDEO DATOTEKA", fg_color="#8a2be2")
            v_codec = video_stream.get("codec_name", "N/A").upper()
            w = video_stream.get("width", "?")
            h = video_stream.get("height", "?")
            v_br = video_stream.get("bit_rate")
            v_br_str = f"{int(v_br) // 1000} kbps" if v_br else total_br_str
            self.lbl_video_info.configure(text=f"Video: {v_codec} | {w}x{h} | Bitrate: {v_br_str}")
        else:
            self.lbl_media_type.configure(text="AUDIO DATOTEKA", fg_color="#1f538d")
            self.lbl_video_info.configure(text="Video: Nema (Samo zvuk)")

        if audio_stream:
            a_codec = audio_stream.get("codec_name", "N/A").upper()
            a_br = audio_stream.get("bit_rate")
            a_br_str = f"{int(a_br) // 1000} kbps" if a_br else total_br_str
            channels = audio_stream.get("channels", "?")
            ch_layout = audio_stream.get("channel_layout", "")
            sample_rate = audio_stream.get("sample_rate", "?")

            self.lbl_audio_codec.configure(text=f"Audio Codec: {a_codec} | Bitrate: {a_br_str}")
            self.lbl_audio_spec.configure(text=f"Kanali: {channels} ({ch_layout}) | Sample Rate: {sample_rate} Hz")
        else:
            self.lbl_audio_codec.configure(text="Audio Codec: Nema")
            self.lbl_audio_spec.configure(text="Kanali & Sample Rate: -")

        self.lbl_title.configure(text=f"Naslov: {title}")
        self.lbl_artist.configure(text=f"Izvodac: {artist}")
        self.lbl_album.configure(text=f"Album: {album}")
        self.lbl_duration.configure(text=f"Trajanje: {dur_str}")
        self.lbl_container.configure(text=f"Kontejner: {container} (Ukupni bitrate: {total_br_str})")

    def on_closing(self):
        self.stop_playback()
        self.destroy()

if __name__ == "__main__":
    app = AtomPlayerApp()
    app.mainloop()

