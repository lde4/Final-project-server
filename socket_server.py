import socket  # ייבוא ספריית התקשורת ליצירת שרת TCP
import json  # ייבוא ספרייה להמרת מידע בין טקסט (JSON) למילון פייתון
import threading  # ייבוא ספרייה לניהול תהליכונים (Threads) כדי לטפל בכמה לקוחות במקביל


class SocketServer:  # הגדרת מחלקה לניהול תקשורת הסוקטים הישירה
    def __init__(self, db_manager, host='127.0.0.1', port=12345):  # בנאי המקבל מבחוץ את מנהל מסד הנתונים
        self.db = db_manager  # שמירת אובייקט מסד הנתונים כמאפיין (הזרקת תלויות)
        self.host = host  # שמירת כתובת ההאזנה
        self.port = port  # שמירת פורט ההאזנה

    def start(self):  # מתודה להפעלת השרת וכניסה ללולאת האזנה אינסופית
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # יצירת סוקט מסוג IPv4 ופרוטוקול TCP
        server_socket.bind((self.host, self.port))  # קשירת הסוקט לכתובת ולפורט שהוגדרו
        server_socket.listen(5)  # הכנסת השרת למצב האזנה (עד 5 לקוחות בתור המתנה בו-זמנית)
        print(f"שרת הסוקטים רץ ומקשיב בכתובת {self.host}:{self.port}...")

        while True:  # לולאה אינסופית שממתינה לחיבורים נכנסים כל עוד השרת פעיל
            client_conn, _ = server_socket.accept()  # עצירת הלולאה עד שלקוח מתחבר; מחזירה צינור תקשורת (client_conn) וכתובת (שמתעלמים ממנה בעזרת _)
            # פתיחת תהליכון (Thread) נפרד לכל לקוח כדי ששרת הסוקטים לא ייחסם בזמן טיפול בבקשה
            client_thread = threading.Thread(target=self._handle_client, args=(client_conn,))
            client_thread.start()  # הפעלת התהליכון ברקע

    def _handle_client(self, conn):  # מתודה פנימית המטפלת בבקשה של לקוח בודד
        try:
            raw_data = conn.recv(4096)  # קריאת המידע שנשלח מהלקוח (עד 4096 בתים)
            if not raw_data:  # אם הלקוח התנתק בלי לשלוח כלום, יוצאים מהפונקציה
                return

            request_json = json.loads(raw_data.decode('utf-8'))  # פענוח הביטים לטקסט והמרת ה-JSON למילון פייתון
            action = request_json.get('action')  # שליפת סוג הפעולה המבוקשת (למשל 'register')
            user_data = request_json.get('data')  # שליפת נתוני המשתמש שנשלחו

            if action == 'register':  # בדיקה האם הפעולה היא הרשמה
                response = self.db.register_user(user_data)  # העברת הטיפול למחלקת מסד הנתונים וקבלת תשובה
            else:
                response = {'success': False, 'message': 'Unknown action'}  # החזרת שגיאה אם נשלחה פקודה לא מוכרת

            conn.sendall(json.dumps(response).encode('utf-8'))  # המרת התשובה חזרה ל-JSON, קידוד לביטים ושליחה ללקוח
        except Exception as e:
            print(f"שגיאה בטיפול בסוקט: {e}")
        finally:
            conn.close()  # סגירת החיבור מול הלקוח הספציפי בסיום הטיפול

