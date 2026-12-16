import random  # ייבוא ספרייה להגרלת שאלות אבטחה באקראי
from datetime import datetime  # ייבוא ספרייה לשליפת התאריך והשעה הנוכחיים עבור תיעוד התחברות
import pymysql  # ייבוא ספריית החיבור מפייתון למסד הנתונים MySQL


class DatabaseManager:  # הגדרת מחלקה שמרכזת את כל הפעולות מול מסד הנתונים
    def __init__(self, host='127.0.0.1', user='root', password='1234', database='lmap_db'):  # בנאי (Constructor) שמאתחל את הגדרות החיבור
        self.config = {  # שמירת פרטי ההתחברות כמילון בתוך האובייקט (self) כדי לא לחזור עליהם בכל פונקציה
            'host': host,
            'user': user,
            'password': password,
            'database': database,
            'charset': 'utf8mb4',  # תמיכה מלאה בעברית ובסימנים מיוחדים
            'cursorclass': pymysql.cursors.DictCursor  # החזרת תוצאות השאילתה כמילון (מפתח: ערך) ולא כרשימה רגילה
        }
        # שמירת מאגר שאלות האבטחה כמאפיין של המחלקה
        self.all_questions = [
            {'id': 'q1', 'text': "What was the name of your first pet?"},
            {'id': 'q2', 'text': "In what city were you born?"},
            {'id': 'q3', 'text': "What was the name of your primary school?"},
            {'id': 'q4', 'text': "What is your favorite food?"},
            {'id': 'q5', 'text': "What is the name of your paternal grandfather?"},
            {'id': 'q6', 'text': "What is your mother's maiden name?"}
        ]

    def _get_connection(self):  # מתודה פנימית (הקו התחתון מסמן שהיא לשימוש פנימי של המחלקה בלבד)
        return pymysql.connect(**self.config)  # פתיחת חיבור חדש למסד הנתונים באמצעות פירוק מילון ההגדרות (**)

    def register_user(self, user_data):  # מתודה לרישום משתמש חדש (משרתת גם את הסוקטים וגם את ה-Web)
        username = user_data.get('username')  # שליפת שם המשתמש מתוך המילון שהתקבל
        db = self._get_connection()  # פתיחת חיבור למסד הנתונים
        try:  # פתיחת בלוק הגנה למניעת קריסת השרת במקרה של שגיאת SQL
            with db.cursor() as cursor:  # יצירת סמן (Cursor) לביצוע פקודות SQL שנסגר אוטומטית בסיום
                cursor.execute("SELECT id FROM users WHERE username = %s", (username,))  # בדיקה אם שם המשתמש כבר קיים (שימוש ב-%s מונע הזרקת SQL)
                if cursor.fetchone():  # אם נמצאה שורה תואמת, סימן שהמשתמש תפוס
                    return {'success': False, 'message': 'שם המשתמש כבר תפוס במערכת!'}

                # הכנת שאילתת הכנסת הנתונים לטבלה
                sql = """INSERT INTO users (username, email, password, ans1, ans2, ans3, ans4, ans5, ans6, is_admin) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
                cursor.execute(sql, (  # הרצת השאילתה עם הערכים של המשתמש
                    username, user_data.get('email'), user_data.get('password'),
                    user_data.get('ans1'), user_data.get('ans2'), user_data.get('ans3'),
                    user_data.get('ans4'), user_data.get('ans5'), user_data.get('ans6'),
                    username.lower() == 'admin'  # בדיקה בוליאנית: מחזיר True רק אם שם המשתמש הוא admin
                ))
                db.commit()  # שמירה סופית של השינויים במסד הנתונים (חובה בפעולות שינוי נתונים)
                return {'success': True}
        except Exception as e:  # תפיסת שגיאה במידה והייתה תקלה במסד הנתונים
            return {'success': False, 'message': f'Database error: {e}'}
        finally:  # בלוק שתמיד מתבצע בסוף (גם אם הייתה הצלחה וגם אם הייתה שגיאה)
            db.close()  # סגירת החיבור למסד הנתונים כדי לא להעמיס על הזיכרון

    def login_user(self, username, password):  # מתודה לאימות פרטי התחברות ועדכון זמן כניסה
        db = self._get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))  # שליפת כל פרטי המשתמש מהטבלה
                found_user = cursor.fetchone()  # שמירת רשומת המשתמש במשתנה

                if not found_user:  # אם לא נמצא משתמש כזה
                    return {'success': False, 'message': 'שם המשתמש אינו קיים במערכת!'}
                if found_user['password'] != password:  # השוואת הסיסמה השמורה לסיסמה שהוקלדה
                    return {'success': False, 'message': 'הסיסמה שהוקלדה שגויה!'}

                now_str = datetime.now().strftime("%d/%m/%Y , %H:%M")  # עיצוב התאריך והשעה הנוכחיים למחרוזת קריאה
                cursor.execute("UPDATE users SET last_login = %s WHERE username = %s", (now_str, username))  # עדכון זמן ההתחברות האחרון בטבלה
                db.commit()  # שמירת העדכון
                return {'success': True, 'username': username}
        except Exception as e:
            return {'success': False, 'message': f'Database error: {e}'}
        finally:
            db.close()

    def get_security_questions(self, username, email):  # מתודה לאימות מייל ושליפת 2 שאלות אבטחה אקראיות
        db = self._get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                found_user = cursor.fetchone()

                if not found_user:
                    return {'success': False, 'message': 'שם המשתמש אינו קיים במערכת!'}
                if found_user['email'].lower() != email.lower():  # השוואת מיילים ללא תלות באותיות גדולות/קטנות
                    return {'success': False, 'message': 'כתובת האימייל אינה תואמת למשתמש זה!'}

            lucky_questions = random.sample(self.all_questions, 2)  # הגרלת 2 שאלות שונות מתוך ה-6 ללא חזרות
            return {
                'success': True,
                'questionA_id': lucky_questions[0]['id'],
                'questionA_text': lucky_questions[0]['text'],
                'questionB_id': lucky_questions[1]['id'],
                'questionB_text': lucky_questions[1]['text']
            }
        except Exception as e:
            return {'success': False, 'message': f'Database error: {e}'}
        finally:
            db.close()

    def verify_security_answers(self, username, qA_id, qA_ans, qB_id, qB_ans):  # מתודה לבדיקת נכונות התשובות לשאלות האבטחה
        db = self._get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                found_user = cursor.fetchone()

                if not found_user:
                    return {'success': False, 'message': 'משתמש זה לא נמצא!'}

                # מילון הממפה בין מזהה השאלה (q1) לשם העמודה בטבלה (ans1)
                id_to_field = {'q1': 'ans1', 'q2': 'ans2', 'q3': 'ans3', 'q4': 'ans4', 'q5': 'ans5', 'q6': 'ans6'}
                # בדיקה ששתי התשובות שהוזנו זהות לתשובות השמורות במסד הנתונים
                if qA_ans == found_user.get(id_to_field.get(qA_id)) and qB_ans == found_user.get(id_to_field.get(qB_id)):
                    return {'success': True}

                return {'success': False, 'message': 'אחת או יותר מהתשובות לשאלות האבטחה שגויה!'}
        except Exception as e:
            return {'success': False, 'message': f'Database error: {e}'}
        finally:
            db.close()

    def update_password(self, username, new_password):  # מתודה לעדכון סיסמה חדשה לאחר שחזור
        db = self._get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("UPDATE users SET password = %s WHERE username = %s", (new_password, username))  # עדכון עמודת הסיסמה
                db.commit()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': f'Database error: {e}'}
        finally:
            db.close()

    def get_all_users(self):  # מתודה לשליפת רשימת כל המשתמשים עבור מסך הניהול (Admin)
        db = self._get_connection()
        try:
            with db.cursor() as cursor:
                # שליפת שדות נבחרים בלבד (ללא סיסמאות) ושינוי שמות העמודות להתאמה ל-JavaScript
                cursor.execute("SELECT username, email, is_admin as isAdmin, last_login as lastLogin FROM users")
                return cursor.fetchall()  # החזרת רשימה של כל השורות שנמצאו
        except Exception:
            return []  # החזרת רשימה ריקה במקרה של שגיאה כדי שהטבלה באתר לא תקרוס
        finally:
            db.close()

    def delete_user(self, username):  # מתודה למחיקת משתמש מהמערכת על ידי מנהל
        db = self._get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("DELETE FROM users WHERE username = %s", (username,))  # מחיקת השורה מהטבלה
                db.commit()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': f'Database error: {e}'}
        finally:
            db.close()

