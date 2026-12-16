import threading  # ייבוא ספריית התהליכונים להרצת שני השרתים במקביל
from database import DatabaseManager  # ייבוא מחלקת מסד הנתונים
from socket_server import SocketServer  # ייבוא מחלקת שרת הסוקטים
from web_server import WebServer  # ייבוא מחלקת שרת ה-Web


class ServerApplication:  # מחלקה ראשית המנהלת את מחזור החיים של השרת כולו
    def __init__(self):  # בנאי שיוצר ומחבר בין כל חלקי המערכת (Composition)
        self.db_manager = DatabaseManager()  # יצירת מופע יחיד של מנהל מסד הנתונים
        self.socket_server = SocketServer(self.db_manager, host='127.0.0.1', port=12345)  # הזרקת מסד הנתונים לשרת הסוקטים
        self.web_server = WebServer(self.db_manager, port=5000)  # הזרקת אותו מסד נתונים לשרת הפלאסק

    def start(self):  # מתודה להפעלת המערכת כולה
        # יצירת תהליכון רקע עבור שרת הסוקטים כי הוא מכיל לולאה אינסופית (while True)
        # daemon=True מבטיח שכאשר אסגור את התוכנית הראשית, תהליכון הסוקטים ייסגר אוטומטית איתה
        socket_thread = threading.Thread(target=self.socket_server.start, daemon=True)
        socket_thread.start()  # התחלת ההאזנה של שרת הסוקטים ברקע

        self.web_server.run()  # הפעלת שרת הפלאסק בתהליכון הראשי


if __name__ == '__main__':  # נקודת הכניסה של התוכנית (מתבצע רק כשמריצים ישירות את main.py)
    app = ServerApplication()  # יצירת אובייקט האפליקציה הראשית
    app.start()  # הפעלת השרתים

