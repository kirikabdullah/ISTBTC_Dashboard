import requests
import random
import sys

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print("=== STARTING BTC LAB DASHBOARD INTEGRATION TESTS ===")
    
    # 1. Test Student Login
    student_session = requests.Session()
    login_data = {
        "username": "abdullah.kirik",
        "password": "StudentPassword123!"
    }
    
    print("\n[+] Testing Student Login...")
    res = student_session.post(f"{BASE_URL}/api/login-submit", json=login_data)
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Response: {data}")
        assert data.get("success") is True, "Student login failed"
        assert data.get("role") == "student", "Role should be student"
    except Exception as e:
        print(f"[-] Assertion Error during Student Login: {e}")
        sys.exit(1)
        
    # 2. Test Student Dashboard API
    print("\n[+] Testing Student Dashboard API...")
    res = student_session.get(f"{BASE_URL}/api/student/dashboard")
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Tasks Count: {len(data.get('tasks', []))}")
        assert data.get("success") is True, "Student dashboard failed"
        assert len(data.get("tasks", [])) > 0, "No tasks loaded for student"
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)

    # 3. Test Student Info API
    print("\n[+] Testing Student Info API...")
    res = student_session.get(f"{BASE_URL}/api/student/info")
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Profile: {data.get('profile')}")
        assert data.get("success") is True, "Student info failed"
        student_profile = data.get("profile")
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)

    # 4. Test Leaderboard API
    print("\n[+] Testing Leaderboard API...")
    res = student_session.get(f"{BASE_URL}/api/leaderboard")
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Leaderboard Teams Count: {len(data.get('teams', []))}")
        print(f"Leaderboard Students Count: {len(data.get('students', []))}")
        assert data.get("success") is True, "Leaderboard failed"
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)



    # 6. Test Team Leave / Create / Join
    print("\n[+] Testing Team Leave (in case student was in a team)...")
    res = student_session.post(f"{BASE_URL}/api/teams/leave")
    print(f"Status: {res.status_code} (This might succeed or fail depending on if they had a team, which is fine)")
    
    random_id = random.randint(1000, 9999)
    team_name = f"GridRunners_{random_id}"
    print(f"\n[+] Testing Team Creation: '{team_name}'...")
    res = student_session.post(f"{BASE_URL}/api/teams/create", json={"name": team_name})
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Created Team Response: {data}")
        assert data.get("success") is True, "Team creation failed"
        created_team_id = data.get("team", {}).get("id")
        assert created_team_id is not None, "Team ID should not be None"
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)
        
    print("\n[+] Testing Team List...")
    res = student_session.get(f"{BASE_URL}/api/teams")
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        teams = data.get("teams", [])
        print(f"Teams count in list: {len(teams)}")
        assert data.get("success") is True, "Fetching teams list failed"
        assert any(t.get("id") == created_team_id for t in teams), "Created team not found in teams list"
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)

    # 7. Test Teacher Login
    teacher_session = requests.Session()
    login_data_teacher = {
        "username": "emre.akadal",
        "password": "TeacherPassword123!"
    }
    print("\n[+] Testing Teacher Login...")
    res = teacher_session.post(f"{BASE_URL}/api/login-submit", json=login_data_teacher)
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Response: {data}")
        assert data.get("success") is True, "Teacher login failed"
        assert data.get("role") == "teacher", "Role should be teacher"
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)

    # 8. Test Teacher View Students API
    print("\n[+] Testing Teacher Get Students...")
    res = teacher_session.get(f"{BASE_URL}/api/students")
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        students = data.get("students", [])
        print(f"Total Students fetched: {len(students)}")
        assert data.get("success") is True, "Teacher get students failed"
        assert len(students) > 0, "No students found"
        # Find abdullah.kirik in student list and check their XP
        student_record = next((s for s in students if s.get("username") == "abdullah.kirik"), None)
        assert student_record is not None, "abdullah.kirik not found in students list"
        print(f"abdullah.kirik Team Name: {student_record.get('team_name')}")
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)



    # 9. Test Teacher Setup Team
    team_name_teacher = f"CyberSquad_{random_id}"
    print(f"\n[+] Testing Teacher Setup Team: '{team_name_teacher}'...")
    setup_team_payload = {
        "name": team_name_teacher,
        "students": ["yusuf.kaya", "ece.yilmaz"]
    }
    res = teacher_session.post(f"{BASE_URL}/api/teacher/teams/setup", json=setup_team_payload)
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        print(f"Teacher Setup Team Response: {data}")
        assert data.get("success") is True, "Teacher team setup failed"
        assert data.get("team", {}).get("name") == team_name_teacher, "Team name mismatch"
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)

    # 10. Clean Up / Student leaves team
    print("\n[+] Clean Up: Student leaving team...")
    res = student_session.post(f"{BASE_URL}/api/teams/leave")
    print(f"Status: {res.status_code}")
    try:
        data = res.json()
        assert data.get("success") is True, "Student leave team failed"
        print("[+] Clean Up completed successfully!")
    except Exception as e:
        print(f"[-] Assertion Error: {e}")
        sys.exit(1)

    print("\n=== ALL INTEGRATION TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    run_tests()
