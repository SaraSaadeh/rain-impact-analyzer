import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import subprocess
import webbrowser
import os
import sys

class AppLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("🌧️ Rain Impact Analyzer Launcher")
        self.root.geometry("750x600")
        self.root.configure(bg='#f0f2f6')
        
        # Center window on screen
        self.center_window()
        
        # Make window resizable
        self.root.resizable(True, True)
        
        # Initialize Streamlit process
        self.process = None
        
        self.create_widgets()
        
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#1e3c72')
        title_frame.pack(fill='x', pady=(0, 20))
        
        title_label = tk.Label(
            title_frame,
            text="🌧️ Rain Impact Analyzer",
            font=('Arial', 26, 'bold'),
            fg='white',
            bg='#1e3c72',
            pady=15
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Advanced Weather Application with Machine Learning",
            font=('Arial', 12),
            fg='#bae6fd',
            bg='#1e3c72'
        )
        subtitle_label.pack()
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f0f2f6')
        content_frame.pack(fill='both', expand=True, padx=30, pady=10)
        
        # Features Frame
        features_frame = tk.LabelFrame(
            content_frame,
            text="✨ Features",
            font=('Arial', 11, 'bold'),
            bg='#ffffff',
            fg='#1e40af',
            relief='solid',
            borderwidth=2
        )
        features_frame.pack(fill='x', pady=(0, 20))
        
        features_text = """
• Real-time weather from multiple sources        • Machine Learning rain impact predictions
• Traffic congestion analysis                    • Accident probability forecasting  
• Environmental impact assessment                • Flood risk prediction
• 3-day detailed forecast                        • Interactive weather maps
"""
        
        features_label = tk.Label(
            features_frame,
            text=features_text,
            font=('Consolas', 10),
            justify='left',
            bg='#ffffff',
            fg='#374151',
            padx=10,
            pady=10
        )
        features_label.pack()
        
        # Control Frame
        control_frame = tk.Frame(content_frame, bg='#f0f2f6')
        control_frame.pack(pady=20)
        
        # Launch button
        self.launch_btn = tk.Button(
            control_frame,
            text="🚀 Launch Application",
            font=('Arial', 13, 'bold'),
            bg='#10b981',
            fg='white',
            width=20,
            height=2,
            command=self.launch_app,
            cursor='hand2',
            activebackground='#0da271',
            relief='raised',
            bd=2
        )
        self.launch_btn.grid(row=0, column=0, padx=10, pady=5)
        
        # Browser button
        self.browser_btn = tk.Button(
            control_frame,
            text="🌐 Open in Browser",
            font=('Arial', 13),
            bg='#3b82f6',
            fg='white',
            width=20,
            height=2,
            command=self.open_browser,
            cursor='hand2',
            state='disabled',
            activebackground='#2563eb',
            relief='raised',
            bd=2
        )
        self.browser_btn.grid(row=0, column=1, padx=10, pady=5)
        
        # Exit button
        self.exit_btn = tk.Button(
            control_frame,
            text="❌ Exit",
            font=('Arial', 13),
            bg='#ef4444',
            fg='white',
            width=20,
            height=2,
            command=self.exit_app,
            cursor='hand2',
            activebackground='#dc2626',
            relief='raised',
            bd=2
        )
        self.exit_btn.grid(row=0, column=2, padx=10, pady=5)
        
        # Status Frame
        status_frame = tk.LabelFrame(
            content_frame,
            text="📊 Application Status",
            font=('Arial', 12, 'bold'),
            bg='#f0f2f6',
            fg='#1e40af',
            relief='solid',
            borderwidth=2
        )
        status_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        # Status text area with scrollbar
        self.status_text = scrolledtext.ScrolledText(
            status_frame,
            height=6,
            font=('Consolas', 10),
            bg='#1f2937',
            fg='#e5e7eb',
            insertbackground='white',
            wrap='word',
            relief='sunken',
            bd=2
        )
        self.status_text.pack(fill='both', expand=True, padx=10, pady=10)
        self.status_text.insert('end', '✅ Application launcher ready\n')
        self.status_text.insert('end', '👉 Click "Launch Application" to start\n')
        self.status_text.config(state='disabled')
        
        # Progress bar
        self.progress = ttk.Progressbar(
            status_frame,
            mode='indeterminate',
            length=300
        )
        self.progress.pack(pady=(0, 10))
        
        # URL Frame
        url_frame = tk.Frame(content_frame, bg='#f0f2f6')
        url_frame.pack(fill='x', pady=(0, 15))
        
        url_label = tk.Label(
            url_frame,
            text="🔗 Application URL:",
            font=('Arial', 11, 'bold'),
            bg='#f0f2f6',
            fg='#374151'
        )
        url_label.pack(side='left', padx=(0, 10))
        
        self.url_text = tk.Entry(
            url_frame,
            font=('Consolas', 10),
            bg='white',
            fg='#1e40af',
            width=40,
            relief='sunken',
            bd=2
        )
        self.url_text.pack(side='left')
        self.url_text.insert(0, 'http://localhost:8501')
        self.url_text.config(state='readonly')
        
        copy_btn = tk.Button(
            url_frame,
            text="📋 Copy",
            font=('Arial', 9),
            bg='#6b7280',
            fg='white',
            command=self.copy_url,
            cursor='hand2'
        )
        copy_btn.pack(side='left', padx=(10, 0))
        
        # Instructions Frame
        instructions_frame = tk.LabelFrame(
            content_frame,
            text="📖 Instructions",
            font=('Arial', 11, 'bold'),
            bg='#f0f2f6',
            fg='#1e40af',
            relief='solid',
            borderwidth=2
        )
        instructions_frame.pack(fill='x', pady=(0, 10))
        
        instructions = """
1. Click 'Launch Application' to start the server
2. Wait for 'Server started successfully' message (takes 10-15 seconds)
3. Click 'Open in Browser' to use the application
4. Application will be available at: http://localhost:8501
5. Keep this window open while using the application
6. Click 'Exit' when finished to close everything properly
"""
        
        instructions_label = tk.Label(
            instructions_frame,
            text=instructions,
            font=('Arial', 10),
            justify='left',
            bg='#f8fafc',
            fg='#6b7280',
            padx=10,
            pady=10
        )
        instructions_label.pack()
        
        # Footer
        footer_frame = tk.Frame(self.root, bg='#1e3c72')
        footer_frame.pack(fill='x', side='bottom')
        
        footer_label = tk.Label(
            footer_frame,
            text="Rain Impact Analyzer © 2024 | Powered by Streamlit & Machine Learning",
            font=('Arial', 9),
            fg='#bae6fd',
            bg='#1e3c72',
            pady=8
        )
        footer_label.pack()
    
    def log_message(self, message, message_type='info'):
        """Add message to status text with color coding"""
        colors = {
            'info': '#e5e7eb',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444'
        }
        
        color = colors.get(message_type, '#e5e7eb')
        
        self.status_text.config(state='normal')
        self.status_text.insert('end', f"{message}\n", message_type)
        self.status_text.tag_config(message_type, foreground=color)
        self.status_text.see('end')
        self.status_text.config(state='disabled')
        self.root.update()
    
    def launch_app(self):
        """Launch Streamlit application"""
        self.launch_btn.config(state='disabled', text="⏳ Starting...", bg='#6b7280')
        self.log_message("🚀 Starting Rain Impact Analyzer...", 'info')
        self.progress.start(10)
        
        # Start Streamlit in separate thread
        thread = threading.Thread(target=self.start_streamlit, daemon=True)
        thread.start()
        
        # Enable browser button after delay
        self.root.after(8000, self.enable_browser_button)
    
    def start_streamlit(self):
        """Start Streamlit server"""
        try:
            # Change to script directory
            os.chdir(os.path.dirname(os.path.abspath(__file__)))
            
            self.log_message("📂 Loading application files...", 'info')
            self.log_message("⚙️ Initializing machine learning models...", 'info')
            
            # Start Streamlit with specific options
            self.process = subprocess.Popen(
                ['streamlit', 'run', 'app.py', 
                 '--server.headless', 'true',
                 '--server.address', 'localhost',
                 '--server.port', '8501',
                 '--browser.serverAddress', 'localhost'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            self.log_message("✅ Server process started", 'success')
            self.log_message("⏳ Server is initializing...", 'info')
            self.log_message("📡 Waiting for server to be ready...", 'info')
            
            # Read output
            for line in self.process.stdout:
                if "Network URL" in line:
                    self.log_message("🌐 Network URL detected", 'success')
                elif "Local URL" in line:
                    self.log_message("✅ Server started successfully!", 'success')
                    self.log_message("👉 Application is ready to use!", 'success')
                    self.progress.stop()
                    break
                elif "error" in line.lower() or "failed" in line.lower():
                    self.log_message(f"⚠️ {line.strip()}", 'warning')
                    
        except Exception as e:
            self.log_message(f"❌ Error: {str(e)}", 'error')
            self.launch_btn.config(state='normal', text="🚀 Launch Application", bg='#10b981')
            self.progress.stop()
    
    def enable_browser_button(self):
        """Enable the open in browser button"""
        self.browser_btn.config(state='normal', bg='#3b82f6')
        self.log_message("🔗 Application URL: http://localhost:8501", 'success')
        self.log_message("👉 Click 'Open in Browser' to start using the application", 'info')
    
    def open_browser(self):
        """Open application in default browser"""
        self.log_message("🌐 Opening application in default browser...", 'info')
        webbrowser.open('http://localhost:8501')
        self.log_message("✅ Application opened in browser", 'success')
    
    def copy_url(self):
        """Copy URL to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append('http://localhost:8501')
        self.log_message("📋 URL copied to clipboard", 'success')
    
    def exit_app(self):
        """Exit the application"""
        self.log_message("🛑 Shutting down application...", 'warning')
        
        if self.process:
            self.log_message("⏳ Stopping server...", 'info')
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except:
                self.process.kill()
        
        self.log_message("✅ Application closed successfully", 'success')
        self.root.after(1000, self.root.quit)

def main():
    # Check if required packages are installed
    try:
        import streamlit
    except ImportError:
        print("Error: Streamlit is not installed!")
        print("Please install it using: pip install streamlit")
        input("Press Enter to exit...")
        return
    
    root = tk.Tk()
    app = AppLauncher(root)
    root.mainloop()

if __name__ == "__main__":
    main()