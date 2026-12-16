from flask import Flask, jsonify, request  # ייבוא רכיבי Flask ליצירת שרת Web, קריאת בקשות והחזרת JSON
from flask_cors import CORS  # ייבוא ספרייה המאפשרת לדפדפן לשלוח בקשות לשרת מפורט או כתובת שונים


class WebServer:  # הגדרת מחלקה לניהול ממשק ה-API מול דפי האתר (HTML/JS)
    def __init__(self, db_manager, port=5000):  # בנאי המקבל את מנהל מסד הנתונים ואת פורט הריצה
        self.db = db_manager  # שמירת אובייקט מסד הנתונים
        self.port = port  # שמירת הפורט (ברירת מחדל 5000)
        self.app = Flask(__name__)  # יצירת מופע (אובייקט) של אפליקציית פלאסק בתוך המחלקה
        CORS(self.app)  # הפעלת אבטחת CORS על האפליקציה
        self._register_routes()  # קריאה למתודה שמחברת את כתובות ה-URL למתודות של המחלקה

    def _register_routes(self):  # מתודה שמרכזת את כל נתיבי ה-API במקום אחד
        # add_url_rule מחליף את @app.route הרגיל כי אנחנו עובדים בתוך מחלקה ולא בפונקציות גלובליות
        self.app.add_url_rule('/api/register', view_func=self.register, methods=['POST'])
        self.app.add_url_rule('/api/login', view_func=self.login, methods=['POST'])
        self.app.add_url_rule('/api/forgot-password', view_func=self.forgot_password, methods=['POST'])
        self.app.add_url_rule('/api/verify-security-answers', view_func=self.verify_answers, methods=['POST'])
        self.app.add_url_rule('/api/update-password', view_func=self.update_password, methods=['POST'])
        self.app.add_url_rule('/api/users', view_func=self.get_users, methods=['GET'])
        self.app.add_url_rule('/api/delete/<username>', view_func=self.delete_user, methods=['POST'])

    def register(self):  # מתודה המטפלת בבקשת הרשמה מהאתר
        data = request.get_json()  # חילוץ נתוני ה-JSON שנשלחו מהדפדפן
        return jsonify(self.db.register_user(data))  # העברה למסד הנתונים והחזרת התשובה כ-JSON לדפדפן

    def login(self):  # מתודה המטפלת בבקשת התחברות מהאתר
        data = request.get_json()
        return jsonify(self.db.login_user(data.get('username'), data.get('password')))

    def forgot_password(self):  # מתודה המטפלת בשלב הראשון של שחזור סיסמה
        data = request.get_json()
        return jsonify(self.db.get_security_questions(data.get('username'), data.get('email')))

    def verify_answers(self):  # מתודה המטפלת בבדיקת התשובות לשאלות האבטחה
        data = request.get_json()
        return jsonify(self.db.verify_security_answers(
            data.get('username'), data.get('qA_id'), data.get('qA_ans'),
            data.get('qB_id'), data.get('qB_ans')
        ))

    def update_password(self):  # מתודה המטפלת בשמירת הסיסמה החדשה
        data = request.get_json()
        return jsonify(self.db.update_password(data.get('username'), data.get('newPassword')))

    def get_users(self):  # מתודה המחזירה את רשימת המשתמשים למסך הניהול
        return jsonify(self.db.get_all_users())

    def delete_user(self, username):  # מתודה המוחקת משתמש לפי השם שהתקבל בכתובת ה-URL
        return jsonify(self.db.delete_user(username))

    def run(self):  # מתודה להפעלת שרת האינטרנט של פלאסק
        # use_reloader=False מונע מפלאסק להריץ את הקוד פעמיים (מה שהיה גורם להתנגשות בשרת הסוקטים)
        self.app.run(port=self.port, debug=True, use_reloader=False)

