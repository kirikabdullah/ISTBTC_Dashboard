import os
import json
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
NOTES_FILE = os.path.join(DATA_DIR, "notes.json")
DASHBOARD_FILE = os.path.join(DATA_DIR, "dashboard_data.json")
CLASSES_FILE = os.path.join(DATA_DIR, "classes.json")
TEAMS_FILE = os.path.join(DATA_DIR, "teams.json")
QUESTIONS_FILE = os.path.join(DATA_DIR, "questions.json")

# Default users to seed mock AD database
DEFAULT_USERS = {
    "istanbulbtc123": {
        "username": "IstanbulBTC123",
        "name": "İstanbul BTC Süper Yönetici",
        "email": "admin@btc.local",
        "role": "admin",
        "class": None,
        "password": "AdminPassword123!"
    },
    "abdullah.kirik": {
        "username": "abdullah.kirik",
        "name": "Abdullah Kırık",
        "email": "abdullah.kirik@btc.local",
        "role": "student",
        "class": ["1. Sınıf"],
        "password": "StudentPassword123!"
    },
    "yusuf.kaya": {
        "username": "yusuf.kaya",
        "name": "Yusuf Kaya",
        "email": "yusuf.kaya@btc.local",
        "role": "student",
        "class": ["1. Sınıf"],
        "password": "Password123!"
    },
    "ece.yilmaz": {
        "username": "ece.yilmaz",
        "name": "Ece Yılmaz",
        "email": "ece.yilmaz@btc.local",
        "role": "student",
        "class": ["2. Sınıf"],
        "password": "Password123!"
    },
    "merve.demir": {
        "username": "merve.demir",
        "name": "Merve Demir",
        "email": "merve.demir@btc.local",
        "role": "student",
        "class": ["2. Sınıf"],
        "password": "Password123!"
    },
    "hoca.ahmet": {
        "username": "hoca.ahmet",
        "name": "Ahmet Yılmaz (Hoca)",
        "email": "ahmet.yilmaz@btc.local",
        "role": "teacher",
        "class": None,
        "password": "Password123!"
    },
    "hoca.ayse": {
        "username": "hoca.ayse",
        "name": "Ayşe Kaya (Hoca)",
        "email": "ayse.kaya@btc.local",
        "role": "teacher",
        "class": None,
        "password": "Password123!"
    },
    "emre.akadal": {
        "username": "emre.akadal",
        "name": "Emre Akadal (Hoca)",
        "email": "emre.akadal@btc.local",
        "role": "teacher",
        "class": None,
        "password": "TeacherPassword123!"
    },
    "zeki.özen": {
        "username": "zeki.özen",
        "name": "Zeki Özen (Hoca)",
        "email": "zeki.ozen@btc.local",
        "role": "teacher",
        "class": None,
        "password": "TeacherPassword123!"
    }
}

# Default notes to seed database
DEFAULT_NOTES = {
    "abdullah.kirik": [
        {
            "id": "seed-note-1",
            "teacher_username": "hoca.ahmet",
            "teacher_name": "Ahmet Yılmaz (Hoca)",
            "text": "Derse katılımı çok iyi, sınavlarında başarılar.",
            "timestamp": "2026-05-22 10:00:00"
        }
    ]
}

# Default dashboard tasks for students
DEFAULT_DASHBOARD_DATA = {
    "abdullah.kirik": [
        {
            "id": "task-1",
            "type": "warning",
            "icon": "fa-solid fa-triangle-exclamation",
            "title": "Python Lab Quiz",
            "badge": "2 Gün Kaldı",
            "text": "Python Lab dersi kapsamında 2 gün sonra gerçekleştirilecek Quiz sınavına hazırlanın."
        },
        {
            "id": "task-2",
            "type": "pending",
            "icon": "fa-solid fa-file-signature",
            "title": "Arduino Raporu Eksik",
            "badge": "Eksik Teslim",
            "text": "Geçen haftaki Arduino lab raporunuz teslim edilmedi. Lütfen sisteme yükleyin."
        },
        {
            "id": "task-3",
            "type": "success",
            "icon": "fa-solid fa-user-check",
            "title": "Bu Hafta Attendance %80",
            "badge": "Devam Durumu",
            "text": "Tebrikler! Bu haftaki katılım oranınız %80 barajının üstünde (%85)."
        },
        {
            "id": "task-4",
            "type": "info",
            "icon": "fa-solid fa-clock",
            "title": "Yaklaşan Lab Saati",
            "badge": "Yarın 14:00",
            "text": "Mikroişlemciler laboratuvar saati yarın 14:00 - 16:00 arasında gerçekleştirilecektir."
        },
        {
            "id": "task-5",
            "type": "announcement",
            "icon": "fa-solid fa-bullhorn",
            "title": "Son Duyuru",
            "badge": "Duyuru",
            "text": "Laboratuvar girişlerinde kimlik kartı gösterme zorunluluğu getirilmiştir."
        }
    ],
    "yusuf.kaya": [
        {
            "id": "task-y1",
            "type": "warning",
            "icon": "fa-solid fa-triangle-exclamation",
            "title": "SQL Quiz",
            "badge": "Yarın",
            "text": "Veritabanı Yönetim Sistemleri lab saatinin son 20 dakikasında SQL Quiz yapılacaktır."
        },
        {
            "id": "task-y2",
            "type": "pending",
            "icon": "fa-solid fa-file-signature",
            "title": "Web Tasarım Projesi",
            "badge": "Teslim Bekleniyor",
            "text": "HTML/CSS projesi teslim tarihi yaklaşıyor. Dosyalarınızı ZIP olarak sisteme yükleyin."
        },
        {
            "id": "task-y3",
            "type": "info",
            "icon": "fa-solid fa-clock",
            "title": "Lab Rezervasyonu",
            "badge": "Bugün 16:00",
            "text": "Proje çalışması için ayırdığınız masa rezervasyon saati: Bugün 16:00 - 18:00."
        }
    ],
    "ece.yilmaz": [
        {
            "id": "task-e1",
            "type": "warning",
            "icon": "fa-solid fa-triangle-exclamation",
            "title": "Devre Tasarım Teslimi",
            "badge": "1 Gün Kaldı",
            "text": "Analog Elektronik devre çizim ödevi için son teslim tarihi yarın 23:59."
        },
        {
            "id": "task-e2",
            "type": "success",
            "icon": "fa-solid fa-user-check",
            "title": "Devam Oranı %95",
            "badge": "Devam Durumu",
            "text": "Bu dönem lab derslerine katılımınız mükemmel seviyede (%95)."
        }
    ],
    "merve.demir": [
        {
            "id": "task-m1",
            "type": "warning",
            "icon": "fa-solid fa-triangle-exclamation",
            "title": "Java Lab Quiz",
            "badge": "3 Gün Kaldı",
            "text": "Nesne Yönelimli Programlama lab quizi 3 gün sonra yapılacaktır."
        },
        {
            "id": "task-m2",
            "type": "pending",
            "icon": "fa-solid fa-file-signature",
            "title": "Ağ Raporu Eksik",
            "badge": "Eksik Teslim",
            "text": "Cisco Packet Tracer lab çalışması raporu henüz teslim edilmedi."
        }
    ]
}

def init_db():
    """Initializes the database directory and default files if they do not exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_USERS, f, indent=4, ensure_ascii=False)
            
    if not os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_NOTES, f, indent=4, ensure_ascii=False)

    if not os.path.exists(DASHBOARD_FILE):
        with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_DASHBOARD_DATA, f, indent=4, ensure_ascii=False)

    if not os.path.exists(CLASSES_FILE):
        with open(CLASSES_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4, ensure_ascii=False)

    if not os.path.exists(TEAMS_FILE):
        with open(TEAMS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4, ensure_ascii=False)

def load_json(file_path):
    init_db()
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_json(file_path, data):
    init_db()
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# --- Helper: Normalize class field (backward compatibility) ---
def normalize_class(class_value):
    """Converts old string class format to list. Returns [] for None."""
    if class_value is None:
        return []
    if isinstance(class_value, str):
        return [class_value] if class_value else []
    if isinstance(class_value, list):
        return class_value
    return []

# --- Mock AD User Operations ---
def get_all_users():
    users = load_json(USERS_FILE)
    for u in users.values():
        if u.get("role") == "student":
            if "team_id" not in u:
                u["team_id"] = None
            if "solved_questions" not in u:
                u["solved_questions"] = []
        # Normalize class field for all users (backward compatibility)
        u["class"] = normalize_class(u.get("class"))
    return users

def get_user(username):
    users = get_all_users()
    return users.get(username.lower())

def add_user(username, name, email, role, class_name, password):
    users = get_all_users()
    username_lower = username.lower().strip()
    if username_lower in users:
        return False, "Kullanıcı adı zaten mevcut."
        
    users[username_lower] = {
        "username": username_lower,
        "name": name.strip(),
        "email": email.strip(),
        "role": role,
        "class": class_name if role == "student" and isinstance(class_name, list) else ([class_name] if role == "student" and class_name else []),
        "password": password,
        "team_id": None
    }
    save_json(USERS_FILE, users)
    return True, None

def update_user_password(username, new_password):
    users = get_all_users()
    username_lower = username.lower().strip()
    if username_lower not in users:
        return False, "Kullanıcı bulunamadı."
        
    users[username_lower]["password"] = new_password
    save_json(USERS_FILE, users)
    return True, None

# --- Student Notes Operations ---
def get_student_notes(student_username):
    notes = load_json(NOTES_FILE)
    return notes.get(student_username.lower(), [])

def add_student_note(student_username, teacher_username, teacher_name, text):
    notes = load_json(NOTES_FILE)
    student_lower = student_username.lower().strip()
    
    if student_lower not in notes:
        notes[student_lower] = []
        
    new_note = {
        "id": str(uuid.uuid4()),
        "teacher_username": teacher_username.lower().strip(),
        "teacher_name": teacher_name,
        "text": text.strip(),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    notes[student_lower].append(new_note)
    save_json(NOTES_FILE, notes)
    return new_note

def delete_student_note(student_username, note_id):
    notes = load_json(NOTES_FILE)
    student_lower = student_username.lower().strip()
    
    if student_lower in notes:
        original_len = len(notes[student_lower])
        notes[student_lower] = [n for n in notes[student_lower] if n["id"] != note_id]
        if len(notes[student_lower]) < original_len:
            save_json(NOTES_FILE, notes)
            return True
    return False

# --- Student Dashboard Tasks ---
def get_student_dashboard(student_username):
    dashboard_data = load_json(DASHBOARD_FILE)
    student_lower = student_username.lower().strip()
    completed_tasks = dashboard_data.get("completed_tasks", {}).get(student_lower, [])
    
    # 1. Get student specific tasks
    tasks = list(dashboard_data.get(student_lower, []))
    if not tasks:
        # Seed with defaults if empty
        tasks = [
            {
                "id": "default-1",
                "type": "info",
                "icon": "fa-solid fa-circle-info",
                "title": "BTC Laboratuvarına Hoş Geldiniz",
                "badge": "Bilgilendirme",
                "text": "Laboratuvar Yönetim Dashboard'una başarıyla giriş yaptınız. Yaklaşan lab saatleri ve görevleriniz burada listelenecektir."
            },
            {
                "id": "default-2",
                "type": "pending",
                "icon": "fa-solid fa-file-signature",
                "title": "Profil Bilgileri",
                "badge": "Bekliyor",
                "text": "Lütfen hesap bilgilerinizi kontrol edin. Herhangi bir hata durumunda ders hocanızla iletişime geçin."
            }
        ]
    
    # 2. Get student's classes (Primary + Custom)
    user_info = get_user(student_username)
    primary_class = user_info.get("class") if user_info else None
    
    student_custom_classes = []
    classes = get_all_classes()
    for c_id, c_data in classes.items():
        if student_lower in [s.lower().strip() for s in c_data.get("student_usernames", [])]:
            student_custom_classes.append(c_id)
            
    # 3. Add broadcasts matching student's classes
    broadcasts = dashboard_data.get("broadcasts", [])
    # Broadcasts are pre-sorted newest first.
    # To place them at the top of the tasks list, we insert them in reverse order at index 0.
    for b in reversed(broadcasts):
        target = b.get("class_name")
        primary_classes = normalize_class(primary_class)
        if target == "all" or target in primary_classes or target in student_custom_classes:
            task_copy = dict(b)
            # Add to the front of student's list
            tasks.insert(0, task_copy)
            
    # Filter out completed/hidden tasks
    filtered_tasks = [t for t in tasks if t.get("id") not in completed_tasks]
            
    return filtered_tasks

def complete_student_task(student_username, task_id):
    dashboard_data = load_json(DASHBOARD_FILE)
    student_lower = student_username.lower().strip()
    
    if "completed_tasks" not in dashboard_data:
        dashboard_data["completed_tasks"] = {}
    if student_lower not in dashboard_data["completed_tasks"]:
        dashboard_data["completed_tasks"][student_lower] = []
        
    if task_id not in dashboard_data["completed_tasks"][student_lower]:
        dashboard_data["completed_tasks"][student_lower].append(task_id)
        save_json(DASHBOARD_FILE, dashboard_data)
    
    return True

def add_class_task(student_usernames, task_type, title, badge, text):
    # Backward compatibility with student-specific additions
    dashboard_data = load_json(DASHBOARD_FILE)
    icons = {
        "warning": "fa-solid fa-triangle-exclamation",
        "pending": "fa-solid fa-file-signature",
        "success": "fa-solid fa-user-check",
        "info": "fa-solid fa-clock",
        "announcement": "fa-solid fa-bullhorn"
    }
    icon = icons.get(task_type, "fa-solid fa-circle-info")
    new_task = {
        "id": str(uuid.uuid4()),
        "type": task_type,
        "icon": icon,
        "title": title,
        "badge": badge,
        "text": text
    }
    for username in student_usernames:
        username_lower = username.lower().strip()
        if username_lower not in dashboard_data:
            dashboard_data[username_lower] = []
        dashboard_data[username_lower].insert(0, new_task)
    save_json(DASHBOARD_FILE, dashboard_data)
    return new_task

# --- Custom Class Operations ---
def get_all_classes():
    return load_json(CLASSES_FILE)

def get_teacher_classes(teacher_username):
    classes = get_all_classes()
    teacher_lower = teacher_username.lower().strip()
    return [c for c in classes.values() if c.get("teacher_username", "").lower() == teacher_lower]

def create_class(name, teacher_username):
    classes = get_all_classes()
    teacher_lower = teacher_username.lower().strip()
    
    # Check for duplicates for this teacher
    for c in classes.values():
        if c.get("name", "").lower().strip() == name.lower().strip() and c.get("teacher_username", "").lower() == teacher_lower:
            return False, "Bu isimde bir sınıfınız zaten mevcut."
            
    class_id = str(uuid.uuid4())
    classes[class_id] = {
        "id": class_id,
        "name": name.strip(),
        "teacher_username": teacher_lower,
        "student_usernames": []
    }
    save_json(CLASSES_FILE, classes)
    return True, classes[class_id]

def delete_class(class_id, teacher_username):
    classes = get_all_classes()
    teacher_lower = teacher_username.lower().strip()
    if class_id in classes and classes[class_id].get("teacher_username", "").lower() == teacher_lower:
        del classes[class_id]
        save_json(CLASSES_FILE, classes)
        return True
    return False

def update_class_students(class_id, teacher_username, student_usernames):
    classes = get_all_classes()
    teacher_lower = teacher_username.lower().strip()
    if class_id in classes and classes[class_id].get("teacher_username", "").lower() == teacher_lower:
        classes[class_id]["student_usernames"] = [s.lower().strip() for s in student_usernames]
        save_json(CLASSES_FILE, classes)
        return True
    return False

# --- Broadcast Task Operations ---
def get_teacher_broadcasts(teacher_username):
    dashboard_data = load_json(DASHBOARD_FILE)
    broadcasts = dashboard_data.get("broadcasts", [])
    teacher_lower = teacher_username.lower().strip()
    return [b for b in broadcasts if b.get("teacher_username", "").lower() == teacher_lower]

def add_broadcast_task(teacher_username, class_name, task_type, title, badge, text, teacher_name=None):
    dashboard_data = load_json(DASHBOARD_FILE)
    if "broadcasts" not in dashboard_data:
        dashboard_data["broadcasts"] = []
        
    icons = {
        "warning": "fa-solid fa-triangle-exclamation",
        "pending": "fa-solid fa-file-signature",
        "success": "fa-solid fa-user-check",
        "info": "fa-solid fa-clock",
        "announcement": "fa-solid fa-bullhorn"
    }
    icon = icons.get(task_type, "fa-solid fa-circle-info")
    
    if not teacher_name:
        teacher_info = get_user(teacher_username)
        teacher_name = teacher_info.get("name") if teacher_info else teacher_username
        
    new_task = {
        "id": str(uuid.uuid4()),
        "teacher_username": teacher_username.lower().strip(),
        "teacher_name": teacher_name,
        "class_name": class_name,
        "type": task_type,
        "icon": icon,
        "title": title,
        "badge": badge,
        "text": text,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    dashboard_data["broadcasts"].insert(0, new_task)
    save_json(DASHBOARD_FILE, dashboard_data)
    return new_task

def delete_broadcast_task(task_id, teacher_username):
    dashboard_data = load_json(DASHBOARD_FILE)
    broadcasts = dashboard_data.get("broadcasts", [])
    original_len = len(broadcasts)
    teacher_lower = teacher_username.lower().strip()
    dashboard_data["broadcasts"] = [
        b for b in broadcasts
        if not (b.get("id") == task_id and b.get("teacher_username", "").lower() == teacher_lower)
    ]
    if len(dashboard_data["broadcasts"]) < original_len:
        save_json(DASHBOARD_FILE, dashboard_data)
        return True
    return False

# --- Team and Leaderboard Operations ---
def get_all_teams():
    return load_json(TEAMS_FILE)

def create_team(name, student_username):
    teams = get_all_teams()
    users = get_all_users()
    
    student_lower = student_username.lower().strip()
    if student_lower not in users:
        return False, "Kullanıcı bulunamadı."
        
    student_info = users[student_lower]
    if student_info.get("team_id"):
        return False, "Zaten bir ekibe üyesiniz. Yeni ekip kurmak için önce mevcut ekibinizden ayrılmalısınız."
        
    name_clean = name.strip()
    for t in teams.values():
        if t.get("name", "").lower() == name_clean.lower():
            return False, "Bu isimde bir ekip zaten mevcut."
            
    team_id = str(uuid.uuid4())
    new_team = {
        "id": team_id,
        "name": name_clean,
        "created_by": student_lower,
        "members": [student_lower],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    teams[team_id] = new_team
    users[student_lower]["team_id"] = team_id
    
    save_json(TEAMS_FILE, teams)
    save_json(USERS_FILE, users)
    return True, new_team

def join_team(team_id, student_username):
    teams = get_all_teams()
    users = get_all_users()
    
    student_lower = student_username.lower().strip()
    if student_lower not in users:
        return False, "Kullanıcı bulunamadı."
        
    if team_id not in teams:
        return False, "Ekip bulunamadı."
        
    student_info = users[student_lower]
    old_team_id = student_info.get("team_id")
    
    if old_team_id == team_id:
        return False, "Zaten bu ekibe üyesiniz."
        
    # Leave current team if any
    if old_team_id and old_team_id in teams:
        teams[old_team_id]["members"] = [m for m in teams[old_team_id]["members"] if m != student_lower]
        if not teams[old_team_id]["members"]:
            del teams[old_team_id]
            
    if student_lower not in teams[team_id]["members"]:
        teams[team_id]["members"].append(student_lower)
        
    users[student_lower]["team_id"] = team_id
    
    save_json(TEAMS_FILE, teams)
    save_json(USERS_FILE, users)
    return True, teams[team_id]

def leave_team(student_username):
    teams = get_all_teams()
    users = get_all_users()
    
    student_lower = student_username.lower().strip()
    if student_lower not in users:
        return False, "Kullanıcı bulunamadı."
        
    student_info = users[student_lower]
    team_id = student_info.get("team_id")
    if not team_id:
        return False, "Herhangi bir ekibe üye değilsiniz."
        
    if team_id in teams:
        teams[team_id]["members"] = [m for m in teams[team_id]["members"] if m != student_lower]
        if not teams[team_id]["members"]:
            del teams[team_id]
            
    users[student_lower]["team_id"] = None
    
    save_json(TEAMS_FILE, teams)
    save_json(USERS_FILE, users)
    return True, None


def teacher_setup_team(name, student_usernames):
    teams = get_all_teams()
    users = get_all_users()
    
    name_clean = name.strip()
    for t in teams.values():
        if t.get("name", "").lower() == name_clean.lower():
            return False, "Bu isimde bir ekip zaten mevcut."
            
    team_id = str(uuid.uuid4())
    members_clean = []
    
    for username in student_usernames:
        u_lower = username.lower().strip()
        if u_lower in users:
            members_clean.append(u_lower)
            old_team_id = users[u_lower].get("team_id")
            if old_team_id and old_team_id in teams:
                teams[old_team_id]["members"] = [m for m in teams[old_team_id]["members"] if m != u_lower]
                if not teams[old_team_id]["members"]:
                    del teams[old_team_id]
            users[u_lower]["team_id"] = team_id
            
    new_team = {
        "id": team_id,
        "name": name_clean,
        "created_by": "teacher",
        "members": members_clean,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    teams[team_id] = new_team
    
    save_json(TEAMS_FILE, teams)
    save_json(USERS_FILE, users)
    return True, new_team

def delete_team(team_id):
    teams = get_all_teams()
    users = get_all_users()
    
    if team_id not in teams:
        return False, "Ekip bulunamadı."
        
    team = teams[team_id]
    for member in team.get("members", []):
        if member in users:
            users[member]["team_id"] = None
            
    del teams[team_id]
    save_json(TEAMS_FILE, teams)
    save_json(USERS_FILE, users)
    return True, None

def update_team_students(team_id, student_usernames):
    teams = get_all_teams()
    users = get_all_users()
    
    if team_id not in teams:
        return False, "Ekip bulunamadı."
        
    team = teams[team_id]
    old_members = set(team.get("members", []))
    new_members = set(s.lower().strip() for s in student_usernames if s.lower().strip() in users)
    
    # Members removed
    removed_members = old_members - new_members
    for member in removed_members:
        if member in users:
            users[member]["team_id"] = None
            
    # Members added
    added_members = new_members - old_members
    for member in added_members:
        if member in users:
            old_team_id = users[member].get("team_id")
            if old_team_id and old_team_id in teams and old_team_id != team_id:
                teams[old_team_id]["members"] = [m for m in teams[old_team_id]["members"] if m != member]
            users[member]["team_id"] = team_id
    team["members"] = list(new_members)
    
    save_json(TEAMS_FILE, teams)
    save_json(USERS_FILE, users)
    return True, team

def get_leaderboard_data(teacher_username=None):
    teams = get_all_teams()
    users = get_all_users()
    
    sorted_teams = sorted(
        [
            {
                "id": t["id"],
                "name": t["name"],
                "member_count": len(t["members"]),
                "members_names": [users.get(m, {}).get("name", m) for m in t["members"]]
            }
            for t in teams.values()
        ],
        key=lambda x: x["name"]
    )
    
    sorted_students = sorted(
        [
            {
                "username": u["username"],
                "name": u["name"],
                "class": u.get("class"),
                "team_name": teams.get(u.get("team_id"), {}).get("name") if u.get("team_id") else None
            }
            for u in users.values() if u.get("role") == "student"
        ],
        key=lambda x: x["name"]
    )[:5]
    
    return {
        "teams": sorted_teams,
        "students": sorted_students
    }

# --- Admin Operations ---
def get_all_teachers():
    """Returns all users with role teacher."""
    users = get_all_users()
    return [u for u in users.values() if u.get("role") == "teacher"]

def get_all_students_global():
    """Returns all students."""
    users = get_all_users()
    teams = get_all_teams()
    students = []
    for u in users.values():
        if u.get("role") == "student":
            team_id = u.get("team_id")
            team_name = teams.get(team_id, {}).get("name") if team_id else None
            students.append({
                "username": u["username"],
                "name": u["name"],
                "email": u.get("email", ""),
                "class": u.get("class"),
                "team_id": team_id,
                "team_name": team_name,
            })
    return students

def add_teacher(username, name, email, password):
    """Adds a new teacher user."""
    users = get_all_users()
    username_lower = username.lower().strip()
    if username_lower in users:
        return False, "Bu kullanıcı adı zaten mevcut."
    users[username_lower] = {
        "username": username_lower,
        "name": name.strip(),
        "email": email.strip(),
        "role": "teacher",
        "class": None,
        "password": password,
    }
    save_json(USERS_FILE, users)
    return True, users[username_lower]

def delete_user(username):
    """Deletes any non-admin user. Removes from teams if a student."""
    users = get_all_users()
    username_lower = username.lower().strip()
    if username_lower not in users:
        return False, "Kullanıcı bulunamadı."
    user = users[username_lower]
    if user.get("role") == "admin":
        return False, "Admin hesabı silinemez."
    # If student, remove from team
    if user.get("role") == "student" and user.get("team_id"):
        teams = get_all_teams()
        team_id = user["team_id"]
        if team_id in teams:
            teams[team_id]["members"] = [m for m in teams[team_id]["members"] if m != username_lower]
            if not teams[team_id]["members"]:
                del teams[team_id]
            save_json(TEAMS_FILE, teams)
    del users[username_lower]
    save_json(USERS_FILE, users)
    return True, None

def get_system_stats():
    """Returns aggregate system statistics for the admin panel."""
    users = get_all_users()
    teams = get_all_teams()
    dashboard_data = load_json(DASHBOARD_FILE)
    broadcasts = dashboard_data.get("broadcasts", [])
    student_count = sum(1 for u in users.values() if u.get("role") == "student")
    teacher_count = sum(1 for u in users.values() if u.get("role") == "teacher")
    return {
        "students": student_count,
        "teachers": teacher_count,
        "teams": len(teams),
        "broadcasts": len(broadcasts),
    }

# --- Mini Game (Bug Hunt & Trivia) Operations ---
def get_all_questions():
    return load_json(QUESTIONS_FILE)

import random

def get_unsolved_question(username, category):
    """Fetches a random question from the requested category that the user hasn't solved yet."""
    questions = get_all_questions()
    if not questions:
        return None
        
    user = get_user(username)
    if not user:
        return None
        
    solved = user.get("solved_questions", [])
    
    # Filter questions by category and ensure user hasn't solved it
    available = [q for q in questions if q.get("category") == category and q.get("id") not in solved]
    
    if not available:
        return None
        
    # Return a random available question, but omit the correct_index!
    q = random.choice(available)
    return {
        "id": q["id"],
        "category": q["category"],
        "subcategory": q.get("subcategory", ""),
        "difficulty": q.get("difficulty", "Normal"),
        "question": q["question"],
        "code_snippet": q.get("code_snippet", ""),
        "options": q["options"]
    }

def submit_game_answer(username, question_id, answer_index):
    """Checks the answer and marks it as solved."""
    questions = get_all_questions()
    user = get_user(username)
    if not user:
        return False, "Kullanıcı bulunamadı."
        
    # Find the question
    q = next((q for q in questions if q.get("id") == question_id), None)
    if not q:
        return False, "Soru bulunamadı."
        
    # Check if already solved
    if question_id in user.get("solved_questions", []):
        return False, "Bu soruyu zaten çözdünüz."
        
    if q.get("correct_index") == answer_index:
        # Correct answer!
        users = get_all_users()
        username_lower = username.lower().strip()
        
        # Mark as solved
        if "solved_questions" not in users[username_lower]:
            users[username_lower]["solved_questions"] = []
        users[username_lower]["solved_questions"].append(question_id)
                
        save_json(USERS_FILE, users)
        return True, {"message": "Tebrikler! Doğru cevap."}
    else:
        # Mark as solved even if wrong so they can't retry
        users = get_all_users()
        username_lower = username.lower().strip()
        if "solved_questions" not in users[username_lower]:
            users[username_lower]["solved_questions"] = []
        users[username_lower]["solved_questions"].append(question_id)
        save_json(USERS_FILE, users)
        
        return False, "Yanlış cevap!"

# Initialize database on import
init_db()
