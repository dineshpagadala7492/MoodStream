import sys
import webbrowser
import requests
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QScrollArea, QFrame, QComboBox
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from youtube_search import YoutubeSearch


# ---------------- THREAD ----------------
class YoutubeMusicSearcher(QThread):
    finished = pyqtSignal(list)

    def __init__(self, query):
        super().__init__()
        self.query = query

    def run(self):
        try:
            results = YoutubeSearch(self.query, max_results=10).to_dict()
            songs = []
            for item in results:
                img = item.get("thumbnails", [""])[0]
                songs.append({
                    "title": item.get("title"),
                    "url": "https://www.youtube.com" + item.get("url_suffix"),
                    "image": img
                })
            self.finished.emit(songs)
        except:
            self.finished.emit([])


# ---------------- IMAGE LOADER ----------------
class ImageDownloader(QThread):
    finished = pyqtSignal(bytes)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            r = requests.get(self.url, timeout=5)
            self.finished.emit(r.content)
        except:
            self.finished.emit(b"")


# ---------------- SONG CARD ----------------
class SongWidget(QFrame):
    def __init__(self, title, url, image_url):
        super().__init__()
        self.url = url

        layout = QHBoxLayout()

        self.image = QLabel()
        self.image.setFixedSize(60, 60)

        self.title = QLabel(title)
        self.title.setStyleSheet("color:white;")

        btn = QPushButton("Play")
        btn.clicked.connect(lambda: webbrowser.open(self.url))

        layout.addWidget(self.image)
        layout.addWidget(self.title)
        layout.addWidget(btn)
        self.setLayout(layout)

        self.loader = ImageDownloader(image_url)
        self.loader.finished.connect(self.set_image)
        self.loader.start()

    def set_image(self, data):
        pix = QPixmap()
        pix.loadFromData(data)
        self.image.setPixmap(pix.scaled(60, 60))


# ---------------- MAIN WINDOW ----------------
class MoodStreamWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MoodStream")
        self.resize(600, 600)

        main = QWidget()
        layout = QVBoxLayout()

        title = QLabel("Describe Your Mood")
        title.setFont(QFont("Arial", 18))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        input_layout = QHBoxLayout()

        self.language_combo = QComboBox()
        self.language_combo.addItems(["English", "Hindi", "Telugu", "Malayalam", "Tamil", "Punjabi"])

        self.mood_input = QLineEdit()
        self.mood_input.setPlaceholderText("Type your mood...")

        btn = QPushButton("Discover")
        btn.clicked.connect(self.map_mood)

        input_layout.addWidget(self.language_combo)
        input_layout.addWidget(self.mood_input)
        input_layout.addWidget(btn)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.scroll = QScrollArea()
        self.container = QWidget()
        self.results_layout = QVBoxLayout()
        self.container.setLayout(self.results_layout)
        self.scroll.setWidget(self.container)
        self.scroll.setWidgetResizable(True)

        layout.addWidget(title)
        layout.addLayout(input_layout)
        layout.addWidget(self.status_label)
        layout.addWidget(self.scroll)

        main.setLayout(layout)
        self.setCentralWidget(main)

    # ---------------- CLEAR ----------------
    def clear_results(self):
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ---------------- FIXED LOGIC ----------------
    def map_mood(self):
        text = self.mood_input.text().lower().strip()
        if not text:
            return

        neg_words = ["not", "no", "never"]
        is_neg = any(word in text for word in neg_words)

        tired = tired = ["tired", "sleep", "sleepy", "exhaust", "exhausted","drained", "fatigue", "burnout", "sluggish", "weak"]
        happy = ["happy", "joy", "joyful", "awesome", "great","amazing", "fantastic", "good", "excited","cheerful", "smile", "fun"]
        sad = ["sad", "cry", "low", "depressed", "depression","heartbroken", "heart break", "broken", "upset","lonely", "down", "gloomy", "miserable", "hurt"]
        stress = ["stress", "stressed", "anxious", "anxiety","panic", "pressure", "worried", "tension"]
        energetic = ["energetic", "energy", "active", "hype","pumped", "workout", "gym", "motivated"]

        category = "unknown"

        # 🔥 Negation-aware logic
        if any(w in text for w in tired):
            category = "energetic" if is_neg else "tired"

        elif any(w in text for w in happy):
            category = "sad" if is_neg else "happy"

        elif any(w in text for w in sad):
            category = "happy" if is_neg else "sad"

        elif any(w in text for w in stress):
            category = "calm" if is_neg else "stressed"

        elif any(w in text for w in energetic):
            category = "tired" if is_neg else "energetic"

        self.clear_results()

        if category == "unknown":
            self.status_label.setText("Try words like happy, sad, tired...")
            return

        self.status_label.setText(f"Detected: {category}")

        mood_query_map = {
            "stressed": "relaxing calming lofi",
            "happy": "happy upbeat",
            "sad": "sad emotional heartbreak",
            "tired": "sleep ambient calming",
            "energetic": "gym workout energetic",
            "calm": "peaceful calm instrumental"
        }

        lang = self.language_combo.currentText()
        search_query = f"top {lang} {mood_query_map.get(category, category)} songs"

        self.search_thread = YoutubeMusicSearcher(search_query)
        self.search_thread.finished.connect(self.populate_results)
        self.search_thread.start()

    # ---------------- SHOW RESULTS ----------------
    def populate_results(self, songs):
        if not songs:
            self.status_label.setText("No results found")
            return

        for s in songs:
            widget = SongWidget(s["title"], s["url"], s["image"])
            self.results_layout.addWidget(widget)


# ---------------- RUN ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MoodStreamWindow()
    window.show()
    sys.exit(app.exec())