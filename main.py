import os
import sys
import re
import time
import json
import shutil
import tempfile
import ctypes
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from PIL import Image
import io
import mutagen

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

AUDIO_EXTENSIONS = (
    '.mp3', '.flac', '.wav', '.aac', '.ogg', '.opus',
    '.m4a', '.wma', '.alac', '.aiff', '.dsf', '.dff', '.ape'
)

LAVFI_SAFE_EXTENSIONS = (
    '.mp3', '.flac', '.wav', '.aac', '.ogg', '.opus', '.aiff', '.dsf'
)

VIDEO_EXTENSIONS = (
    '.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv',
    '.webm', '.m4v', '.ts', '.mpg', '.mpeg'
)

MEDIA_EXTENSIONS = AUDIO_EXTENSIONS + VIDEO_EXTENSIONS
TRANSLATIONS = {
    "HR": {
        "open_file": "Datoteka", "open_folder": "Folder", "save_txt": "Spremi TXT",
        "no_file": "Nema aktivne datoteke za spremanje!", "ready": "Spremno",
        "no_art": "Nema slike", "audio_file": "AUDIO", "video_file": "VIDEO",
        "title": "Naslov", "artist": "Izvodac", "album": "Album",
        "duration": "Trajanje", "container": "Kontejner", "video": "Video",
        "no_video": "Samo zvuk", "audio_codec": "Audio", "channels": "Kanali",
        "sample_rate": "Hz", "prev": "Preth", "rew": "-10s", "play": "Play",
        "pause": "Pause", "stop": "Stop", "fwd": "+10s", "next": "Sljed",
        "mute": "Mute", "playing": "Svira", "paused": "Pauza",
        "stopped": "Stop", "unknown_artist": "Nepoznat izvodac", "unknown_album": "Nepoznat album"
    },
    "EN": {
        "open_file": "File", "open_folder": "Folder", "save_txt": "Save TXT",
        "no_file": "No active file to save!", "ready": "Ready",
        "no_art": "No Art", "audio_file": "AUDIO", "video_file": "VIDEO",
        "title": "Title", "artist": "Artist", "album": "Album",
        "duration": "Duration", "container": "Container", "video": "Video",
        "no_video": "Audio only", "audio_codec": "Audio", "channels": "Ch",
        "sample_rate": "Hz", "prev": "Prev", "rew": "-10s", "play": "Play",
        "pause": "Pause", "stop": "Stop", "fwd": "+10s", "next": "Next",
        "mute": "Mute", "playing": "Playing", "paused": "Paused",
        "stopped": "Stopped", "unknown_artist": "Unknown Artist", "unknown_album": "Unknown Album"
    },
    "SL": {
        "open_file": "Datoteka", "open_folder": "Mapa", "save_txt": "Shrani TXT",
        "no_file": "Ni aktivne datoteke za shranjevanje!", "ready": "Pripravljeno",
        "no_art": "Ni slike", "audio_file": "AVDIO", "video_file": "VIDEO",
        "title": "Naslov", "artist": "Izvajalec", "album": "Album",
        "duration": "Trajanje", "container": "Vsebnik", "video": "Video",
        "no_video": "Samo zvok", "audio_codec": "Avdio", "channels": "Kanali",
        "sample_rate": "Hz", "prev": "Prejs", "rew": "-10s", "play": "Play",
        "pause": "Premor", "stop": "Stop", "fwd": "+10s", "next": "Nasl",
        "mute": "Nemo", "playing": "Predvaja", "paused": "Premor",
        "stopped": "Ustavljeno", "unknown_artist": "Neznan izvajalec", "unknown_album": "Neznan album"
    }
    ,
    "IT": {
        "open_file": "File", "open_folder": "Cartella", "save_txt": "Salva TXT",
        "no_file": "Nessun file attivo da salvare!", "ready": "Pronto",
        "no_art": "No Cover", "audio_file": "AUDIO", "video_file": "VIDEO",
        "title": "Titolo", "artist": "Artista", "album": "Album",
        "duration": "Durata", "container": "Contenitore", "video": "Video",
        "no_video": "Solo audio", "audio_codec": "Audio", "channels": "Canali",
        "sample_rate": "Hz", "prev": "Prec", "rew": "-10s", "play": "Play",
        "pause": "Pausa", "stop": "Stop", "fwd": "+10s", "next": "Succ",
        "mute": "Muto", "playing": "In corso", "paused": "Pausa",
        "stopped": "Fermato", "unknown_artist": "Artista sconosciuto", "unknown_album": "Album sconosciuto"
    },
    "DE": {
        "open_file": "Datei", "open_folder": "Ordner", "save_txt": "TXT Speichern",
        "no_file": "Keine aktive Datei zum Speichern!", "ready": "Bereit",
        "no_art": "Kein Bild", "audio_file": "AUDIO", "video_file": "VIDEO",
        "title": "Titel", "artist": "Kunstler", "album": "Album",
        "duration": "Dauer", "container": "Container", "video": "Video",
        "no_video": "Nur Audio", "audio_codec": "Audio", "channels": "Kanale",
        "sample_rate": "Hz", "prev": "Zuruck", "rew": "-10s", "play": "Play",
        "pause": "Pause", "stop": "Stopp", "fwd": "+10s", "next": "Weiter",
        "mute": "Stumm", "playing": "Lauft", "paused": "Pause",
        "stopped": "Gestoppt", "unknown_artist": "Unbekannter Kunstler", "unknown_album": "Unbekanntes Album"
    },
    "PL": {
        "open_file": "Plik", "open_folder": "Folder", "save_txt": "Zapisz TXT",
        "no_file": "Brak aktywnego pliku do zapisania!", "ready": "Gotowy",
        "no_art": "Brak", "audio_file": "AUDIO", "video_file": "WIDEO",
        "title": "Tytul", "artist": "Wykonawca", "album": "Album",
        "duration": "Czas", "container": "Kontener", "video": "Wideo",
        "no_video": "Tylko dzwiek", "audio_codec": "Audio", "channels": "Kanaly",
        "sample_rate": "Hz", "prev": "Poprz", "rew": "-10s", "play": "Play",
        "pause": "Pauza", "stop": "Stop", "fwd": "+10s", "next": "Nast",
        "mute": "Wycisz", "playing": "Gra", "paused": "Pauza",
        "stopped": "Stop", "unknown_artist": "Nieznany wykonawca", "unknown_album": "Nieznany album"
    }
}
def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(get_app_dir(), relative_path)

def escape_lavfi_path(path):
    p = path.replace("\\", "/")
    for ch in [":", "'", "[", "]", ",", ";", "(", ")"]:
        p = p.replace(ch, f"\\{ch}")
    return p

def format_time_str(seconds_val):
    total_sec = max(0, int(float(seconds_val)))
    mins, secs = divmod(total_sec, 60)
    hours, mins = divmod(mins, 60)
    if hours > 0:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"

def send_key_to_window_title(title_text, vk_code, return_hwnd=None):
    if os.name != 'nt':
        return False
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    hwnd = user32.FindWindowW(None, title_text)
    if not hwnd:
        return False

    fg_hwnd = user32.GetForegroundWindow()
    fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None)
    target_tid = user32.GetWindowThreadProcessId(hwnd, None)
    cur_tid = kernel32.GetCurrentThreadId()

    if fg_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, fg_tid, True)
    if target_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, target_tid, True)

    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.06)

    scan = user32.MapVirtualKeyW(vk_code, 0)
    ext_flag = 1 if vk_code in (0x25, 0x26, 0x27, 0x28) else 0
    user32.keybd_event(vk_code, scan, ext_flag, 0)
    time.sleep(0.04)
    user32.keybd_event(vk_code, scan, ext_flag | 2, 0)
    time.sleep(0.05)

    if return_hwnd:
        user32.SetForegroundWindow(return_hwnd)

    if fg_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, fg_tid, False)
    if target_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, target_tid, False)
    return True
class CTkDnD(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class AtomPlayerApp(CTkDnD):
    def __init__(self):
        super().__init__()

        self.lang = "HR"
        self.title("Atom Player")
        self.geometry("690x445")
        self.minsize(650, 425)

        app_dir = get_app_dir()
        local_ffplay = os.path.join(app_dir, "ffplay.exe")
        local_ffprobe = os.path.join(app_dir, "ffprobe.exe")

        self.ffplay_path = local_ffplay if os.path.exists(local_ffplay) else "ffplay"
        self.ffprobe_path = local_ffprobe if os.path.exists(local_ffprobe) else "ffprobe"

        self.temp_icon_path = None
        src_icon = get_resource_path("icon.png")
        if os.path.exists(src_icon):
            try:
                dst = os.path.join(tempfile.gettempdir(), "atom_player_icon.png")
                shutil.copy2(src_icon, dst)
                self.temp_icon_path = dst
            except Exception:
                self.temp_icon_path = src_icon

        self.playlist = []
        self.current_index = -1
        self.ffplay_process = None
        self.ffplay_win_title = f"AtomFFplay_{os.getpid()}"
        self.user_stopped = False
        self.is_paused = False
        self.last_metadata = None
        self.last_file_path = None
        self.current_state = "ready"
        self.used_lavfi = False
        self.play_start_time = 0
        self.total_duration = 0.0
        self.current_pos = 0.0
        self.seek_offset = 0.0
        self.left_panel_width = 195

        self.setup_ui()
        self.setup_shortcuts()
        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.on_drop)

        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.after(500, self.check_playback_status)

    def setup_shortcuts(self):
        self.bind("<space>", lambda e: self.toggle_pause())
        self.bind("<Left>", lambda e: self.send_ffplay_vk(0x25))
        self.bind("<Right>", lambda e: self.send_ffplay_vk(0x27))
        self.bind("<m>", lambda e: self.send_ffplay_vk(0x4D))
        self.bind("<M>", lambda e: self.send_ffplay_vk(0x4D))
        self.bind("<s>", lambda e: self.stop_playback())
        self.bind("<S>", lambda e: self.stop_playback())
        self.bind("<Prior>", lambda e: self.play_prev())
        self.bind("<Next>", lambda e: self.play_next())

    def t(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def on_drop(self, event):
        try:
            raw_paths = self.tk.splitlist(event.data)
            files = []
            for p in raw_paths:
                if os.path.isdir(p):
                    for r, _, fs in os.walk(p):
                        for f in sorted(fs):
                            if f.lower().endswith(MEDIA_EXTENSIONS):
                                files.append(os.path.join(r, f))
                elif os.path.isfile(p) and p.lower().endswith(MEDIA_EXTENSIONS):
                    files.append(p)
            if files:
                self.playlist = files
                self.update_playlist_ui()
                self.current_index = 0
                self.play_current()
        except Exception:
            pass
    def setup_ui(self):
        self.banner_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.banner_frame.pack(fill="x", padx=8, pady=(6, 2))

        banner_file = get_resource_path("banner.png")
        if os.path.exists(banner_file):
            try:
                pil_img = Image.open(banner_file)
                w, h = pil_img.size
                new_w = 630
                new_h = int(h * (new_w / w))
                if new_h > 85:
                    new_h = 85
                    new_w = int(w * (new_h / h))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))
                self.banner_label = ctk.CTkLabel(self.banner_frame, image=ctk_img, text="")
                self.banner_label.pack()
            except Exception:
                self.banner_label = ctk.CTkLabel(self.banner_frame, text="ATOM PLAYER", font=ctk.CTkFont(size=18, weight="bold"))
                self.banner_label.pack()
        else:
            self.banner_label = ctk.CTkLabel(self.banner_frame, text="ATOM PLAYER", font=ctk.CTkFont(size=18, weight="bold"))
            self.banner_label.pack()

        self.top_controls = ctk.CTkFrame(self, height=34)
        self.top_controls.pack(fill="x", padx=8, pady=2)

        self.btn_open_file = ctk.CTkButton(self.top_controls, text=f"📄 {self.t('open_file')}", width=88, height=26, font=ctk.CTkFont(size=11), command=self.load_file)
        self.btn_open_file.pack(side="left", padx=(6, 3), pady=4)

        self.btn_open_folder = ctk.CTkButton(self.top_controls, text=f"📁 {self.t('open_folder')}", width=88, height=26, font=ctk.CTkFont(size=11), command=self.load_folder)
        self.btn_open_folder.pack(side="left", padx=3, pady=4)

        self.btn_save_txt = ctk.CTkButton(
            self.top_controls, text=f"💾 {self.t('save_txt')}", width=96, height=26,
            font=ctk.CTkFont(size=11), fg_color="#2b5b84", hover_color="#1f4463", command=self.save_info_txt
        )
        self.btn_save_txt.pack(side="left", padx=3, pady=4)

        self.lang_menu = ctk.CTkOptionMenu(
            self.top_controls, values=["HR", "EN", "SL", "IT", "DE", "PL"],
            width=62, height=26, font=ctk.CTkFont(size=11), command=self.change_language
        )
        self.lang_menu.set("HR")
        self.lang_menu.pack(side="right", padx=(3, 6), pady=4)

        self.lbl_status = ctk.CTkLabel(self.top_controls, text=self.t("ready"), text_color="#a0a0a0", font=ctk.CTkFont(size=11))
        self.lbl_status.pack(side="right", padx=6)

        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.pack(fill="both", expand=True, padx=8, pady=2)

        self.left_panel = ctk.CTkFrame(self.main_area, width=self.left_panel_width)
        self.left_panel.pack(side="left", fill="both", expand=False)
        self.left_panel.pack_propagate(False)

        self.playlist_box = tk.Listbox(
            self.left_panel, bg="#222222", fg="#e0e0e0", selectbackground="#1f538d",
            borderwidth=0, highlightthickness=0, font=("Segoe UI", 8)
        )
        self.playlist_box.pack(fill="both", expand=True, padx=4, pady=4)
        self.playlist_box.bind("<Double-Button-1>", self.on_playlist_double_click)

        self.splitter = tk.Frame(self.main_area, width=6, bg="#2b2b2b", cursor="sb_h_double_arrow")
        self.splitter.pack(side="left", fill="y", padx=1)
        self.splitter.bind("<B1-Motion>", self.on_splitter_drag)
        self.right_panel = ctk.CTkFrame(self.main_area)
        self.right_panel.pack(side="right", fill="both", expand=True)

        self.info_top = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.info_top.pack(fill="x", padx=8, pady=(6, 2))

        self.art_frame = ctk.CTkFrame(self.info_top, width=92, height=92)
        self.art_frame.pack(side="left", padx=(0, 8))
        self.art_frame.pack_propagate(False)

        self.art_label = ctk.CTkLabel(self.art_frame, text=self.t("no_art"), text_color="gray", font=ctk.CTkFont(size=10))
        self.art_label.pack(expand=True)

        self.tags_frame = ctk.CTkFrame(self.info_top, fg_color="transparent")
        self.tags_frame.pack(side="left", fill="both", expand=True)

        self.lbl_media_type = ctk.CTkLabel(
            self.tags_frame, text="TIP: -", font=ctk.CTkFont(size=10, weight="bold"),
            fg_color="#1f538d", corner_radius=4, padx=6, pady=0
        )
        self.lbl_media_type.pack(anchor="w", pady=(0, 2))

        self.lbl_title = ctk.CTkLabel(self.tags_frame, text=f"{self.t('title')}: -", font=ctk.CTkFont(size=12, weight="bold"), wraplength=330, justify="left")
        self.lbl_title.pack(anchor="w", pady=0)

        self.lbl_artist = ctk.CTkLabel(self.tags_frame, text=f"{self.t('artist')}: -", font=ctk.CTkFont(size=11), wraplength=330, justify="left")
        self.lbl_artist.pack(anchor="w", pady=0)

        self.lbl_album_dur = ctk.CTkLabel(self.tags_frame, text=f"{self.t('album')}: - | {self.t('duration')}: -", font=ctk.CTkFont(size=11), wraplength=330, justify="left")
        self.lbl_album_dur.pack(anchor="w", pady=0)

        self.tech_frame = ctk.CTkFrame(self.right_panel)
        self.tech_frame.pack(fill="both", expand=True, padx=8, pady=(2, 6))

        self.lbl_container = ctk.CTkLabel(self.tech_frame, text=f"{self.t('container')}: -", font=ctk.CTkFont(size=11))
        self.lbl_container.pack(anchor="w", padx=8, pady=(4, 0))

        self.lbl_video_info = ctk.CTkLabel(self.tech_frame, text=f"{self.t('video')}: -", font=ctk.CTkFont(size=11))
        self.lbl_video_info.pack(anchor="w", padx=8, pady=0)

        self.lbl_audio_info = ctk.CTkLabel(self.tech_frame, text=f"{self.t('audio_codec')}: -", font=ctk.CTkFont(size=11))
        self.lbl_audio_info.pack(anchor="w", padx=8, pady=(0, 4))

        self.time_frame = ctk.CTkFrame(self, height=28)
        self.time_frame.pack(fill="x", padx=8, pady=(2, 2))

        self.lbl_time_cur = ctk.CTkLabel(self.time_frame, text="00:00", width=54, font=ctk.CTkFont(size=11, weight="bold"))
        self.lbl_time_cur.pack(side="left", padx=(8, 4), pady=2)

        self.progress_bar = ctk.CTkProgressBar(self.time_frame, height=12, cursor="hand2")
        self.progress_bar.set(0)
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=4, pady=4)
        self.progress_bar.bind("<Button-1>", self.on_progress_click)

        self.lbl_time_tot = ctk.CTkLabel(self.time_frame, text="00:00", width=54, font=ctk.CTkFont(size=11, weight="bold"))
        self.lbl_time_tot.pack(side="right", padx=(4, 8), pady=2)

        self.controls_frame = ctk.CTkFrame(self, height=46)
        self.controls_frame.pack(fill="x", padx=8, pady=(2, 8))

        btn_box = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        btn_box.pack(pady=6)

        self.btn_prev = ctk.CTkButton(btn_box, text=f"⏮ {self.t('prev')}", width=72, height=32, font=ctk.CTkFont(size=12, weight="bold"), command=self.play_prev)
        self.btn_prev.pack(side="left", padx=2)

        self.btn_rew = ctk.CTkButton(btn_box, text=f"⏪ {self.t('rew')}", width=66, height=32, font=ctk.CTkFont(size=12), fg_color="#3a3a3a", hover_color="#4a4a4a", command=lambda: self.send_ffplay_vk(0x25))
        self.btn_rew.pack(side="left", padx=2)

        self.btn_play = ctk.CTkButton(btn_box, text=f"▶ {self.t('play')}", width=74, height=32, font=ctk.CTkFont(size=12, weight="bold"), fg_color="#28a745", hover_color="#218838", command=self.play_current)
        self.btn_play.pack(side="left", padx=2)

        self.btn_pause = ctk.CTkButton(btn_box, text=f"⏸ {self.t('pause')}", width=76, height=32, font=ctk.CTkFont(size=12, weight="bold"), command=self.toggle_pause)
        self.btn_pause.pack(side="left", padx=2)

        self.btn_stop = ctk.CTkButton(btn_box, text=f"⏹ {self.t('stop')}", width=72, height=32, font=ctk.CTkFont(size=12, weight="bold"), fg_color="#dc3545", hover_color="#c82333", command=self.stop_playback)
        self.btn_stop.pack(side="left", padx=2)

        self.btn_fwd = ctk.CTkButton(btn_box, text=f"⏩ {self.t('fwd')}", width=66, height=32, font=ctk.CTkFont(size=12), fg_color="#3a3a3a", hover_color="#4a4a4a", command=lambda: self.send_ffplay_vk(0x27))
        self.btn_fwd.pack(side="left", padx=2)

        self.btn_next = ctk.CTkButton(btn_box, text=f"⏭ {self.t('next')}", width=72, height=32, font=ctk.CTkFont(size=12, weight="bold"), command=self.play_next)
        self.btn_next.pack(side="left", padx=2)

        self.btn_mute = ctk.CTkButton(btn_box, text=f"🔇 {self.t('mute')}", width=72, height=32, font=ctk.CTkFont(size=12), fg_color="#555555", hover_color="#666666", command=lambda: self.send_ffplay_vk(0x4D))
        self.btn_mute.pack(side="left", padx=(6, 2))
    def on_splitter_drag(self, event):
        new_w = self.winfo_pointerx() - self.main_area.winfo_rootx()
        max_w = max(260, self.main_area.winfo_width() - 280)
        new_w = max(130, min(max_w, new_w))
        self.left_panel_width = new_w
        self.left_panel.configure(width=new_w)
        wrap_w = max(180, self.main_area.winfo_width() - new_w - 135)
        self.lbl_title.configure(wraplength=wrap_w)
        self.lbl_artist.configure(wraplength=wrap_w)
        self.lbl_album_dur.configure(wraplength=wrap_w)

    def save_info_txt(self):
        if not self.last_file_path:
            messagebox.showinfo("Atom Player", self.t("no_file"))
            return
        base_name = os.path.splitext(os.path.basename(self.last_file_path))[0]
        save_path = filedialog.asksaveasfilename(
            title=self.t("save_txt"),
            defaultextension=".txt",
            initialfile=f"{base_name}_info.txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")]
        )
        if not save_path:
            return
        lines = [
            "========================================",
            "ATOM PLAYER - MEDIA INFO",
            "========================================",
            f"File: {self.last_file_path}",
            f"Type: {self.lbl_media_type.cget('text')}",
            self.lbl_title.cget("text"),
            self.lbl_artist.cget("text"),
            self.lbl_album_dur.cget("text"),
            "----------------------------------------",
            self.lbl_container.cget("text"),
            self.lbl_video_info.cget("text"),
            self.lbl_audio_info.cget("text"),
            "========================================"
        ]
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def change_language(self, new_lang):
        self.lang = new_lang
        self.btn_open_file.configure(text=f"📄 {self.t('open_file')}")
        self.btn_open_folder.configure(text=f"📁 {self.t('open_folder')}")
        self.btn_save_txt.configure(text=f"💾 {self.t('save_txt')}")
        self.btn_prev.configure(text=f"⏮ {self.t('prev')}")
        self.btn_rew.configure(text=f"⏪ {self.t('rew')}")
        self.btn_play.configure(text=f"▶ {self.t('play')}")
        self.btn_pause.configure(text=f"⏸ {self.t('pause')}")
        self.btn_stop.configure(text=f"⏹ {self.t('stop')}")
        self.btn_fwd.configure(text=f"⏩ {self.t('fwd')}")
        self.btn_next.configure(text=f"⏭ {self.t('next')}")
        self.btn_mute.configure(text=f"🔇 {self.t('mute')}")
        if self.art_label.cget("image") is None:
            self.art_label.configure(text=self.t("no_art"))
        if self.last_metadata and self.last_file_path:
            self.update_metadata_ui(self.last_file_path, self.last_metadata)
        else:
            self.lbl_title.configure(text=f"{self.t('title')}: -")
            self.lbl_artist.configure(text=f"{self.t('artist')}: -")
            self.lbl_album_dur.configure(text=f"{self.t('album')}: - | {self.t('duration')}: -")
            self.lbl_container.configure(text=f"{self.t('container')}: -")
            self.lbl_video_info.configure(text=f"{self.t('video')}: -")
            self.lbl_audio_info.configure(text=f"{self.t('audio_codec')}: -")
            self.lbl_status.configure(text=self.t(self.current_state))
    def load_file(self):
        fp = filedialog.askopenfilename(title=self.t("open_file"), filetypes=[("Media", " ".join(f"*{e}" for e in MEDIA_EXTENSIONS)), ("All", "*.*")])
        if fp:
            self.playlist = [fp]
            self.update_playlist_ui()
            self.current_index = 0
            self.play_current()

    def load_folder(self):
        dp = filedialog.askdirectory(title=self.t("open_folder"))
        if dp:
            files = [os.path.join(r, f) for r, _, fs in os.walk(dp) for f in sorted(fs) if f.lower().endswith(MEDIA_EXTENSIONS)]
            if files:
                self.playlist = files
                self.update_playlist_ui()
                self.current_index = 0
                self.play_current()

    def update_playlist_ui(self):
        self.playlist_box.delete(0, tk.END)
        for i, p in enumerate(self.playlist):
            self.playlist_box.insert(tk.END, f"{i + 1}. {os.path.basename(p)}")

    def on_playlist_double_click(self, event):
        sel = self.playlist_box.curselection()
        if sel:
            self.current_index = int(next(iter(sel)))
            self.play_current()

    def on_progress_click(self, event):
        if self.total_duration <= 0 or not self.playlist or self.current_index < 0:
            return
        bar_width = self.progress_bar.winfo_width()
        if bar_width <= 0:
            return
        ratio = min(1.0, max(0.0, event.x / bar_width))
        target_sec = ratio * self.total_duration
        self.update_time_display(target_sec)
        self.play_current(seek_sec=target_sec)

    def has_embedded_art(self, fp):
        try:
            audio = mutagen.File(fp)
            if audio is not None:
                if hasattr(audio, "pictures") and audio.pictures:
                    data = next(iter(audio.pictures)).data
                    if data and len(data) > 100:
                        return data
                if hasattr(audio, "tags") and audio.tags:
                    for key in audio.tags.keys():
                        if str(key).startswith("APIC") or str(key) == "covr":
                            val = audio.tags.get(key)
                            data = None
                            if hasattr(val, "data"):
                                data = val.data
                            elif isinstance(val, list) and val:
                                data = bytes(next(iter(val)))
                            if data and len(data) > 100:
                                return data
        except Exception:
            pass
        return None

    def reset_time_ui(self):
        self.current_pos = 0.0
        self.seek_offset = 0.0
        self.lbl_time_cur.configure(text="00:00")
        self.progress_bar.set(0)
        if self.total_duration <= 0:
            self.lbl_time_tot.configure(text="00:00")

    def stop_playback(self, manual=True):
        if manual:
            self.user_stopped = True
        if self.ffplay_process and self.ffplay_process.poll() is None:
            self.ffplay_process.terminate()
            try:
                self.ffplay_process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.ffplay_process.kill()
        self.ffplay_process = None
        self.is_paused = False
        if manual:
            self.reset_time_ui()
            self.current_state = "stopped"
            self.lbl_status.configure(text=self.t("stopped"))

    def read_ffplay_progress(self, proc):
        buf = ""
        time_re = re.compile(r"^\s*(\d+\.\d+)\s+(?:A-V|M-A|M-V):")
        try:
            while proc and proc.poll() is None:
                ch = proc.stderr.read(1)
                if not ch:
                    break
                if ch in ("\r", "\n"):
                    m = time_re.search(buf)
                    if m:
                        raw_pos = float(m.group(1))
                        pos = (self.seek_offset + raw_pos) if self.used_lavfi else raw_pos
                        self.current_pos = pos
                        self.after(0, lambda p=pos: self.update_time_display(p))
                    buf = ""
                else:
                    buf += ch
        except Exception:
            pass

    def update_time_display(self, pos):
        self.lbl_time_cur.configure(text=format_time_str(pos))
        if self.total_duration > 0:
            ratio = min(1.0, max(0.0, pos / self.total_duration))
            self.progress_bar.set(ratio)
    def play_current(self, force_direct=False, seek_sec=0.0):
        if not self.playlist or self.current_index < 0 or self.current_index >= len(self.playlist):
            return
        self.stop_playback(manual=False)
        self.user_stopped = False
        self.seek_offset = seek_sec
        if not force_direct and seek_sec == 0.0:
            self.total_duration = 0.0
            self.reset_time_ui()

        fp = self.playlist[self.current_index]
        self.playlist_box.selection_clear(0, tk.END)
        self.playlist_box.selection_set(self.current_index)
        self.playlist_box.see(self.current_index)

        art_data = self.has_embedded_art(fp)
        if not force_direct and seek_sec == 0.0:
            threading.Thread(target=self.analyze_metadata, args=(fp, art_data), daemon=True).start()

        is_lavfi_ok = fp.lower().endswith(LAVFI_SAFE_EXTENSIONS)
        self.used_lavfi = False

        if not force_direct and is_lavfi_ok and not art_data and self.temp_icon_path and os.path.exists(self.temp_icon_path):
            esc_fp = escape_lavfi_path(fp)
            esc_ic = escape_lavfi_path(self.temp_icon_path)
            seek_opt = f":seek_point={seek_sec:.2f}" if seek_sec > 0 else ""
            graph = f"movie='{esc_ic}':loop=0,setpts=N/(25*TB),scale=460:460[out0];amovie='{esc_fp}'{seek_opt}[out1]"
            cmd = [self.ffplay_path, "-stats", "-window_title", self.ffplay_win_title, "-autoexit", "-f", "lavfi", "-i", graph]
            self.used_lavfi = True
        else:
            cmd = [self.ffplay_path, "-stats", "-window_title", self.ffplay_win_title, "-autoexit"]
            if seek_sec > 0:
                cmd.extend(["-ss", f"{seek_sec:.2f}"])
            cmd.append(fp)

        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            self.play_start_time = time.time()
            self.ffplay_process = subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True, errors="replace", creationflags=flags)
            threading.Thread(target=self.read_ffplay_progress, args=(self.ffplay_process,), daemon=True).start()
            self.is_paused = False
            self.current_state = "playing"
            self.lbl_status.configure(text=f"{self.t('playing')}: {os.path.basename(fp)[:26]}")
        except FileNotFoundError:
            messagebox.showerror("Error", "ffplay.exe not found!")

    def check_playback_status(self):
        if self.ffplay_process is not None:
            ret = self.ffplay_process.poll()
            if ret is not None:
                self.ffplay_process = None
                elapsed = time.time() - self.play_start_time
                if not self.user_stopped and self.used_lavfi and (ret != 0 or elapsed < 1.2):
                    self.play_current(force_direct=True, seek_sec=self.seek_offset)
                elif not self.user_stopped and ret == 0:
                    if self.current_index < len(self.playlist) - 1:
                        self.current_index += 1
                        self.play_current()
                    else:
                        self.reset_time_ui()
                        self.current_state = "stopped"
                        self.lbl_status.configure(text=self.t("stopped"))
                else:
                    self.reset_time_ui()
                    self.current_state = "stopped"
                    self.lbl_status.configure(text=self.t("stopped"))
        self.after(500, self.check_playback_status)

    def send_ffplay_vk(self, vk_code):
        if self.ffplay_process and self.ffplay_process.poll() is None:
            my_hwnd = ctypes.windll.user32.GetParent(self.winfo_id()) if os.name == 'nt' else None
            return send_key_to_window_title(self.ffplay_win_title, vk_code, my_hwnd)
        return False

    def toggle_pause(self):
        if self.send_ffplay_vk(0x20):
            self.is_paused = not self.is_paused
            self.current_state = "paused" if self.is_paused else "playing"
            self.lbl_status.configure(text=self.t(self.current_state))

    def play_next(self):
        if self.playlist and self.current_index < len(self.playlist) - 1:
            self.current_index += 1
            self.play_current()

    def play_prev(self):
        if self.playlist and self.current_index > 0:
            self.current_index -= 1
            self.play_current()

    def analyze_metadata(self, fp, art_data):
        cmd = [self.ffprobe_path, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", fp]
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=flags)
            data = json.loads(res.stdout)
            self.last_metadata = data
            self.last_file_path = fp
            self.after(0, lambda: self.update_metadata_ui(fp, data))
        except Exception:
            pass

        if art_data:
            try:
                pil_img = Image.open(io.BytesIO(art_data))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(86, 86))
                self.after(0, lambda: self.art_label.configure(image=ctk_img, text=""))
                return
            except Exception:
                pass
        self.after(0, lambda: self.art_label.configure(image=None, text=self.t("no_art")))

    def update_metadata_ui(self, fp, data):
        fmt, streams = data.get("format", {}), data.get("streams", [])
        tags = {k.lower(): v for k, v in fmt.get("tags", {}).items()}
        title = tags.get("title", os.path.basename(fp))
        artist = tags.get("artist", self.t("unknown_artist"))
        album = tags.get("album", self.t("unknown_album"))

        dur_val = float(fmt.get("duration", 0))
        self.total_duration = dur_val
        dur_str = format_time_str(dur_val)
        self.lbl_time_tot.configure(text=dur_str)

        _, ext = os.path.splitext(fp)
        clean_ext = ext.lstrip(".").upper()
        raw_container = fmt.get("format_name", "N/A").upper()
        container = clean_ext if clean_ext else raw_container

        t_br = fmt.get("bit_rate")
        t_br_str = f"{int(t_br) // 1000} kbps" if t_br else "N/A"
        v_s = next((s for s in streams if s.get("codec_type") == "video" and s.get("disposition", {}).get("attached_pic", 0) == 0), None)
        a_s = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if v_s:
            self.lbl_media_type.configure(text=self.t("video_file"), fg_color="#8a2be2")
            v_br = v_s.get("bit_rate")
            v_br_s = f"{int(v_br) // 1000} kbps" if v_br else t_br_str
            self.lbl_video_info.configure(text=f"{self.t('video')}: {v_s.get('codec_name', 'N/A').upper()} | {v_s.get('width', '?')}x{v_s.get('height', '?')} | {v_br_s}")
        else:
            self.lbl_media_type.configure(text=self.t("audio_file"), fg_color="#1f538d")
            self.lbl_video_info.configure(text=f"{self.t('video')}: {self.t('no_video')}")
        if a_s:
            a_br = a_s.get("bit_rate")
            a_br_s = f"{int(a_br) // 1000} kbps" if a_br else t_br_str
            ch, ch_l = a_s.get("channels", "?"), a_s.get("channel_layout", "")
            ch_txt = f"{ch} ({ch_l})" if ch_l else f"{ch}"
            self.lbl_audio_info.configure(text=f"{self.t('audio_codec')}: {a_s.get('codec_name', 'N/A').upper()} | {a_br_s} | {ch_txt} {self.t('channels')} | {a_s.get('sample_rate', '?')} {self.t('sample_rate')}")
        else:
            self.lbl_audio_info.configure(text=f"{self.t('audio_codec')}: N/A")
        self.lbl_title.configure(text=f"{self.t('title')}: {title}")
        self.lbl_artist.configure(text=f"{self.t('artist')}: {artist}")
        self.lbl_album_dur.configure(text=f"{self.t('album')}: {album}  |  {self.t('duration')}: {dur_str}")
        self.lbl_container.configure(text=f"{self.t('container')}: {container} ({t_br_str})")

    def on_closing(self):
        self.stop_playback(manual=True)
        self.destroy()

if __name__ == "__main__":
    app = AtomPlayerApp()
    app.mainloop()
