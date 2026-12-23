def test_public_pages_render(client):
    for path in ('/','/about','/contact','/login','/register','/forgot-password'):
        assert client.get(path).status_code==200, path

def test_student_pages_render(client,login_as):
    login_as("student@test.local","StudentPass123!")
    for path in ('/student/','/student/profile','/student/courses','/student/courses/1','/student/enrollments','/student/grades','/student/announcements','/student/complaints','/change-password'):
        assert client.get(path).status_code==200, path

def test_admin_pages_render(client,login_as):
    login_as("admin@test.local","AdminPass123!")
    for path in ('/admin/','/admin/profile','/admin/settings','/admin/students','/admin/students/2','/admin/courses','/admin/courses/new','/admin/courses/1','/admin/courses/1/edit','/admin/enrollments','/admin/grades','/admin/complaints','/admin/complaints/1','/admin/announcements','/admin/announcements/1/edit','/admin/contact-messages'):
        assert client.get(path).status_code==200, path
