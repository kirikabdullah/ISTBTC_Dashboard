import requests
import sys
import random

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print("=== STARTING TEACHER TEAM MANAGEMENT API TESTS ===")
    
    random_suffix = random.randint(10000, 99999)
    alpha_team_name = f"Alpha_{random_suffix}"
    beta_team_name = f"Beta_{random_suffix}"

    # 1. Login as teacher
    teacher_session = requests.Session()
    login_data = {
        "username": "emre.akadal",
        "password": "TeacherPassword123!"
    }
    
    print("\n[+] Logging in as teacher...")
    res = teacher_session.post(f"{BASE_URL}/api/login-submit", json=login_data)
    assert res.status_code == 200, f"Login failed: {res.status_code}"
    assert res.json().get("success") is True, f"Login response unsuccessful: {res.json()}"
    print("[+] Login successful.")

    # 2. Create a team with no students (empty list)
    print(f"\n[+] Creating team '{alpha_team_name}' with no students...")
    setup_payload = {
        "name": alpha_team_name,
        "students": []
    }
    res = teacher_session.post(f"{BASE_URL}/api/teacher/teams/setup", json=setup_payload)
    assert res.status_code == 200, f"Setup team failed: {res.status_code}"
    team_data = res.json()
    assert team_data.get("success") is True, f"Response unsuccessful: {team_data}"
    alpha_team_id = team_data.get("team", {}).get("id")
    print(f"[+] Team '{alpha_team_name}' created with ID: {alpha_team_id}")


    # 3. Add students to the team
    print(f"\n[+] Adding student 'yusuf.kaya' and 'ece.yilmaz' to {alpha_team_name}...")
    update_payload = {
        "student_usernames": ["yusuf.kaya", "ece.yilmaz"]
    }
    res = teacher_session.post(f"{BASE_URL}/api/teacher/teams/{alpha_team_id}/students", json=update_payload)
    assert res.status_code == 200, f"Update team students failed: {res.status_code}"
    update_data = res.json()
    assert update_data.get("success") is True, f"Response unsuccessful: {update_data}"
    assert set(update_data.get("team", {}).get("members", [])) == {"yusuf.kaya", "ece.yilmaz"}, f"Members mismatch: {update_data}"
    print("[+] Students added successfully.")

    # Verify students' profile shows they are in AlphaTeam
    print(f"\n[+] Verifying students' team association with {alpha_team_name}...")
    res = teacher_session.get(f"{BASE_URL}/api/students")
    assert res.status_code == 200
    students = res.json().get("students", [])
    yusuf = next((s for s in students if s.get("username") == "yusuf.kaya"), None)
    ece = next((s for s in students if s.get("username") == "ece.yilmaz"), None)
    assert yusuf is not None and yusuf.get("team_id") == alpha_team_id, f"yusuf.kaya team_id mismatch"
    assert ece is not None and ece.get("team_id") == alpha_team_id, f"ece.yilmaz team_id mismatch"
    print("[+] Verification successful.")

    # 4. Create another team 'BetaTeam' with 'yusuf.kaya'
    print(f"\n[+] Creating team '{beta_team_name}' with 'yusuf.kaya' (should move from {alpha_team_name})...")
    setup_payload_beta = {
        "name": beta_team_name,
        "students": ["yusuf.kaya"]
    }
    res = teacher_session.post(f"{BASE_URL}/api/teacher/teams/setup", json=setup_payload_beta)
    assert res.status_code == 200
    beta_data = res.json()
    assert beta_data.get("success") is True
    beta_team_id = beta_data.get("team", {}).get("id")
    print(f"[+] '{beta_team_name}' created with ID: {beta_team_id}")

    # Check that yusuf is now in BetaTeam and ece is still in AlphaTeam
    print("\n[+] Verifying team movements...")
    res = teacher_session.get(f"{BASE_URL}/api/students")
    students = res.json().get("students", [])
    yusuf = next((s for s in students if s.get("username") == "yusuf.kaya"), None)
    ece = next((s for s in students if s.get("username") == "ece.yilmaz"), None)
    assert yusuf.get("team_id") == beta_team_id, f"yusuf should be in {beta_team_name} but is in {yusuf.get('team_id')}"
    assert ece.get("team_id") == alpha_team_id, f"ece should be in {alpha_team_name} but is in {ece.get('team_id')}"
    print("[+] Team movement verification successful.")

    # Check members of AlphaTeam is now just ece.yilmaz
    res = teacher_session.get(f"{BASE_URL}/api/teams")
    all_teams = res.json().get("teams", [])
    alpha_team = next((t for t in all_teams if t.get("id") == alpha_team_id), None)
    assert alpha_team is not None, f"{alpha_team_name} not found in teams"
    assert alpha_team.get("members") == ["ece.yilmaz"], f"{alpha_team_name} members should only be ece.yilmaz but got {alpha_team.get('members')}"
    print(f"[+] {alpha_team_name} membership updated correctly in teams.")


    # 5. Delete AlphaTeam
    print(f"\n[+] Deleting team '{alpha_team_name}' ({alpha_team_id})...")
    res = teacher_session.delete(f"{BASE_URL}/api/teacher/teams/{alpha_team_id}")
    assert res.status_code == 200, f"Delete team failed: {res.status_code}"
    assert res.json().get("success") is True
    print(f"[+] '{alpha_team_name}' deleted successfully.")

    # Check ece is now not in any team
    print("\n[+] Verifying student 'ece.yilmaz' team was cleared...")
    res = teacher_session.get(f"{BASE_URL}/api/students")
    students = res.json().get("students", [])
    ece = next((s for s in students if s.get("username") == "ece.yilmaz"), None)
    assert ece.get("team_id") is None, f"ece's team should be None but is {ece.get('team_id')}"
    print("[+] Verification successful.")

    # 6. Delete BetaTeam to clean up
    print(f"\n[+] Deleting team '{beta_team_name}' ({beta_team_id})...")
    res = teacher_session.delete(f"{BASE_URL}/api/teacher/teams/{beta_team_id}")
    assert res.status_code == 200
    assert res.json().get("success") is True
    print(f"[+] '{beta_team_name}' deleted and cleaned up successfully.")


    print("\n=== ALL TEACHER TEAM MANAGEMENT API TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    run_tests()
