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

TRANSLATIONS = {
    "HR": {
        "open_file": "Ucitaj Datoteku", "open_folder": "Ucitaj Folder", "ready": "Spremno",
        "playlist": "Playlista", "no_art": "Nema slike", "audio_file": "AUDIO DATOTEKA",
        "video_file": "VIDEO DATOTEKA", "title": "Naslov", "artist": "Izvodac",
        "album": "Album", "duration": "Trajanje", "tech_info": "Tehnicki podaci",
        "container": "Kontejner", "video": "Video", "no_video": "Nema (Samo zvuk)",
        "audio_codec": "Audio Codec", "channels": "Kanali", "sample_rate": "Sample Rate",
        "prev": "Prethodna", "rew": "-10s", "play": "Play", "pause": "Pause",
        "stop": "Stop", "fwd": "+10s", "next": "Sljedeca", "mute": "Mute",
        "playing": "Reproducira", "paused": "Pauzirano", "stopped": "Zaustavljeno",
        "unknown_artist": "Nepoznat izvodac", "unknown_album": "Nepoznat album"
    },
    "EN": {
        "open_file": "Open File", "open_folder": "Open Folder", "ready": "Ready",
        "playlist": "Playlist", "no_art": "No Cover", "audio_file": "AUDIO FILE",
        "video_file": "VIDEO FILE", "title": "Title", "artist": "Artist",
        "album": "Album", "duration": "Duration", "tech_info": "Technical Info",
        "container": "Container", "video": "Video", "no_video": "None (Audio only)",
        "audio_codec": "Audio Codec", "channels": "Channels", "sample_rate": "Sample Rate",
        "prev": "Prev", "rew": "-10s", "play": "Play", "pause": "Pause",
        "stop": "Stop", "fwd": "+10s", "next": "Next", "mute": "Mute",
        "playing": "Playing", "paused": "Paused", "stopped": "Stopped",
        "unknown_artist": "Unknown Artist", "unknown_album": "Unknown Album"
    },
    "SL": {
        "open_file": "Odpri datoteko", "open_folder": "Odpri mapo", "ready": "Pripravljeno",
        "playlist": "Seznam predvajanja", "no_art": "Ni slike", "audio_file": "AVDIO DATOTEKA",
        "video_file": "VIDEO DATOTEKA", "title": "Naslov", "artist": "Izvajalec",
        "album": "Album", "duration": "Trajanje", "tech_info": "Tehnicni podatki",
        "container": "Vsebnik", "video": "Video", "no_video": "Brez (Samo zvok)",
        "audio_codec": "Avdio kodek", "channels": "Kanali", "sample_rate": "Vzorcenje",
        "prev": "Prejsnja", "rew": "-10s", "play": "Predvajaj", "pause": "Premor",
        "stop": "Ustavi", "fwd": "+10s", "next": "Naslednja", "mute": "Nemo",
        "playing": "Predvajanje", "paused": "Premor", "stopped": "Ustavljeno",
        "unknown_artist": "Neznan izvajalec", "unknown_album": "Neznan album"
    },
    "IT": {
        "open_file": "Apri File", "open_folder": "Apri Cartella", "ready": "Pronto",
        "playlist": "Scaletta", "no_art": "Nessuna immagine", "audio_file": "FILE AUDIO",
        "video_file": "FILE VIDEO", "title": "Titolo", "artist": "Artista",
        "album": "Album", "duration": "Durata", "tech_info": "Dati Tecnici",
        "container": "Contenitore", "video": "Video", "no_video": "Nessuno (Solo audio)",
        "audio_codec": "Codec Audio", "channels": "Canali", "sample_rate": "Frequenza",
        "prev": "Prec", "rew": "-10s", "play": "Play", "pause": "Pausa",
        "stop": "Stop", "fwd": "+10s", "next": "Succ", "mute": "Muto",
        "playing": "In riproduzione", "paused": "In pausa", "stopped": "Fermato",
        "unknown_artist": "Artista sconosciuto", "unknown_album": "Album sconosciuto"
    },
    "DE": {
        "open_file": "Datei offnen", "open_folder": "Ordner offnen", "ready": "Bereit",
        "playlist": "Wiedergabeliste", "no_art": "Kein Cover", "audio_file": "AUDIODATEI",
        "video_file": "VIDEODATEI", "title": "Titel", "artist": "Kunstler",
        "album": "Album", "duration": "Dauer", "tech_info": "Technische Daten",
        "container": "Container", "video": "Video", "no_video": "Keine (Nur Audio)",
        "audio_codec": "Audio-Codec", "channels": "Kanale", "sample_rate": "Abtastrate",
        "prev": "Zuruck", "rew": "-10s", "play": "Play", "pause": "Pause",
        "stop": "Stopp", "fwd": "+10s", "next": "Weiter", "mute": "Stumm",
        "playing": "Wiedergabe", "paused": "Pausiert", "stopped": "Gestoppt",
        "unknown_artist": "Unbekannter Kunstler", "unknown_album": "Unbekanntes Album"
    },
    "PL": {
        "open_file": "Otworz plik", "open_folder": "Otworz folder", "ready": "Gotowy",
        "playlist": "Lista odtwarzania", "no_art": "Brak okladki", "audio_file": "PLIK AUDIO",
        "video_file": "PLIK WIDEO", "title": "Tytul", "artist": "Wykonawca",
        "album": "Album", "duration": "Czas trwania", "tech_info": "Dane techniczne",
        "container": "Kontener", "video": "Wideo", "no_video": "Brak (Tylko dzwiek)",
        "audio_codec": "Kodek audio", "channels": "Kanaly", "sample_rate": "Probkowanie",
        "prev": "Poprz", "rew": "-10s", "play": "Odtworz", "pause": "Pauza",
        "stop": "Stop", "fwd": "+10s", "next": "Nast", "mute": "Wycisz",
        "playing": "Odtwarzanie", "paused": "Wstrzymano", "stopped": "Zatrzymano",
        "unknown_artist": "Nieznany wykonawca", "unknown_album": "Nieznany album"
    }
}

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

        self.lang = "HR"
        self.title("Atom Player - FFplay GUI")
        self.geometry("820x530")
        self.minsize(780, 500)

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
        self.last_metadata = None
        self.last_file_path = None
        self.current_state = "ready"

        self.setup_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def t(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def setup_ui(self):
        self.banner_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.banner_frame.pack(fill="x", padx=12, pady=(8, 4))

        banner_file = get_resource_path("banner.png")
        if os.path.exists(banner_file):
            try:
                pil_img = Image.open(banner_file)
                w, h = pil_img.size
                new_h = 68
                new_w = int(w * (new_h / h))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))
                self.banner_label = ctk.CTkLabel(self.banner_frame, image=ctk_img, text="")
                self.banner_label.pack()
            except Exception:
                self.banner_label = ctk.CTkLabel(self.banner_frame, text="ATOM PLAYER", font=ctk.CTkFont(size=20, weight="bold"))
                self.banner_label.pack()
        else:
            self.banner_label = ctk.CTkLabel(self.banner_frame, text="ATOM PLAYER", font=ctk.CTkFont(size=20, weight="bold"))
            self.banner_label.pack()
        self.top_controls = ctk.CTkFrame(self, height=40)
        self.top_controls.pack(fill="x", padx=12, pady=4)

        self.btn_open_file = ctk.CTkButton(self.top_controls, text=self.t("open_file"), width=120, height=28, command=self.load_file)
        self.btn_open_file.pack(side="left", padx=(8, 5), pady=6)

        self.btn_open_folder = ctk.CTkButton(self.top_controls, text=self.t("open_folder"), width=120, height=28, command=self.load_folder)
        self.btn_open_folder.pack(side="left", padx=5, pady=6)

        self.lang_menu = ctk.CTkOptionMenu(
            self.top_controls, values=["HR", "EN", "SL", "IT", "DE", "PL"],
            width=70, height=28, command=self.change_language
        )
        self.lang_menu.set("HR")
        self.lang_menu.pack(side="right", padx=(5, 8), pady=6)

        self.lbl_status = ctk.CTkLabel(self.top_controls, text=self.t("ready"), text_color="#a0a0a0", font=ctk.CTkFont(size=12))
        self.lbl_status.pack(side="right", padx=10)

        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.pack(fill="both", expand=True, padx=12, pady=4)

        self.left_panel = ctk.CTkFrame(self.main_area, width=250)
        self.left_panel.pack(side="left", fill="both", expand=False, padx=(0, 8))
        self.left_panel.pack_propagate(False)

        self.lbl_playlist_title = ctk.CTkLabel(self.left_panel, text=self.t("playlist"), font=ctk.CTkFont(size=13, weight="bold"))
        self.lbl_playlist_title.pack(pady=(6, 2))

        self.playlist_box = tk.Listbox(
            self.left_panel, bg="#242424", fg="white", selectbackground="#1f538d",
            borderwidth=0, highlightthickness=0, font=("Segoe UI", 9)
        )
        self.playlist_box.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self.playlist_box.bind("<Double-Button-1>", self.on_playlist_double_click)

        self.right_panel = ctk.CTkFrame(self.main_area)
        self.right_panel.pack(side="right", fill="both", expand=True)

        self.info_top = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.info_top.pack(fill="x", padx=12, pady=(10, 6))

        self.art_frame = ctk.CTkFrame(self.info_top, width=135, height=135)
        self.art_frame.pack(side="left", padx=(0, 12))
        self.art_frame.pack_propagate(False)

        self.art_label = ctk.CTkLabel(self.art_frame, text=self.t("no_art"), text_color="gray", font=ctk.CTkFont(size=11))
        self.art_label.pack(expand=True)
        self.tags_frame = ctk.CTkFrame(self.info_top, fg_color="transparent")
        self.tags_frame.pack(side="left", fill="both", expand=True)

        self.lbl_media_type = ctk.CTkLabel(
            self.tags_frame, text="TIP: -", font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#1f538d", corner_radius=5, padx=8, pady=1
        )
        self.lbl_media_type.pack(anchor="w", pady=(0, 5))

        self.lbl_title = ctk.CTkLabel(self.tags_frame, text=f"{self.t('title')}: -", font=ctk.CTkFont(size=14, weight="bold"), wraplength=340, justify="left")
        self.lbl_title.pack(anchor="w", pady=1)

        self.lbl_artist = ctk.CTkLabel(self.tags_frame, text=f"{self.t('artist')}: -", font=ctk.CTkFont(size=12), wraplength=340, justify="left")
        self.lbl_artist.pack(anchor="w", pady=1)

        self.lbl_album = ctk.CTkLabel(self.tags_frame, text=f"{self.t('album')}: -", font=ctk.CTkFont(size=12), wraplength=340, justify="left")
        self.lbl_album.pack(anchor="w", pady=1)

        self.lbl_duration = ctk.CTkLabel(self.tags_frame, text=f"{self.t('duration')}: -", font=ctk.CTkFont(size=12))
        self.lbl_duration.pack(anchor="w", pady=1)

        self.tech_frame = ctk.CTkFrame(self.right_panel)
        self.tech_frame.pack(fill="both", expand=True, padx=12, pady=(4, 10))

        self.lbl_tech_header = ctk.CTkLabel(self.tech_frame, text=self.t("tech_info"), font=ctk.CTkFont(size=13, weight="bold"))
        self.lbl_tech_header.pack(anchor="w", padx=10, pady=(6, 4))

        self.lbl_container = ctk.CTkLabel(self.tech_frame, text=f"{self.t('container')}: -", font=ctk.CTkFont(size=12))
        self.lbl_container.pack(anchor="w", padx=10, pady=1)

        self.lbl_video_info = ctk.CTkLabel(self.tech_frame, text=f"{self.t('video')}: -", font=ctk.CTkFont(size=12))
        self.lbl_video_info.pack(anchor="w", padx=10, pady=1)

        self.lbl_audio_codec = ctk.CTkLabel(self.tech_frame, text=f"{self.t('audio_codec')}: -", font=ctk.CTkFont(size=12))
        self.lbl_audio_codec.pack(anchor="w", padx=10, pady=1)

        self.lbl_audio_spec = ctk.CTkLabel(self.tech_frame, text=f"{self.t('channels')} & {self.t('sample_rate')}: -", font=ctk.CTkFont(size=12))
        self.lbl_audio_spec.pack(anchor="w", padx=10, pady=1)

        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.pack(fill="x", padx=12, pady=(4, 10))

        btn_container = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        btn_container.pack(pady=8)

        self.btn_prev = ctk.CTkButton(btn_container, text=f"⏮ {self.t('prev')}", width=85, height=32, command=self.play_prev)
        self.btn_prev.pack(side="left", padx=3)

        self.btn_rew = ctk.CTkButton(btn_container, text=f"⏪ {self.t('rew')}", width=70, height=32, fg_color="#3a3a3a", hover_color="#4a4a4a", command=lambda: self.send_ffplay_key('left'))
        self.btn_rew.pack(side="left", padx=3)

        self.btn_play = ctk.CTkButton(btn_container, text=f"▶ {self.t('play')}", width=85, height=32, fg_color="#28a745", hover_color="#218838", command=self.play_current)
        self.btn_play.pack(side="left", padx=3)

        self.btn_pause = ctk.CTkButton(btn_container, text=f"⏸ {self.t('pause')}", width=85, height=32, command=self.toggle_pause)
        self.btn_pause.pack(side="left", padx=3)

        self.btn_stop = ctk.CTkButton(btn_container, text=f"⏹ {self.t('stop')}", width=80, height=32, fg_color="#dc3545", hover_color="#c82333", command=self.stop_playback)
        self.btn_stop.pack(side="left", padx=3)

        self.btn_fwd = ctk.CTkButton(btn_container, text=f"⏩ {self.t('fwd')}", width=70, height=32, fg_color="#3a3a3a", hover_color="#4a4a4a", command=lambda: self.send_ffplay_key('right'))
        self.btn_fwd.pack(side="left", padx=3)

        self.btn_next = ctk.CTkButton(btn_container, text=f"⏭ {self.t('next')}", width=85, height=32, command=self.play_next)
        self.btn_next.pack(side="left", padx=3)

        self.btn_mute = ctk.CTkButton(btn_container, text=f"🔇 {self.t('mute')}", width=75, height=32, fg_color="#555555", hover_color="#666666", command=lambda: self.send_ffplay_key('m'))
        self.btn_mute.pack(side="left", padx=(8, 3))
    def change_language(self, new_lang):
        self.lang = new_lang
        self.btn_open_file.configure(text=self.t("open_file"))
        self.btn_open_folder.configure(text=self.t("open_folder"))
        self.lbl_playlist_title.configure(text=self.t("playlist"))
        self.lbl_tech_header.configure(text=self.t("tech_info"))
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
            self.lbl_album.configure(text=f"{self.t('album')}: -")
            self.lbl_duration.configure(text=f"{self.t('duration')}: -")
            self.lbl_container.configure(text=f"{self.t('container')}: -")
            self.lbl_video_info.configure(text=f"{self.t('video')}: -")
            self.lbl_audio_codec.configure(text=f"{self.t('audio_codec')}: -")
            self.lbl_audio_spec.configure(text=f"{self.t('channels')} & {self.t('sample_rate')}: -")
            self.lbl_status.configure(text=self.t(self.current_state))

    def load_file(self):
        file_path = filedialog.askopenfilename(title=self.t("open_file"), filetypes=[("Media", " ".join(f"*{ext}" for ext in MEDIA_EXTENSIONS)), ("All", "*.*")])
        if file_path:
            self.playlist = [file_path]
            self.update_playlist_ui()
            self.current_index = 0
            self.playlist_box.selection_set(0)
            self.play_current()

    def load_folder(self):
        folder_path = filedialog.askdirectory(title=self.t("open_folder"))
        if folder_path:
            files = [os.path.join(r, f) for r, _, fs in os.walk(folder_path) for f in sorted(fs) if f.lower().endswith(MEDIA_EXTENSIONS)]
            if files:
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
        sel = self.playlist_box.curselection()
        if sel:
            self.current_index = sel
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
        self.current_state = "stopped"
        self.lbl_status.configure(text=self.t("stopped"))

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
        cmd = [self.ffplay_path, "-window_title", f"Atom Player - {os.path.basename(file_path)}", "-autoexit", file_path]
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            self.ffplay_process = subprocess.Popen(cmd, creationflags=flags)
            self.is_paused = False
            self.current_state = "playing"
            self.lbl_status.configure(text=f"{self.t('playing')}: {os.path.basename(file_path)}")
        except FileNotFoundError:
            messagebox.showerror("Error", "ffplay.exe not found!")

    def send_ffplay_key(self, key_name):
        if self.ffplay_process and self.ffplay_process.poll() is None:
            try:
                wins = gw.getWindowsWithTitle("Atom Player - ")
                if wins:
                    wins.activate()
                    pyautogui.press(key_name)
                    return True
            except Exception:
                pass
        return False

    def toggle_pause(self):
        if self.send_ffplay_key('p'):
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

    def analyze_metadata(self, file_path):
        cmd = [self.ffprobe_path, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", file_path]
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=flags)
            data = json.loads(res.stdout)
            self.last_metadata = data
            self.last_file_path = file_path
            self.after(0, lambda: self.update_metadata_ui(file_path, data))
        except Exception:
            pass
        self.extract_album_art(file_path)

    def extract_album_art(self, file_path):
        cmd = [self.ffmpeg_path, "-v", "quiet", "-i", file_path, "-an", "-vcodec", "png", "-frames:v", "1", "-f", "image2pipe", "-"]
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
            if res.stdout:
                pil_img = Image.open(io.BytesIO(res.stdout))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(128, 128))
                self.after(0, lambda: self.art_label.configure(image=ctk_img, text=""))
                return
        except Exception:
            pass
        self.after(0, lambda: self.art_label.configure(image=None, text=self.t("no_art")))

    def update_metadata_ui(self, file_path, data):
        fmt, streams = data.get("format", {}), data.get("streams", [])
        tags = {k.lower(): v for k, v in fmt.get("tags", {}).items()}
        title = tags.get("title", os.path.basename(file_path))
        artist = tags.get("artist", self.t("unknown_artist"))
        album = tags.get("album", self.t("unknown_album"))
        mins, secs = divmod(int(float(fmt.get("duration", 0))), 60)
        hours, mins = divmod(mins, 60)
        dur_str = f"{hours:02d}:{mins:02d}:{secs:02d}" if hours > 0 else f"{mins:02d}:{secs:02d}"
        container = fmt.get("format_name", "N/A").upper()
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
            self.lbl_audio_codec.configure(text=f"{self.t('audio_codec')}: {a_s.get('codec_name', 'N/A').upper()} | {a_br_s}")
            self.lbl_audio_spec.configure(text=f"{self.t('channels')}: {ch_txt} | {self.t('sample_rate')}: {a_s.get('sample_rate', '?')} Hz")
        else:
            self.lbl_audio_codec.configure(text=f"{self.t('audio_codec')}: N/A")
            self.lbl_audio_spec.configure(text=f"{self.t('channels')} & {self.t('sample_rate')}: -")
        self.lbl_title.configure(text=f"{self.t('title')}: {title}")
        self.lbl_artist.configure(text=f"{self.t('artist')}: {artist}")
        self.lbl_album.configure(text=f"{self.t('album')}: {album}")
        self.lbl_duration.configure(text=f"{self.t('duration')}: {dur_str}")
        self.lbl_container.configure(text=f"{self.t('container')}: {container} ({t_br_str})")

    def on_closing(self):
        self.stop_playback()
        self.destroy()

if __name__ == "__main__":
    app = AtomPlayerApp()
    app.mainloop()
