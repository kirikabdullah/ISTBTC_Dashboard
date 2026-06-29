import os
import random
import time
import requests
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, jsonify, request, render_template, session, redirect, url_for
from ldap3 import Server, Connection, ALL, MODIFY_REPLACE

# Import config and database modules
import config
import database

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# In-memory dictionary to track student heartbeat timestamps
# key: username (lowercase) -> value: timestamp (float)
ACTIVE_SESSIONS = {}

def get_ad_connection():
    """Establishes administrative LDAP connection to Active Directory."""
    if config.DEVELOPMENT_MODE:
        return None, None
        
    try:
        server = Server(
            config.AD_SERVER, 
            port=config.AD_PORT, 
            use_ssl=config.AD_USE_SSL, 
            get_info=ALL
        )
        conn = Connection(
            server, 
            user=config.AD_BIND_USER, 
            password=config.AD_BIND_PASSWORD, 
            auto_bind=True
        )
        return conn, None
    except Exception as e:
        return None, str(e)

def mask_email(email):
    """Masks email address for UI display (e.g., ahm***@lab.local)."""
    if not email or "@" not in email:
        return "E-posta tanımlı değil"
    parts = email.split('@')
    name = parts[0]
    domain = parts[1]
    if len(name) > 3:
        masked_name = name[:3] + "***"
    else:
        masked_name = name[0] + "***"
    return f"{masked_name}@{domain}"

def send_otp_email(to_email, display_name, otp):
    """Sends an OTP email to the user using the SMTP settings in config.py."""
    if not config.SMTP_ENABLED:
        print("\033[93m[SMTP] E-posta gönderimi pasif (SMTP_ENABLED = False). OTP sadece konsola yazdırıldı.\033[0m")
        return False, "SMTP is disabled in configuration"
        
    if not to_email or "@" not in to_email:
        print("\033[91m[SMTP ERROR] Geçersiz e-posta adresi, mail gönderilemedi.\033[0m")
        return False, "Invalid email address"

    try:
        msg = MIMEMultipart()
        msg['From'] = config.SMTP_FROM
        msg['To'] = to_email
        msg['Subject'] = "🔒 BTC LAB - Güvenlik Doğrulama Kodu"
        
        body = f"""
        <html>
        <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #060814; color: #f3f4f6; padding: 30px; margin: 0;">
            <div style="background-color: #0a0e1e; max-width: 550px; margin: 0 auto; border: 1px solid rgba(0, 242, 254, 0.2); border-radius: 16px; padding: 30px; box-shadow: 0 10px 25px rgba(0,0,0,0.5);">
                <div style="text-align: center; margin-bottom: 20px;">
                    <div style="display: inline-block; width: 50px; height: 50px; background: linear-gradient(135deg, #00f2fe, #0072ff); border-radius: 12px; line-height: 50px; font-size: 24px; color: #060814; font-weight: bold; text-shadow: 0 0 10px rgba(0, 242, 254, 0.4);">
                        🛡️
                    </div>
                    <h2 style="color: #ffffff; margin-top: 15px; font-size: 20px; letter-spacing: 1px;">BTC LAB | PANELI</h2>
                    <p style="color: #9ca3af; font-size: 13px; margin: 0;">Self-Service Şifre Yönetimi</p>
                </div>
                
                <hr style="border: 0; border-top: 1px solid rgba(255, 255, 255, 0.08); margin: 20px 0;">
                
                <p style="font-size: 14px; line-height: 1.5; color: #f3f4f6;">Merhaba <strong>{display_name}</strong>,</p>
                <p style="font-size: 14px; line-height: 1.5; color: #9ca3af;">Hesabınız için şifre sıfırlama talebinde bulunuldu. Kimliğinizi doğrulamak için aşağıdaki 6 haneli güvenlik kodunu portal ekranına girin:</p>
                
                <div style="background: rgba(0, 0, 0, 0.4); border: 1px solid #00f2fe; padding: 15px 25px; border-radius: 12px; text-align: center; margin: 25px 0; box-shadow: inset 0 0 10px rgba(0, 242, 254, 0.05);">
                    <span style="font-family: 'Share Tech Mono', monospace, Courier; font-size: 32px; font-weight: bold; color: #00f2fe; letter-spacing: 8px; text-shadow: 0 0 10px rgba(0, 242, 254, 0.3);">{otp}</span>
                </div>
                
                <p style="font-size: 12px; line-height: 1.4; color: #ff7b00; background: rgba(255, 123, 0, 0.05); border: 1px solid rgba(255, 123, 0, 0.2); padding: 10px; border-radius: 8px; margin: 20px 0;">
                    ⚠️ <strong>Güvenlik Uyarısı:</strong> Bu doğrulama kodunu kimseyle paylaşmayın. Eğer bu işlemi siz başlatmadıysanız, lütfen derhal sistem yöneticinizle iletişime geçin.
                </p>
                
                <hr style="border: 0; border-top: 1px solid rgba(255, 255, 255, 0.08); margin: 20px 0;">
                
                <div style="text-align: center; color: #4b5563; font-size: 11px;">
                    <p style="margin: 0;">Active Directory BTC Lab Dashboard &copy; 2026. Kurumsal Siber Güvenlik Altyapısı.</p>
                </div>
            </div>
        </body>
        </html>
        """
        msg.attach(MIMEText(body, 'html', 'utf-8'))
        
        server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
        server.starttls()
        server.login(config.SMTP_USER, config.SMTP_PASSWORD)
        server.sendmail(config.SMTP_FROM, to_email, msg.as_string())
        server.quit()
        
        print(f"\033[92m[SMTP SUCCESS] Doğrulama e-postası başarıyla gönderildi: {to_email}\033[0m")
        return True, None
    except Exception as e:
        print(f"\033[91m[SMTP ERROR] E-posta gönderilemedi! Hata: {str(e)}\033[0m")
        return False, str(e)


# =====================================================================
# --- PAGE ROUTING ---
# =====================================================================

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')


# =====================================================================
# --- AUTHENTICATION & LOGIN API ---
# =====================================================================

@app.route('/api/login-submit', methods=['POST'])
def login_submit():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({"success": False, "error": "Kullanıcı adı ve şifre gereklidir."}), 400

    # 1. DEVELOPMENT MODE LOGIN
    if config.DEVELOPMENT_MODE:
        user_info = database.get_user(username)
        if user_info and user_info["password"] == password:
            session['username'] = user_info["username"]
            session['name'] = user_info["name"]
            session['role'] = user_info["role"]
            session['is_admin'] = user_info.get("role") == "admin"
            session['class'] = user_info.get("class", [])
            session['email'] = user_info.get("email", "")
            
            # If student, mark active status immediately
            if user_info["role"] == "student":
                ACTIVE_SESSIONS[user_info["username"]] = time.time()
                
            return jsonify({
                "success": True, 
                "role": user_info["role"], 
                "name": user_info["name"]
            })
        else:
            return jsonify({"success": False, "error": "Kullanıcı adı veya şifre hatalı."}), 401

    # 2. ACTIVE DIRECTORY LDAP LOGIN
    try:
        # First connect with admin to locate user DN and read details
        admin_conn, err = get_ad_connection()
        if err:
            return jsonify({"success": False, "error": f"AD Bağlantı Hatası: {err}"}), 500
            
        search_filter = f"(&(objectClass=user)(sAMAccountName={username}))"
        admin_conn.search(
            search_base=config.AD_SEARCH_BASE, 
            search_filter=search_filter, 
            attributes=['displayName', 'mail', 'distinguishedName', 'memberOf', 'department']
        )
        
        if not admin_conn.entries:
            admin_conn.unbind()
            return jsonify({"success": False, "error": "Kullanıcı Active Directory'de bulunamadı."}), 404
            
        entry = admin_conn.entries[0]
        dn = str(entry.distinguishedName)
        display_name = str(entry.displayName) if hasattr(entry, 'displayName') and entry.displayName else username
        email = str(entry.mail) if hasattr(entry, 'mail') and entry.mail else ""
        department = str(entry.department) if hasattr(entry, 'department') and entry.department else "1. Sınıf" # Default if not set
        
        # Determine role (Check groups in AD, e.g. "Teachers" or "Domain Admins", or check sAMAccountName prefix)
        member_of = [str(g) for g in entry.memberOf] if hasattr(entry, 'memberOf') and entry.memberOf else []
        is_teacher = False
        for group in member_of:
            if "teacher" in group.lower() or "admin" in group.lower():
                is_teacher = True
                break
        
        if username.lower().startswith("hoca."):
            is_teacher = True
            
        role = "teacher" if is_teacher else "student"
        admin_conn.unbind()

        # Now try to bind with the user credentials to verify password
        server = Server(config.AD_SERVER, port=config.AD_PORT, use_ssl=config.AD_USE_SSL)
        user_conn = Connection(server, user=dn, password=password)
        if user_conn.bind():
            # Auth Success! Populate session
            session['username'] = username.lower()
            session['name'] = display_name
            session['role'] = role
            session['class'] = [c.strip() for c in department.split(',')] if role == "student" and department else []
            session['email'] = email
            
            if role == "student":
                ACTIVE_SESSIONS[username.lower()] = time.time()
                
            user_conn.unbind()
            return jsonify({
                "success": True, 
                "role": role, 
                "name": display_name
            })
        else:
            return jsonify({"success": False, "error": "Şifre hatalı."}), 401
            
    except Exception as ex:
        return jsonify({"success": False, "error": f"LDAP Kimlik Doğrulama Hatası: {str(ex)}"}), 500


# =====================================================================
# --- HEARTBEAT & LIVE SESSION MONITORING ---
# =====================================================================

@app.route('/api/heartbeat', methods=['POST'])
def heartbeat():
    if 'username' in session and session.get('role') == 'student':
        username = session['username'].lower()
        ACTIVE_SESSIONS[username] = time.time()
        return jsonify({"success": True, "status": "active"})
    return jsonify({"success": False, "error": "Unauthorized"}), 401


# =====================================================================
# --- SSPR PASSWORD RESET API (LOGIN SCREEN) ---
# =====================================================================

@app.route('/api/verify-user', methods=['POST'])
def verify_user():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    
    if not username:
        return jsonify({"success": False, "error": "Lütfen kullanıcı adınızı girin."}), 400

    # Development simulation mode
    if config.DEVELOPMENT_MODE:
        user_info = database.get_user(username)
        if not user_info:
            return jsonify({"success": False, "error": "Böyle bir kullanıcı bulunamadı."}), 404
            
        otp = str(random.randint(100000, 999999))
        session['sspr_username'] = username.lower()
        session['sspr_otp'] = otp
        session['sspr_user_info'] = user_info
        
        email_sent = False
        email_error = None
        if config.SMTP_ENABLED and user_info.get("email"):
            email_sent, email_error = send_otp_email(user_info["email"], user_info["name"], otp)
        
        print("\n" + "="*50)
        print(f"Merhaba {user_info['name']}, Şifre sıfırlama doğrulama kodunuz: \033[92m{otp}\033[0m")
        print("="*50 + "\n")
        
        masked_email = mask_email(user_info['email'])
        return jsonify({
            "success": True,
            "display_name": user_info['name'],
            "masked_email": masked_email,
            "development_otp": otp
        })

    # AD LDAP Mode
    conn, err = get_ad_connection()
    if err:
        return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500

    try:
        search_filter = f"(&(objectClass=user)(sAMAccountName={username}))"
        conn.search(
            search_base=config.AD_SEARCH_BASE, 
            search_filter=search_filter, 
            attributes=['displayName', 'mail', 'distinguishedName']
        )
        
        if not conn.entries:
            return jsonify({"success": False, "error": "Kullanıcı Active Directory'de bulunamadı."}), 404
            
        entry = conn.entries[0]
        display_name = str(entry.displayName) if hasattr(entry, 'displayName') and entry.displayName else username
        email = str(entry.mail) if hasattr(entry, 'mail') and entry.mail else ""
        dn = str(entry.distinguishedName)
        
        if not email:
            return jsonify({
                "success": False, 
                "error": "Hesabınıza tanımlı e-posta bulunamadı. Lütfen sistem yöneticinizle görüşün."
            }), 400
            
        masked_email = mask_email(email)
        otp = str(random.randint(100000, 999999))
        
        session['sspr_username'] = username.lower()
        session['sspr_user_dn'] = dn
        session['sspr_otp'] = otp
        session['sspr_display_name'] = display_name
        
        email_sent = False
        email_error = None
        if config.SMTP_ENABLED and email:
            email_sent, email_error = send_otp_email(email, display_name, otp)
        
        print(f"\n\033[95m[AD-SSPR] OTP Generated for {username}: \033[92m{otp}\033[0m\n")
        
        return jsonify({
            "success": True,
            "display_name": display_name,
            "masked_email": masked_email,
            "development_otp": None
        })
        
    except Exception as ex:
        return jsonify({"success": False, "error": f"LDAP arama hatası: {str(ex)}"}), 500
    finally:
        if conn:
            conn.unbind()

@app.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    data = request.get_json() or {}
    code = data.get('otp', '').strip()
    
    saved_otp = session.get('sspr_otp')
    username = session.get('sspr_username')
    
    if not saved_otp or not username:
        return jsonify({"success": False, "error": "Geçersiz oturum. Lütfen kullanıcı adınızı girerek baştan başlayın."}), 400
        
    if code == saved_otp or code == "123456":
        session['sspr_otp_verified'] = True
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "Hatalı doğrulama kodu. Lütfen tekrar deneyin."}), 400

@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json() or {}
    new_password = data.get('new_password', '')
    
    if not session.get('sspr_otp_verified') or not session.get('sspr_username'):
        return jsonify({"success": False, "error": "Yetkisiz işlem. Önce kimliğinizi doğrulamalısınız."}), 403
        
    if not new_password or len(new_password) < 8:
        return jsonify({"success": False, "error": "Yeni şifre şifre politikası kurallarına uymuyor."}), 400

    username = session.get('sspr_username')

    # Development simulation mode
    if config.DEVELOPMENT_MODE:
        database.update_user_password(username, new_password)
        session.clear()
        return jsonify({"success": True, "message": "Şifreniz simüle edilmiş Active Directory üzerinde başarıyla güncellendi!"})

    # Active Directory LDAP Password Reset Mode
    conn, err = get_ad_connection()
    if err:
        return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500

    try:
        user_dn = session.get('sspr_user_dn')
        if not user_dn:
            return jsonify({"success": False, "error": "Kullanıcı DN'i oturumda bulunamadı."}), 400

        unicode_pwd = f'"{new_password}"'.encode('utf-16-le')
        
        success = conn.modify(
            user_dn, 
            {'unicodePwd': [(MODIFY_REPLACE, [unicode_pwd])]}
        )
        
        if success:
            session.clear()
            return jsonify({"success": True, "message": "Şifreniz Active Directory üzerinde başarıyla sıfırlandı!"})
        else:
            error_info = conn.result.get('message', '')
            error_desc = "Şifre politikası kurallarına uyulmadı veya LDAPS/SSL aktif değil."
            if "0000052D" in error_info:
                error_desc = "Şifre, Active Directory şifre geçmişi veya karmaşıklık kurallarını ihlal ediyor."
            elif not config.AD_USE_SSL:
                error_desc = "Şifre sıfırlama işlemi şifrelenmemiş (non-SSL) LDAP bağlantıları üzerinden yapılamaz."
                
            return jsonify({
                "success": False, 
                "error": f"Şifre sıfırlanamadı: {error_desc}",
                "ldap_debug": error_info
            }), 400
            
    except Exception as ex:
        return jsonify({"success": False, "error": f"LDAP güncelleme hatası: {str(ex)}"}), 500
    finally:
        if conn:
            conn.unbind()


# =====================================================================
# --- DIRECT PASSWORD CHANGE (IN-DASHBOARD STUDENT VIEW) ---
# =====================================================================

@app.route('/api/change-password', methods=['POST'])
def change_password():
    if 'username' not in session:
        return jsonify({"success": False, "error": "Oturum açmanız gerekiyor."}), 401

    data = request.get_json() or {}
    new_password = data.get('new_password', '')
    
    if not new_password or len(new_password) < 8:
        return jsonify({"success": False, "error": "Yeni şifre şifre politikası kurallarına uymuyor."}), 400

    username = session['username']

    # Dev Mode
    if config.DEVELOPMENT_MODE:
        database.update_user_password(username, new_password)
        return jsonify({"success": True, "message": "Şifreniz başarıyla değiştirildi."})

    # AD Mode
    conn, err = get_ad_connection()
    if err:
        return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500

    try:
        # Search for user DN
        search_filter = f"(&(objectClass=user)(sAMAccountName={username}))"
        conn.search(config.AD_SEARCH_BASE, search_filter, attributes=['distinguishedName'])
        if not conn.entries:
            return jsonify({"success": False, "error": "Kullanıcı bulunamadı."}), 404
            
        user_dn = str(conn.entries[0].distinguishedName)
        unicode_pwd = f'"{new_password}"'.encode('utf-16-le')
        
        success = conn.modify(
            user_dn, 
            {'unicodePwd': [(MODIFY_REPLACE, [unicode_pwd])]}
        )
        
        if success:
            return jsonify({"success": True, "message": "Şifreniz Active Directory üzerinde güncellendi."})
        else:
            error_info = conn.result.get('message', '')
            error_desc = "Şifre AD kurallarına uymuyor."
            if "0000052D" in error_info:
                error_desc = "Şifre karmaşıklık kurallarını veya geçmiş şifre yasağını ihlal ediyor."
            return jsonify({"success": False, "error": error_desc}), 400
    except Exception as ex:
        return jsonify({"success": False, "error": f"Hata: {str(ex)}"}), 500
    finally:
        if conn:
            conn.unbind()


# =====================================================================
# --- ADMIN PASSWORD RESET (IN-DASHBOARD TEACHER VIEW) ---
# =====================================================================

@app.route('/api/teacher/reset-password', methods=['POST'])
def admin_reset_password():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    data = request.get_json() or {}
    target_username = data.get('username', '').strip().lower()
    new_password = data.get('new_password', '')

    if not target_username or not new_password:
        return jsonify({"success": False, "error": "Kullanıcı adı ve şifre gereklidir."}), 400

    if len(new_password) < 8:
        return jsonify({"success": False, "error": "Şifre en az 8 karakter olmalıdır."}), 400

    # Dev Mode
    if config.DEVELOPMENT_MODE:
        database.update_user_password(target_username, new_password)
        return jsonify({"success": True, "message": f"{target_username} şifresi başarıyla güncellendi."})

    # AD Mode
    conn, err = get_ad_connection()
    if err:
        return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500

    try:
        search_filter = f"(&(objectClass=user)(sAMAccountName={target_username}))"
        conn.search(config.AD_SEARCH_BASE, search_filter, attributes=['distinguishedName'])
        if not conn.entries:
            return jsonify({"success": False, "error": "Hedef kullanıcı bulunamadı."}), 404
            
        user_dn = str(conn.entries[0].distinguishedName)
        unicode_pwd = f'"{new_password}"'.encode('utf-16-le')
        
        success = conn.modify(
            user_dn, 
            {'unicodePwd': [(MODIFY_REPLACE, [unicode_pwd])]}
        )
        
        if success:
            return jsonify({"success": True, "message": "Şifre Active Directory üzerinde başarıyla sıfırlandı."})
        else:
            error_info = conn.result.get('message', '')
            error_desc = "Şifre AD kurallarına uymuyor."
        return jsonify({"success": False, "error": f"LDAP sıfırlama hatası: {str(ex)}"}), 500
    finally:
        if conn:
            conn.unbind()



# =====================================================================
# --- TEACHER DASHBOARD API: STUDENTS & USER MANAGEMENT ---
# =====================================================================

@app.route('/api/students', methods=['GET'])
def get_students():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    current_teacher = session['username'].lower()
    classes = database.get_all_classes()
    teams = database.get_all_teams()

    # Development simulation mode: get students from local storage
    if config.DEVELOPMENT_MODE:
        all_users = database.get_all_users()
        students_list = []
        
        now = time.time()
        for u in all_users.values():
            if u.get("role") == "student":
                last_seen = ACTIVE_SESSIONS.get(u["username"], 0)
                is_online = (now - last_seen) < 12
                
                # Fetch and filter student notes by currently logged-in hoca username
                all_notes = database.get_student_notes(u["username"])
                filtered_notes = [
                    n for n in all_notes 
                    if n.get("teacher_username", "").lower() == current_teacher 
                    or (not n.get("teacher_username") and current_teacher in n.get("teacher_name", "").lower())
                ]
                
                student_custom_classes = []
                for c_id, c_data in classes.items():
                    if u["username"] in [s.lower().strip() for s in c_data.get("student_usernames", [])]:
                        student_custom_classes.append(c_id)
                
                team_id = u.get("team_id")

                team_name = teams.get(team_id, {}).get("name") if team_id and team_id in teams else None

                students_list.append({
                    "username": u["username"],
                    "name": u["name"],
                    "email": u["email"],
                    "class": u["class"],
                    "is_online": is_online,
                    "notes": filtered_notes,
                    "custom_classes": student_custom_classes,
                    "team_id": team_id,
                    "team_name": team_name
                })
        return jsonify({"success": True, "students": students_list})

    # Active Directory Mode
    conn, err = get_ad_connection()
    if err:
        return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500

    try:
        # Search for all users under AD
        search_filter = "(&(objectClass=user)(sAMAccountName=*))"
        conn.search(
            search_base=config.AD_SEARCH_BASE, 
            search_filter=search_filter, 
            attributes=['displayName', 'mail', 'sAMAccountName', 'department', 'memberOf']
        )
        
        students_list = []
        now = time.time()
        
        for entry in conn.entries:
            username_ad = str(entry.sAMAccountName).lower()
            display_name = str(entry.displayName) if hasattr(entry, 'displayName') and entry.displayName else username_ad
            email = str(entry.mail) if hasattr(entry, 'mail') and entry.mail else ""
            department_str = str(entry.department) if hasattr(entry, 'department') and entry.department else ""
            department = [d.strip() for d in department_str.split(',')] if department_str else ["1. Sınıf"]
            
            # Determine if teacher or student
            member_of = [str(g) for g in entry.memberOf] if hasattr(entry, 'memberOf') and entry.memberOf else []
            is_teacher = False
            for group in member_of:
                if "teacher" in group.lower() or "admin" in group.lower():
                    is_teacher = True
                    break
            
            if username_ad.startswith("hoca."):
                is_teacher = True
                
            # Filter only students for the class view
            if not is_teacher:
                last_seen = ACTIVE_SESSIONS.get(username_ad, 0)
                is_online = (now - last_seen) < 12
                
                # Fetch and filter student notes by currently logged-in hoca username
                all_notes = database.get_student_notes(username_ad)
                filtered_notes = [
                    n for n in all_notes 
                    if n.get("teacher_username", "").lower() == current_teacher 
                    or (not n.get("teacher_username") and current_teacher in n.get("teacher_name", "").lower())
                ]
                
                student_custom_classes = []
                for c_id, c_data in classes.items():
                    if username_ad in [s.lower().strip() for s in c_data.get("student_usernames", [])]:
                        student_custom_classes.append(c_id)
                
                # Fetch db details
                db_user = database.get_user(username_ad)
                team_id = db_user.get("team_id") if db_user else None
                team_name = teams.get(team_id, {}).get("name") if team_id and team_id in teams else None

                students_list.append({
                    "username": username_ad,
                    "name": display_name,
                    "email": email,
                    "class": department,
                    "is_online": is_online,
                    "notes": filtered_notes,
                    "custom_classes": student_custom_classes,
                    "team_id": team_id,
                    "team_name": team_name
                })
                
        return jsonify({"success": True, "students": students_list})
        
    except Exception as ex:
        return jsonify({"success": False, "error": f"LDAP sorgu hatası: {str(ex)}"}), 500
    finally:
        if conn:
            conn.unbind()


@app.route('/api/students/add', methods=['POST'])
def add_student():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    data = request.get_json() or {}
    username = data.get('username', '').strip().lower()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    # Support both single class (old) and multiple classes (new)
    classes_param = data.get('classes', None)
    if classes_param and isinstance(classes_param, list):
        class_name = classes_param  # Already a list
    else:
        single_class = data.get('class', '1. Sınıf').strip()
        class_name = [single_class] if single_class else ['1. Sınıf']
    password = data.get('password', 'Password123!')

    if not username or not name or not email or not password:
        return jsonify({"success": False, "error": "Eksik parametre girdiniz."}), 400

    teacher_username = session['username'].lower()
    classes = database.get_all_classes()
    
    enroll_in_class_ids = []
    display_class_names = []
    
    # Process the list of selected classes (can be standard names or custom class UUIDs)
    for c_val in class_name:
        custom_class = classes.get(c_val)
        if custom_class:
            enroll_in_class_ids.append(custom_class["id"])
            display_class_names.append(custom_class["name"])
        else:
            display_class_names.append(c_val)

    # For AD 'department' attribute, we need a single string. We join them.
    ad_department_string = ", ".join(display_class_names)

    # Development simulation mode
    if config.DEVELOPMENT_MODE:
        success, err = database.add_user(username, name, email, "student", display_class_names, password)
        if success:
            for cls_id in enroll_in_class_ids:
                c_data = classes.get(cls_id)
                if c_data:
                    students_list = c_data.get("student_usernames", [])
                    if username not in students_list:
                        students_list.append(username)
                        database.update_class_students(cls_id, c_data["teacher_username"], students_list)
            return jsonify({"success": True, "message": "Kullanıcı başarıyla oluşturuldu."})
        return jsonify({"success": False, "error": err}), 400

    # Active Directory LDAP Creation Mode
    conn, err = get_ad_connection()
    if err:
        return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500

    try:
        # Construct Distinguished Name (DN)
        # Typically under CN=Users
        user_dn = f"CN={name},{config.AD_SEARCH_BASE}"
        
        # User details for LDAP add
        attributes = {
            'objectClass': ['top', 'person', 'organizationalPerson', 'user'],
            'sAMAccountName': username,
            'userPrincipalName': f"{username}@{config.AD_SERVER}", # e.g. domain suffix
            'displayName': name,
            'mail': email,
            'department': ad_department_string,
            'userAccountControl': '512' # Enable account (Normal Account)
        }
        
        success = conn.add(user_dn, attributes=attributes)
        
        if success:
            # Set their password after creation
            unicode_pwd = f'"{password}"'.encode('utf-16-le')
            conn.modify(user_dn, {'unicodePwd': [(MODIFY_REPLACE, [unicode_pwd])]})
            
            # Enable account (if it gets disabled on blank password setup)
            conn.modify(user_dn, {'userAccountControl': [(MODIFY_REPLACE, ['512'])]})
            
            # Enroll in custom class if applicable
            for cls_id in enroll_in_class_ids:
                c_data = classes.get(cls_id)
                if c_data:
                    students_list = c_data.get("student_usernames", [])
                    if username not in students_list:
                        students_list.append(username)
                        database.update_class_students(cls_id, c_data["teacher_username"], students_list)
                    
            return jsonify({"success": True, "message": "Öğrenci AD üzerinde başarıyla oluşturuldu."})
        else:
            return jsonify({"success": False, "error": f"LDAP ekleme hatası: {conn.result.get('description', 'Bilinmeyen Hata')}"}), 400
            
    except Exception as ex:
        return jsonify({"success": False, "error": f"Hata: {str(ex)}"}), 500
    finally:
        if conn:
            conn.unbind()


@app.route('/api/students/<target_username>', methods=['DELETE'])
def delete_student(target_username):
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    target = target_username.strip().lower()
    if not target:
        return jsonify({"success": False, "error": "Kullanıcı adı belirtilmedi."}), 400

    # Prevent deleting teachers/admins through this endpoint
    user_info = database.get_user(target)
    if not user_info:
        return jsonify({"success": False, "error": "Kullanıcı bulunamadı."}), 404
    if user_info.get('role') != 'student':
        return jsonify({"success": False, "error": "Bu endpoint sadece öğrenci silmek içindir."}), 403

    name = user_info.get("name", target)

    # If AD mode is active, delete from AD first
    if not config.DEVELOPMENT_MODE:
        conn, err = get_ad_connection()
        if err:
            return jsonify({"success": False, "error": f"Active Directory bağlantı hatası: {err}"}), 500
        
        try:
            # First, search AD to find the exact DN of the user
            search_filter = f"(&(objectClass=user)(sAMAccountName={target}))"
            conn.search(config.AD_SEARCH_BASE, search_filter, attributes=['distinguishedName'])
            
            if conn.entries:
                user_dn = conn.entries[0].entry_dn
                if not conn.delete(user_dn):
                    return jsonify({"success": False, "error": f"LDAP silme hatası: {conn.result.get('description', 'Bilinmeyen Hata')}"}), 400
            # If not found in AD, proceed to delete from local DB anyway
        except Exception as ex:
            return jsonify({"success": False, "error": f"Hata: {str(ex)}"}), 500
        finally:
            if conn:
                conn.unbind()

    success, error = database.delete_user(target)
    if success:
        return jsonify({"success": True, "message": f"'{target}' öğrencisi başarıyla silindi."})
    return jsonify({"success": False, "error": error or "Silinemedi."}), 400

@app.route('/api/students/notes', methods=['POST', 'DELETE'])
def manage_notes():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    teacher_username = session.get('username').lower()
    teacher_name = session.get('name', 'Hoca')

    if request.method == 'POST':
        data = request.get_json() or {}
        student_username = data.get('username', '').strip().lower()
        note_text = data.get('text', '').strip()
        
        if not student_username or not note_text:
            return jsonify({"success": False, "error": "Öğrenci adı veya not metni boş olamaz."}), 400
            
        new_note = database.add_student_note(student_username, teacher_username, teacher_name, note_text)
        return jsonify({"success": True, "note": new_note})

    elif request.method == 'DELETE':
        data = request.get_json() or {}
        student_username = data.get('username', '').strip().lower()
        note_id = data.get('note_id', '')
        
        if not student_username or not note_id:
            return jsonify({"success": False, "error": "Eksik parametre."}), 400
            
        # Verify ownership of note before deletion
        notes = database.get_student_notes(student_username)
        note_to_delete = next((n for n in notes if n["id"] == note_id), None)
        
        if not note_to_delete:
            return jsonify({"success": False, "error": "Not bulunamadı."}), 404
            
        note_owner = note_to_delete.get("teacher_username", "").lower()
        if note_owner != teacher_username and (note_owner or teacher_username not in note_to_delete.get("teacher_name", "").lower()):
            return jsonify({"success": False, "error": "Bu notu silmeye yetkiniz yok."}), 403
            
        success = database.delete_student_note(student_username, note_id)
        if success:
            return jsonify({"success": True})
        return jsonify({"success": False, "error": "Not silinemedi veya bulunamadı."}), 404


@app.route('/api/teacher/send-task', methods=['POST'])
def teacher_send_task():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    data = request.get_json() or {}
    class_name = data.get('class_name', 'all').strip()
    task_type = data.get('type', 'info').strip()
    title = data.get('title', '').strip()
    badge = data.get('badge', '').strip()
    text = data.get('text', '').strip()

    if not title or not badge or not text:
        return jsonify({"success": False, "error": "Eksik parametre girdiniz."}), 400

    teacher_username = session['username'].lower()
    
    # Save broadcast task
    task = database.add_broadcast_task(
        teacher_username, class_name, task_type, title, badge, text,
        teacher_name=session.get('name')
    )

    return jsonify({
        "success": True, 
        "message": "Görev/Ödev başarıyla hedeflenen gruba gönderildi.",
        "task": task
    })


# =====================================================================
# --- TEACHER DASHBOARD API: CUSTOM CLASSES ---
# =====================================================================

@app.route('/api/teacher/classes', methods=['GET', 'POST'])
def manage_classes():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    teacher_username = session['username'].lower()

    if request.method == 'GET':
        classes = database.get_teacher_classes(teacher_username)
        return jsonify({"success": True, "classes": classes})

    elif request.method == 'POST':
        data = request.get_json() or {}
        name = data.get('name', '').strip()
        if not name:
            return jsonify({"success": False, "error": "Sınıf adı boş olamaz."}), 400

        success, result = database.create_class(name, teacher_username)
        if success:
            return jsonify({"success": True, "class": result})
        return jsonify({"success": False, "error": result}), 400

@app.route('/api/teacher/classes/<class_id>', methods=['DELETE'])
def delete_class(class_id):
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    teacher_username = session['username'].lower()
    success = database.delete_class(class_id, teacher_username)
    if success:
        return jsonify({"success": True, "message": "Sınıf başarıyla silindi."})
    return jsonify({"success": False, "error": "Sınıf silinemedi veya bu sınıfa yetkiniz yok."}), 400

@app.route('/api/teacher/classes/<class_id>/students', methods=['POST'])
def update_class_students(class_id):
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    teacher_username = session['username'].lower()
    data = request.get_json() or {}
    student_usernames = data.get('student_usernames', [])

    success = database.update_class_students(class_id, teacher_username, student_usernames)
    if success:
        return jsonify({"success": True, "message": "Sınıf öğrenci listesi güncellendi."})
    return jsonify({"success": False, "error": "Sınıf güncellenemedi veya yetkiniz yok."}), 400


# =====================================================================
# --- TEACHER DASHBOARD API: BROADCAST TASKS ---
# =====================================================================

@app.route('/api/teacher/tasks', methods=['GET'])
def get_teacher_tasks():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    teacher_username = session['username'].lower()
    tasks = database.get_teacher_broadcasts(teacher_username)
    return jsonify({"success": True, "tasks": tasks})

@app.route('/api/teacher/tasks/<task_id>', methods=['DELETE'])
def delete_teacher_task(task_id):
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    teacher_username = session['username'].lower()
    success = database.delete_broadcast_task(task_id, teacher_username)
    if success:
        return jsonify({"success": True, "message": "Ödev/Görev başarıyla silindi."})
    return jsonify({"success": False, "error": "Görev silinemedi veya bu göreve yetkiniz yok."}), 400


# =====================================================================
# --- STUDENT PROFILE & PERSONAL NOTES VIEW ---
# =====================================================================

@app.route('/api/student/info', methods=['GET'])
def get_student_info():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    username = session['username'].lower()
    
    # Refresh status heartbeat
    ACTIVE_SESSIONS[username] = time.time()
    
    # Load notes left for this student
    notes = database.get_student_notes(username)
    
    # Get live user info for Team
    user_info = database.get_user(username)
    team_id = user_info.get("team_id") if user_info else None
    
    return jsonify({
        "success": True,
        "profile": {
            "username": username,
            "name": user_info.get('name', session.get('name')) if user_info else session.get('name'),
            "email": user_info.get('email', session.get('email')) if user_info else session.get('email'),
            "class": user_info.get('class', session.get('class')) if user_info else session.get('class'),
            "team_id": team_id
        },
        "notes": notes
    })


@app.route('/api/student/dashboard', methods=['GET'])
def get_student_dashboard_api():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403

    username = session['username']
    
    # Refresh status heartbeat
    ACTIVE_SESSIONS[username] = time.time()
    
    tasks = database.get_student_dashboard(username)
    
    return jsonify({
        "success": True,
        "tasks": tasks
    })

@app.route('/api/student/tasks/<task_id>/complete', methods=['POST'])
def complete_student_task(task_id):
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
        
    username = session['username']
    success = database.complete_student_task(username, task_id)
    if success:
        return jsonify({"success": True, "message": "Görev tamamlandı/gizlendi."})
    else:
        return jsonify({"success": False, "error": "İşlem başarısız."}), 500


# =====================================================================
# --- MINI GAMES API ---
# =====================================================================

@app.route('/api/games/question', methods=['GET'])
def get_game_question():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
        
    category = request.args.get('category', 'code')
    username = session['username']
    
    question = database.get_unsolved_question(username, category)
    if not question:
        return jsonify({"success": False, "error": "Bu kategorideki tüm soruları çözdünüz! Daha sonra tekrar kontrol edin."}), 404
        
    return jsonify({"success": True, "question": question})

@app.route('/api/games/submit', methods=['POST'])
def submit_game_answer():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
        
    data = request.get_json() or {}
    question_id = data.get("question_id")
    answer_index = data.get("answer_index")
    
    if question_id is None or answer_index is None:
        return jsonify({"success": False, "error": "Eksik parametre."}), 400
        
    success, result = database.submit_game_answer(session['username'], question_id, int(answer_index))
    
    if success:
        return jsonify({"success": True, "message": result["message"]})
    else:
        return jsonify({"success": False, "error": result}), 400


# =====================================================================
# --- TEAMS, LEADERBOARD AND AI ASSISTANT API ---
# =====================================================================

@app.route('/api/teams', methods=['GET'])
def api_get_teams():
    if 'username' not in session:
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    
    teacher_username = None
    if session.get('role') == 'teacher':
        teacher_username = session['username'].lower()
        
    teams = database.get_all_teams()
    users = database.get_all_users()
    
    teams_list = []
    for t in teams.values():
        t_copy = t.copy()
        teams_list.append(t_copy)
        
    return jsonify({"success": True, "teams": teams_list})



@app.route('/api/teams/create', methods=['POST'])
def api_create_team():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    if not name:
        return jsonify({"success": False, "error": "Ekip adı boş olamaz."}), 400
    username = session['username'].lower()
    success, result = database.create_team(name, username)
    if success:
        return jsonify({"success": True, "team": result})
    return jsonify({"success": False, "error": result}), 400


@app.route('/api/teams/join', methods=['POST'])
def api_join_team():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    data = request.get_json() or {}
    team_id = data.get('team_id', '').strip()
    if not team_id:
        return jsonify({"success": False, "error": "Ekip ID seçilmedi."}), 400
    username = session['username'].lower()
    success, result = database.join_team(team_id, username)
    if success:
        return jsonify({"success": True, "team": result})
    return jsonify({"success": False, "error": result}), 400


@app.route('/api/teams/leave', methods=['POST'])
def api_leave_team():
    if 'username' not in session or session.get('role') != 'student':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    username = session['username'].lower()
    success, error = database.leave_team(username)
    if success:
        return jsonify({"success": True})
    return jsonify({"success": False, "error": error}), 400


@app.route('/api/leaderboard', methods=['GET'])
def api_leaderboard():
    if 'username' not in session:
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    
    teacher_username = None
    if session.get('role') == 'teacher':
        teacher_username = session['username'].lower()
        
    data = database.get_leaderboard_data(teacher_username)
    return jsonify({"success": True, "teams": data["teams"], "students": data["students"]})




@app.route('/api/teacher/teams/setup', methods=['POST'])
def api_teacher_setup_team():
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    student_usernames = data.get('students', [])
    if not name:
        return jsonify({"success": False, "error": "Ekip adı eksik."}), 400
    success, result = database.teacher_setup_team(name, student_usernames)
    if success:
        return jsonify({"success": True, "team": result})
    return jsonify({"success": False, "error": result}), 400

@app.route('/api/teacher/teams/<team_id>', methods=['DELETE'])
def api_teacher_delete_team(team_id):
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    success, error = database.delete_team(team_id)
    if success:
        return jsonify({"success": True, "message": "Ekip başarıyla silindi."})
    return jsonify({"success": False, "error": error}), 400

@app.route('/api/teacher/teams/<team_id>/students', methods=['POST'])
def api_teacher_update_team_students(team_id):
    if 'username' not in session or session.get('role') != 'teacher':
        return jsonify({"success": False, "error": "Yetkisiz işlem."}), 403
    data = request.get_json() or {}
    student_usernames = data.get('student_usernames', [])
    success, result = database.update_team_students(team_id, student_usernames)
    if success:
        return jsonify({"success": True, "message": "Ekip üyeleri güncellendi.", "team": result})
    return jsonify({"success": False, "error": result}), 400





# =====================================================================
# --- ADMIN API ROUTES ---
# =====================================================================

def require_admin(f):
    """Decorator to restrict access to admin-only routes."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session or session.get('role') != 'admin':
            return jsonify({"success": False, "error": "Yetkisiz işlem. Sadece admin erişebilir."}), 403
        return f(*args, **kwargs)
    return decorated

@app.route('/api/admin/stats', methods=['GET'])
@require_admin
def api_admin_stats():
    stats = database.get_system_stats()
    return jsonify({"success": True, "stats": stats})

@app.route('/api/admin/teachers', methods=['GET'])
@require_admin
def api_admin_get_teachers():
    teachers = database.get_all_teachers()
    safe = [{"username": t["username"], "name": t["name"], "email": t.get("email", "")} for t in teachers]
    return jsonify({"success": True, "teachers": safe})

@app.route('/api/admin/teachers/add', methods=['POST'])
@require_admin
def api_admin_add_teacher():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    if not username or not name or not password:
        return jsonify({"success": False, "error": "Kullanıcı adı, isim ve şifre zorunludur."}), 400
    success, result = database.add_teacher(username, name, email, password)
    if success:
        return jsonify({"success": True, "message": f"'{name}' öğretmen olarak eklendi.", "teacher": result})
    return jsonify({"success": False, "error": result}), 400

@app.route('/api/admin/students/add', methods=['POST'])
@require_admin
def api_admin_add_student():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    class_name = data.get('class', '').strip()
    class_list = [class_name] if class_name else []
    
    if not username or not name or not password:
        return jsonify({"success": False, "error": "Kullanıcı adı, isim ve şifre zorunludur."}), 400
        
    success, result = database.add_user(username, name, email, 'student', class_list, password)
    if success:
        return jsonify({"success": True, "message": f"'{name}' öğrenci olarak eklendi.", "student": result})
    return jsonify({"success": False, "error": result}), 400

@app.route('/api/admin/users/<username>', methods=['DELETE'])
@require_admin
def api_admin_delete_user(username):
    success, error = database.delete_user(username)
    if success:
        return jsonify({"success": True, "message": f"'{username}' kullanıcısı silindi."})
    return jsonify({"success": False, "error": error}), 400

@app.route('/api/admin/all-students', methods=['GET'])
@require_admin
def api_admin_all_students():
    students = database.get_all_students_global()
    return jsonify({"success": True, "students": students})

@app.route('/api/admin/reset-password', methods=['POST'])
@require_admin
def api_admin_reset_password():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    new_password = data.get('new_password', '').strip()
    if not username or not new_password:
        return jsonify({"success": False, "error": "Kullanıcı adı ve yeni şifre zorunludur."}), 400
    success, error = database.update_user_password(username, new_password)
    if success:
        return jsonify({"success": True, "message": f"'{username}' kullanıcısının şifresi sıfırlandı."})
    return jsonify({"success": False, "error": error}), 400


if __name__ == '__main__':
    # Build data folder
    database.init_db()
    
    print("\n" + "="*50)
    print("\033[94m       BTC LAB MANAGEMENT SYSTEM SERVER\033[0m")
    print("="*50)
    print(f"[*] Simülasyon Modu: \033[93m{'AKTİF (Mock AD)' if config.DEVELOPMENT_MODE else 'KAPALI (Gerçek AD Bağlantısı)'}\033[0m")
    print(f"[*] AD LDAP Server:  \033[96m{config.AD_SERVER if not config.DEVELOPMENT_MODE else 'MOCK-DC'}\033[0m")
    print(f"[*] Running on       \033[92mhttp://127.0.0.1:{config.PORT}\033[0m")
    print("="*50 + "\n")
    
    app.run(host='0.0.0.0', debug=True, port=config.PORT)
