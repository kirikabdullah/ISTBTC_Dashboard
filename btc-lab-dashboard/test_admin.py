import requests, time

BASE = 'http://127.0.0.1:8000'
time.sleep(1)

print("=== STARTING ADMIN TESTS ===")

# 1. Test admin login
s = requests.Session()
r = s.post(f'{BASE}/api/login-submit', json={'username': 'IstanbulBTC123', 'password': 'AdminPassword123!'})
d = r.json()
print('[ADMIN LOGIN]', d)
assert d.get('success') and d.get('role') == 'admin', f'Admin login failed: {d}'
print('[+] Admin login OK')

# 2. Stats
r = s.get(f'{BASE}/api/admin/stats')
d = r.json()
print('[STATS]', d)
assert d.get('success'), 'Stats failed'
assert d['stats']['teachers'] >= 4
assert d['stats']['students'] >= 4
print('[+] Stats OK:', d['stats'])

# 3. Teachers list
r = s.get(f'{BASE}/api/admin/teachers')
d = r.json()
names = [t['username'] for t in d.get('teachers', [])]
print('[TEACHERS]', names)
assert d.get('success'), 'Teachers list failed'
print('[+] Teachers list OK')

# 4. Add new teacher
r = s.post(f'{BASE}/api/admin/teachers/add', json={
    'username': 'test.hoca', 'name': 'Test Hoca', 
    'email': 'test@btc.local', 'password': 'Test1234!'
})
d = r.json()
print('[ADD TEACHER]', d)
assert d.get('success'), f'Add teacher failed: {d}'
print('[+] Add teacher OK')

# 5. Delete teacher
r = s.delete(f'{BASE}/api/admin/users/test.hoca')
d = r.json()
print('[DELETE TEACHER]', d)
assert d.get('success'), 'Delete teacher failed'
print('[+] Delete teacher OK')

# 6. All students
r = s.get(f'{BASE}/api/admin/all-students')
d = r.json()
students = [st['username'] for st in d.get('students', [])]
print('[STUDENTS]', students)
assert d.get('success'), 'All students failed'
print('[+] All students OK')

# 7. Reset password
r = s.post(f'{BASE}/api/admin/reset-password', json={
    'username': 'yusuf.kaya', 'new_password': 'NewPass123!'
})
d = r.json()
print('[RESET PWD]', d)
assert d.get('success'), 'Reset password failed'
print('[+] Reset password OK')

# 8. Student login with new password
s2 = requests.Session()
r = s2.post(f'{BASE}/api/login-submit', json={'username': 'abdullah.kirik', 'password': 'StudentPassword123!'})
d = r.json()
print('[STUDENT LOGIN]', d)
assert d.get('success') and d.get('role') == 'student', f'Student login failed: {d}'
print('[+] Student login with new password OK')

# 9. Teacher must be blocked from admin routes
s3 = requests.Session()
s3.post(f'{BASE}/api/login-submit', json={'username': 'emre.akadal', 'password': 'TeacherPassword123!'})
r = s3.get(f'{BASE}/api/admin/stats')
print('[TEACHER BLOCKED]', r.status_code, r.json().get('error'))
assert r.status_code == 403, 'Admin route should be blocked for teachers!'
print('[+] Teacher blocked from admin routes OK')

print()
print('=== ALL ADMIN TESTS PASSED! ===')
