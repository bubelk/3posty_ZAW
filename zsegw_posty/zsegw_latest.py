import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox
from PyQt5.QtCore import Qt

BASE_URL = "https://zsegw.pl"

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZSEGW – 3 ostatnie posty")
        self.setMinimumSize(500, 250)

        layout = QVBoxLayout()
        layout.setSpacing(14)

        title_label = QLabel("3 ostatnie posty z ZSEGW")
        layout.addWidget(title_label, alignment=Qt.AlignCenter)

        self.post_labels = []
        for i in range(3):
            lbl = QLabel(self)
            lbl.setOpenExternalLinks(True)
            lbl.setTextInteractionFlags(Qt.TextBrowserInteraction)
            lbl.setWordWrap(True)
            layout.addWidget(lbl)
            self.post_labels.append(lbl)

        self.refresh_btn = QPushButton("Odśwież")
        self.refresh_btn.clicked.connect(self.fetch_posts)
        layout.addWidget(self.refresh_btn, alignment=Qt.AlignCenter)

        self.setLayout(layout)
        self.fetch_posts()

    def fetch_posts(self):
        try:
            self.refresh_btn.setEnabled(False)
            resp = requests.get(BASE_URL)
            soup = BeautifulSoup(resp.text, "html.parser")
            entries = soup.find_all("h2", class_="entry-title")
            posts = []
            for h2 in entries:
                a = h2.find("a", href=True)
                if a:
                    title = a.get_text(strip=True)
                    link = urljoin(BASE_URL, a["href"])
                    posts.append((title, link))
                if len(posts) >= 3:
                    break

            if not posts:
                raise ValueError("Nie znaleziono postów na stronie.")

            for i, lbl in enumerate(self.post_labels):
                if i < len(posts):
                    title, url = posts[i]
                    lbl.setText(f"{title} — <a href='{url}'>{url}</a>")
                else:
                    lbl.setText("(brak)")

        except Exception as e:
            QMessageBox.warning(self, "Błąd", f"Błąd podczas pobierania:\n{e}")
            for lbl in self.post_labels:
                lbl.setText("(błąd pobierania)")

        finally:
            self.refresh_btn.setEnabled(True)

def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
