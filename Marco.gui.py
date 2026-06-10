"""
Macro Controller - Apple Style UI with TTS
All icons use PNG images only | No emojis
Developed by dev_roex | All Rights Reserved
"""

import customtkinter as ctk
import serial
import serial.tools.list_ports
import threading
import queue
import webbrowser
import os
import pyttsx3
from PIL import Image
from datetime import datetime

# Configure appearance - Apple Style
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Apple colors
APPLE_BLUE = "#187feb"
APPLE_GRAY = "#e6f0fb"
APPLE_DARK_GRAY = "#ffffff"
APPLE_WHITE = "#ffffff"
APPLE_BLACK = "#1d1d1f"

class MacroController:
    def __init__(self):
        self.serial_connection = None
        self.serial_queue = queue.Queue()
        self.reading_active = False
        self.current_com_port = None
        
        # Initialize TTS
        self.tts_engine = pyttsx3.init()
        self.setup_tts_voice()
        
        # Setup main window
        self.root = ctk.CTk()
        self.root.title("Macro Controller")
        self.root.geometry("720x800")
        self.root.resizable(False, False)
        self.root.configure(fg_color=APPLE_WHITE)
        
        # Load all PNG icons
        self.load_all_icons()
        
        # Build UI
        self.setup_ui()
        
        # Fade in animation
        self.fade_in()
        
        # Start serial listener
        self.start_serial_listener()
        self.refresh_ports()
        
        # TTS welcome message
        self.speak("Macro Controller ready. Connect to Arduino to begin.")
        
    def setup_tts_voice(self):
        """Setup TTS engine preferring a male voice"""
        try:
            voices = self.tts_engine.getProperty('voices')
            chosen = None
            # Prefer voices that explicitly mention 'male' or common male names
            for voice in voices:
                name = voice.name.lower()
                if 'male' in name or 'david' in name or 'mark' in name or 'michael' in name:
                    chosen = voice.id
                    break

            # Fallback: pick the first voice that doesn't look female
            if not chosen:
                for voice in voices:
                    if 'female' not in voice.name.lower():
                        chosen = voice.id
                        break

            # Final fallback: first available voice
            if not chosen and voices:
                chosen = voices[0].id

            if chosen:
                self.tts_engine.setProperty('voice', chosen)

            self.tts_engine.setProperty('rate', 175)
            self.tts_engine.setProperty('volume', 0.8)
        except Exception:
            pass
    
    def speak(self, text):
        """Text to speech"""
        def speak_thread():
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        
        thread = threading.Thread(target=speak_thread, daemon=True)
        thread.start()
    
    def set_volume(self, value):
        """Change TTS volume"""
        volume = float(value) / 100
        self.tts_engine.setProperty('volume', volume)
        self.volume_label.configure(text=f"{int(value)}%")
    
    def load_all_icons(self):
        """Load all PNG icons from icons folder"""
        icon_dir = "icons"
        if not os.path.exists(icon_dir):
            os.makedirs(icon_dir)
            print(f"Created '{icon_dir}' folder. Add your PNG icons there.")
        
        # Define all icons with their sizes
        icon_configs = {
            # Main action icons (56x56)
            'single': ('single_click.png', (56, 56)),
            'double': ('double_click.png', (56, 56)),
            'long': ('long_press.png', (56, 56)),
            'status': ('status.png', (56, 56)),
            
            # UI icons (24x24)
            'logo': ('logo.png', (40, 40)),
            'connect': ('connect.png', (24, 24)),
            'disconnect': ('disconnect.png', (24, 24)),
            'refresh': ('refresh.png', (24, 24)),
            'volume': ('volume.png', (24, 24)),
            'test': ('test.png', (24, 24)),
            'clear': ('clear.png', (24, 24)),
            'macro': ('macro.png', (24, 24)),
        }
        
        self.icons = {}
        for key, (filename, size) in icon_configs.items():
            icon_path = os.path.join(icon_dir, filename)
            
            if os.path.exists(icon_path):
                try:
                    pil_image = Image.open(icon_path)
                    pil_image = pil_image.resize(size, Image.Resampling.LANCZOS)
                    self.icons[key] = ctk.CTkImage(
                        light_image=pil_image,
                        dark_image=pil_image,
                        size=size
                    )
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
                    self.icons[key] = None
            else:
                self.icons[key] = None
                print(f"Missing icon: {filename}")
    
    def fade_in(self):
        """Fade in animation effect"""
        for i in range(0, 101, 5):
            self.root.attributes('-alpha', i/100)
            self.root.update()
            self.root.after(10)
    
    def setup_ui(self):
        """Create Apple-style GUI without emojis"""
        
        # Top Navigation Bar
        nav_frame = ctk.CTkFrame(
            self.root, 
            height=60, 
            fg_color=APPLE_WHITE,
            corner_radius=0
        )
        nav_frame.pack(fill="x", padx=0, pady=0)
        nav_frame.pack_propagate(False)
        
        # Logo and Title
        logo_container = ctk.CTkFrame(nav_frame, fg_color="transparent")
        logo_container.pack(side="left", padx=20, pady=10)
        
        if self.icons.get('logo'):
            logo_label = ctk.CTkLabel(
                logo_container,
                image=self.icons['logo'],
                text=""
            )
            logo_label.pack(side="left", padx=(0, 10))
        
        title_label = ctk.CTkLabel(
            logo_container,
            text="Macro Controller",
            font=ctk.CTkFont(family="SF Pro Display", size=22, weight="bold"),
            text_color=APPLE_BLACK
        )
        title_label.pack(side="left")
        
        # Credit
        credit_label = ctk.CTkLabel(
            nav_frame,
            text="dev_roex",
            font=ctk.CTkFont(family="SF Pro Text", size=12),
            text_color=APPLE_DARK_GRAY
        )
        credit_label.pack(side="right", padx=20)
        
        # Main Content
        main_frame = ctk.CTkFrame(self.root, fg_color=APPLE_GRAY, corner_radius=20)
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)
        
        # Connection Card
        connection_card = ctk.CTkFrame(
            main_frame, 
            fg_color=APPLE_WHITE,
            corner_radius=16
        )
        connection_card.pack(padx=20, pady=20, fill="x")
        
        # Connection Header
        ctk.CTkLabel(
            connection_card,
            text="Connection",
            font=ctk.CTkFont(family="SF Pro Display", size=18, weight="bold"),
            text_color=APPLE_BLACK
        ).pack(anchor="w", padx=20, pady=(15, 10))
        
        # Port Selection Row
        port_row = ctk.CTkFrame(connection_card, fg_color="transparent")
        port_row.pack(padx=20, pady=10, fill="x")
        
        ctk.CTkLabel(
            port_row,
            text="COM Port",
            font=ctk.CTkFont(family="SF Pro Text", size=14),
            text_color=APPLE_DARK_GRAY
        ).pack(side="left", padx=(0, 15))
        
        self.port_var = ctk.StringVar(value="Select Port")
        self.port_dropdown = ctk.CTkOptionMenu(
            port_row,
            values=["Select Port"],
            variable=self.port_var,
            command=self.on_port_selected,
            fg_color=APPLE_GRAY,
            button_color=APPLE_BLUE,
            button_hover_color="#1565c0",
            text_color=APPLE_BLACK,
            font=ctk.CTkFont(family="SF Pro Text", size=13)
        )
        self.port_dropdown.pack(side="left", padx=5)
        
        # Refresh button with icon if available
        if self.icons.get('refresh'):
            refresh_btn = ctk.CTkButton(
                port_row,
                image=self.icons['refresh'],
                text="",
                width=36,
                height=36,
                corner_radius=18,
                fg_color=APPLE_GRAY,
                hover_color="#e5e5e5",
                command=self.refresh_ports
            )
        else:
            refresh_btn = ctk.CTkButton(
                port_row,
                text="R",
                width=36,
                height=36,
                corner_radius=18,
                fg_color=APPLE_GRAY,
                hover_color="#e5e5e5",
                text_color=APPLE_BLUE,
                font=ctk.CTkFont(size=18, weight="bold"),
                command=self.refresh_ports
            )
        refresh_btn.pack(side="left", padx=5)
        
        # Status and Connect Button
        status_row = ctk.CTkFrame(connection_card, fg_color="transparent")
        status_row.pack(padx=20, pady=(10, 20), fill="x")
        
        # Status indicator (colored circle without emoji)
        self.status_dot = ctk.CTkLabel(
            status_row,
            text="",
            width=12,
            height=12,
            fg_color="#e5e5e5",
            corner_radius=6
        )
        self.status_dot.pack(side="left", padx=(0, 8))
        
        self.status_label = ctk.CTkLabel(
            status_row,
            text="Disconnected",
            font=ctk.CTkFont(family="SF Pro Text", size=14),
            text_color=APPLE_DARK_GRAY
        )
        self.status_label.pack(side="left")
        
        # Connect button with icon
        if self.icons.get('connect'):
            self.connect_btn = ctk.CTkButton(
                status_row,
                image=self.icons['connect'],
                text="Connect",
                compound="right",
                width=120,
                height=36,
                corner_radius=18,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold"),
                command=self.toggle_connection,
                state="disabled"
            )
        else:
            self.connect_btn = ctk.CTkButton(
                status_row,
                text="Connect",
                width=120,
                height=36,
                corner_radius=18,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold"),
                command=self.toggle_connection,
                state="disabled"
            )
        self.connect_btn.pack(side="right")
        
        # Macros Card
        macros_card = ctk.CTkFrame(
            main_frame,
            fg_color=APPLE_WHITE,
            corner_radius=16
        )
        macros_card.pack(padx=20, pady=10, fill="x")
        
        macro_header = ctk.CTkFrame(macros_card, fg_color="transparent")
        macro_header.pack(anchor="w", padx=20, pady=(15, 10))
        
        if self.icons.get('macro'):
            macro_icon = ctk.CTkLabel(
                macro_header,
                image=self.icons['macro'],
                text=""
            )
            macro_icon.pack(side="left", padx=(0, 8))
        
        ctk.CTkLabel(
            macro_header,
            text="Macros",
            font=ctk.CTkFont(family="SF Pro Display", size=18, weight="bold"),
            text_color=APPLE_BLACK
        ).pack(side="left")
        
        # Macro Buttons with Icons
        macros_container = ctk.CTkFrame(macros_card, fg_color="transparent")
        macros_container.pack(padx=20, pady=10, fill="x")
        
        # Single Click Button (styled as pill, unified APPLE_BLUE color)
        if self.icons.get('single'):
            single_btn = ctk.CTkButton(
                macros_container,
                text="Single Click",
                image=self.icons['single'],
                compound="left",
                height=56,
                corner_radius=28,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold")
            )
        else:
            single_btn = ctk.CTkButton(
                macros_container,
                text="Single Click",
                height=56,
                corner_radius=28,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold")
            )
        single_btn.pack(pady=5, fill="x")
        single_btn.configure(command=lambda: self.show_macro_info("Opens DeepSeek Chat"))
        
        # Double Click Button (styled as pill, unified APPLE_BLUE color)
        if self.icons.get('double'):
            double_btn = ctk.CTkButton(
                macros_container,
                text="Double Click",
                image=self.icons['double'],
                compound="left",
                height=56,
                corner_radius=28,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold")
            )
        else:
            double_btn = ctk.CTkButton(
                macros_container,
                text="Double Click",
                height=56,
                corner_radius=28,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold")
            )
        double_btn.pack(pady=5, fill="x")
        double_btn.configure(command=lambda: self.show_macro_info("Opens Portfolio"))
        
        # Long Press Button (styled as pill, unified APPLE_BLUE color)
        if self.icons.get('long'):
            long_btn = ctk.CTkButton(
                macros_container,
                text="Long Press",
                image=self.icons['long'],
                compound="left",
                height=56,
                corner_radius=28,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold")
            )
        else:
            long_btn = ctk.CTkButton(
                macros_container,
                text="Long Press",
                height=56,
                corner_radius=28,
                fg_color=APPLE_BLUE,
                hover_color="#1565c0",
                text_color=APPLE_WHITE,
                font=ctk.CTkFont(family="SF Pro Text", size=14, weight="bold")
            )
        long_btn.pack(pady=5, fill="x")
        long_btn.configure(command=lambda: self.show_macro_info("Exits Application"))
        
        # TTS Volume Control Card
        volume_card = ctk.CTkFrame(
            main_frame,
            fg_color=APPLE_WHITE,
            corner_radius=16
        )
        volume_card.pack(padx=20, pady=10, fill="x")
        
        volume_header = ctk.CTkFrame(volume_card, fg_color="transparent")
        volume_header.pack(anchor="w", padx=20, pady=(15, 10))
        
        if self.icons.get('volume'):
            volume_icon = ctk.CTkLabel(
                volume_header,
                image=self.icons['volume'],
                text=""
            )
            volume_icon.pack(side="left", padx=(0, 8))
        
        ctk.CTkLabel(
            volume_header,
            text="Voice Settings",
            font=ctk.CTkFont(family="SF Pro Display", size=18, weight="bold"),
            text_color=APPLE_BLACK
        ).pack(side="left")
        
        # Volume Slider
        volume_row = ctk.CTkFrame(volume_card, fg_color="transparent")
        volume_row.pack(padx=20, pady=10, fill="x")
        
        self.volume_label = ctk.CTkLabel(
            volume_row,
            text="80%",
            font=ctk.CTkFont(family="SF Pro Text", size=14),
            text_color=APPLE_DARK_GRAY
        )
        self.volume_label.pack(side="left", padx=(0, 15))
        
        self.volume_slider = ctk.CTkSlider(
            volume_row,
            from_=0,
            to=100,
            number_of_steps=100,
            command=self.set_volume,
            button_color=APPLE_BLUE,
            button_hover_color="#1565c0",
            progress_color=APPLE_BLUE
        )
        self.volume_slider.set(80)
        self.volume_slider.pack(side="left", fill="x", expand=True)
        
        # Test Voice Button
        if self.icons.get('test'):
            test_voice_btn = ctk.CTkButton(
                volume_row,
                image=self.icons['test'],
                text="Test",
                compound="right",
                width=80,
                height=32,
                corner_radius=16,
                fg_color=APPLE_GRAY,
                hover_color="#e5e5e5",
                text_color=APPLE_BLUE,
                font=ctk.CTkFont(family="SF Pro Text", size=13),
                command=lambda: self.speak("Voice is working perfectly")
            )
        else:
            test_voice_btn = ctk.CTkButton(
                volume_row,
                text="Test",
                width=80,
                height=32,
                corner_radius=16,
                fg_color=APPLE_GRAY,
                hover_color="#e5e5e5",
                text_color=APPLE_BLUE,
                font=ctk.CTkFont(family="SF Pro Text", size=13),
                command=lambda: self.speak("Voice is working perfectly")
            )
        test_voice_btn.pack(side="right", padx=(10, 0))
        
        # Action Display Card
        action_card = ctk.CTkFrame(
            main_frame,
            fg_color=APPLE_WHITE,
            corner_radius=16
        )
        action_card.pack(padx=20, pady=10, fill="x")
        
        ctk.CTkLabel(
            action_card,
            text="Current Action",
            font=ctk.CTkFont(family="SF Pro Display", size=18, weight="bold"),
            text_color=APPLE_BLACK
        ).pack(anchor="w", padx=20, pady=(15, 10))
        
        self.action_container = ctk.CTkFrame(action_card, fg_color=APPLE_GRAY, corner_radius=12)
        self.action_container.pack(padx=20, pady=10, fill="x")
        
        self.action_icon = ctk.CTkLabel(
            self.action_container,
            text="",
            image=None
        )
        self.action_icon.pack(pady=(15, 5))
        
        self.action_label = ctk.CTkLabel(
            self.action_container,
            text="Ready",
            font=ctk.CTkFont(family="SF Pro Display", size=20, weight="bold"),
            text_color=APPLE_BLACK
        )
        self.action_label.pack(pady=(0, 15))
        
        # Log Card
        log_card = ctk.CTkFrame(
            main_frame,
            fg_color=APPLE_WHITE,
            corner_radius=16
        )
        log_card.pack(padx=20, pady=10, fill="both", expand=True)
        
        log_header = ctk.CTkFrame(log_card, fg_color="transparent")
        log_header.pack(padx=20, pady=(15, 5), fill="x")
        
        ctk.CTkLabel(
            log_header,
            text="Event Log",
            font=ctk.CTkFont(family="SF Pro Display", size=18, weight="bold"),
            text_color=APPLE_BLACK
        ).pack(side="left")
        
        # Clear log button with icon
        if self.icons.get('clear'):
            clear_btn = ctk.CTkButton(
                log_header,
                image=self.icons['clear'],
                text="Clear",
                compound="right",
                width=80,
                height=30,
                corner_radius=15,
                fg_color=APPLE_GRAY,
                hover_color="#e5e5e5",
                text_color=APPLE_BLUE,
                font=ctk.CTkFont(family="SF Pro Text", size=12),
                command=self.clear_log
            )
        else:
            clear_btn = ctk.CTkButton(
                log_header,
                text="Clear",
                width=80,
                height=30,
                corner_radius=15,
                fg_color=APPLE_GRAY,
                hover_color="#e5e5e5",
                text_color=APPLE_BLUE,
                font=ctk.CTkFont(family="SF Pro Text", size=12),
                command=self.clear_log
            )
        clear_btn.pack(side="right")
        
        self.log_text = ctk.CTkTextbox(
            log_card,
            height=120,
            fg_color=APPLE_GRAY,
            text_color=APPLE_BLACK,
            font=ctk.CTkFont(family="SF Mono", size=12),
            corner_radius=12
        )
        self.log_text.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Footer
        footer = ctk.CTkLabel(
            self.root,
            text="All Rights Reserved | dev_roex",
            font=ctk.CTkFont(family="SF Pro Text", size=11),
            text_color=APPLE_DARK_GRAY
        )
        footer.pack(pady=(0, 15))
    
    def show_macro_info(self, info):
        """Show macro info with TTS"""
        self.add_log(f"Info: {info}")
    
    def refresh_ports(self):
        """Refresh COM ports"""
        ports = serial.tools.list_ports.comports()
        port_list = [port.device for port in ports]
        
        if not port_list:
            port_list = ["No ports found"]
            self.connect_btn.configure(state="disabled")
        else:
            if self.current_com_port:
                self.connect_btn.configure(state="normal")
        
        self.port_dropdown.configure(values=port_list)
        
        if port_list and port_list[0] != "No ports found":
            self.port_var.set(port_list[0])
    
    def on_port_selected(self, choice):
        if choice != "No ports found":
            self.current_com_port = choice
            self.connect_btn.configure(state="normal")
            self.add_log(f"Selected port: {choice}")
    
    def toggle_connection(self):
        if self.serial_connection and self.serial_connection.is_open:
            self.disconnect_serial()
        else:
            self.connect_serial()
    
    def connect_serial(self):
        try:
            if not self.current_com_port or self.current_com_port == "No ports found":
                self.add_log("Error: No valid COM port selected")
                self.speak("No COM port selected")
                return
            
            self.serial_connection = serial.Serial(
                port=self.current_com_port,
                baudrate=9600,
                timeout=0.1
            )
            
            self.reading_active = True
            self.status_dot.configure(fg_color="#2ECC71")
            self.status_label.configure(text=f"Connected to {self.current_com_port}")
            
            # Keep the button in the main APPLE_BLUE color when connected
            if self.icons.get('disconnect'):
                self.connect_btn.configure(
                    image=self.icons['disconnect'],
                    text="Disconnect",
                    fg_color=APPLE_BLUE,
                    hover_color="#1565c0",
                    text_color=APPLE_WHITE
                )
            else:
                self.connect_btn.configure(
                    text="Disconnect",
                    fg_color=APPLE_BLUE,
                    hover_color="#1565c0",
                    text_color=APPLE_WHITE
                )
            
            self.add_log(f"Connected to {self.current_com_port}")
            self.speak(f"Connected to {self.current_com_port}")
            
            self.start_serial_listener()
            
        except serial.SerialException as e:
            self.add_log(f"Connection error: {e}")
            self.status_dot.configure(fg_color="#E74C3C")
            self.status_label.configure(text="Connection failed")
            self.speak("Connection failed")
    
    def disconnect_serial(self):
        self.reading_active = False
        
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            self.add_log("Disconnected from serial port")
            self.speak("Disconnected")
        
        self.serial_connection = None
        self.status_dot.configure(fg_color="#e5e5e5")
        self.status_label.configure(text="Disconnected")
        
        if self.icons.get('connect'):
            self.connect_btn.configure(image=self.icons['connect'], text="Connect", fg_color=APPLE_BLUE, text_color=APPLE_WHITE)
        else:
            self.connect_btn.configure(text="Connect", fg_color=APPLE_BLUE, text_color=APPLE_WHITE)
    
    def start_serial_listener(self):
        self.listener_thread = threading.Thread(target=self.serial_listener, daemon=True)
        self.listener_thread.start()
        self.process_serial_data()
    
    def serial_listener(self):
        while True:
            if self.reading_active and self.serial_connection and self.serial_connection.is_open:
                try:
                    if self.serial_connection.in_waiting > 0:
                        line = self.serial_connection.readline().decode('utf-8').strip()
                        if line:
                            self.serial_queue.put(line)
                except Exception as e:
                    print(f"Serial read error: {e}")
                    self.reading_active = False
    
    def process_serial_data(self):
        try:
            while not self.serial_queue.empty():
                signal = self.serial_queue.get_nowait()
                
                if signal == "SINGLE":
                    self.handle_single_click()
                elif signal == "DOUBLE":
                    self.handle_double_click()
                elif signal == "LONG":
                    self.handle_long_press()
                else:
                    self.add_log(f"Unknown signal: {signal}")
                    
        except queue.Empty:
            pass
        finally:
            self.root.after(10, self.process_serial_data)
    
    def handle_single_click(self):
        self.action_label.configure(text="Opening DeepSeek")
        if self.icons.get('single'):
            self.action_icon.configure(image=self.icons['single'])
        self.add_log("Opening DeepSeek Chat...")
        self.speak("Opening DeepSeek Chat")
        webbrowser.open("https://chat.deepseek.com/")
    
    def handle_double_click(self):
        self.action_label.configure(text="Opening Portfolio")
        if self.icons.get('double'):
            self.action_icon.configure(image=self.icons['double'])
        self.add_log("Opening Portfolio...")
        self.speak("Opening your portfolio")
        webbrowser.open("https://mebdulrafay.github.io/portfolio/")
    
    def handle_long_press(self):
        self.action_label.configure(text="Exiting")
        if self.icons.get('long'):
            self.action_icon.configure(image=self.icons['long'])
        self.add_log("Exiting application...")
        self.speak("Goodbye")
        self.root.after(1000, self.exit_application)
    
    def exit_application(self):
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
        self.root.quit()
        self.root.destroy()
        os._exit(0)
    
    def add_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        
        if int(self.log_text.index("end-1c").split('.')[0]) > 100:
            self.log_text.delete("1.0", "50.0")
    
    def clear_log(self):
        self.log_text.delete("1.0", "end")
        self.add_log("Log cleared")
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = MacroController()
    app.run()
