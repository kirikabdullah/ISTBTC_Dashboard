// --- BTC LAB - DASHBOARD CONTROLLER ---

document.addEventListener("DOMContentLoaded", () => {
    const session = window.userSession;
    if (!session || !session.role) return;

    // Global Toaster Helper
    function showToast(title, desc, type = "success") {
        const container = document.getElementById("toast-container");
        if (!container) return;
        
        const toast = document.createElement("div");
        toast.className = `toast ${type}`;
        
        let iconClass = "fa-circle-check";
        if (type === "error") iconClass = "fa-circle-exclamation";
        if (type === "warning") iconClass = "fa-triangle-exclamation";
        
        toast.innerHTML = `
            <i class="fa-solid ${iconClass}"></i>
            <div class="toast-content">
                <div class="toast-title">${title}</div>
                <div class="toast-desc">${desc}</div>
            </div>
        `;
        
        container.appendChild(toast);
        setTimeout(() => toast.classList.add("show"), 10);
        
        setTimeout(() => {
            toast.classList.remove("show");
            setTimeout(() => toast.remove(), 300);
        }, 4500);
    }

    // Password Toggle Helper
    function setupPasswordToggle(inputEl, btnEl) {
        if (!inputEl || !btnEl) return;
        btnEl.addEventListener("click", () => {
            const icon = btnEl.querySelector("i");
            if (inputEl.type === "password") {
                inputEl.type = "text";
                icon.className = "fa-regular fa-eye-slash";
            } else {
                inputEl.type = "password";
                icon.className = "fa-regular fa-eye";
            }
        });
    }

    // Button Loading Helper
    function setBtnLoading(btnEl, isLoading, loadingHtml) {
        if (!btnEl) return;
        if (isLoading) {
            btnEl.disabled = true;
            btnEl.setAttribute("data-original-html", btnEl.innerHTML);
            btnEl.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> ${loadingHtml}`;
        } else {
            btnEl.disabled = false;
            btnEl.innerHTML = btnEl.getAttribute("data-original-html") || loadingHtml;
        }
    }

    // Global Load Leaderboard (Teams List)
    async function loadLeaderboard() {
        const studentList = document.getElementById("leaderboard-teams-list");
        const teacherList = document.getElementById("teacher-leaderboard-teams-list");
        if (!studentList && !teacherList) return;

        try {
            const response = await fetch("/api/leaderboard");
            const data = await response.json();

            if (data.success) {
                let html = "";
                if (data.teams.length === 0) {
                    html = `<div class="empty-notes-msg">Henüz kurulmuş bir ekip bulunmuyor.</div>`;
                } else {
                    data.teams.forEach((t, index) => {
                        const rank = index + 1;
                        let medalClass = "";
                        let rankIcon = `${rank}`;
                        if (rank === 1) {
                            medalClass = "rank-gold";
                            rankIcon = `<i class="fa-solid fa-medal"></i>`;
                        } else if (rank === 2) {
                            medalClass = "rank-silver";
                            rankIcon = `<i class="fa-solid fa-medal"></i>`;
                        } else if (rank === 3) {
                            medalClass = "rank-bronze";
                            rankIcon = `<i class="fa-solid fa-medal"></i>`;
                        }

                        const membersToolTip = t.members_names && t.members_names.length > 0
                            ? t.members_names.join(", ")
                            : "Üye yok";

                        html += `
                            <div class="leaderboard-row ${medalClass}" title="Üyeler: ${membersToolTip}">
                                <div class="rank-badge">
                                    ${rankIcon}
                                </div>
                                <div class="team-info">
                                    <span class="team-name">${t.name}</span>
                                    <span class="team-members">${t.member_count} Üye</span>
                                </div>
                            </div>
                        `;
                    });
                }
                if (studentList) studentList.innerHTML = html;
                if (teacherList) teacherList.innerHTML = html;
            }
        } catch (e) {
            const errMsg = `<div class="empty-notes-msg">Liderlik tablosu yüklenirken bağlantı hatası oluştu.</div>`;
            if (studentList) studentList.innerHTML = errMsg;
            if (teacherList) teacherList.innerHTML = errMsg;
        }
    }



    // =====================================================================
    // --- 1. TEACHER DASHBOARD LOGIC ---
    // =====================================================================
    if (session.role === "teacher") {
        let studentsData = [];
        let customClasses = [];
        let sentTasksData = [];
        let currentClassFilter = "all";
        let selectedMgmtClassId = null;

        const gridContainer = document.getElementById("students-grid-container");
        
        // Modals
        const addStudentModal = document.getElementById("add-student-modal");
        const adminResetModal = document.getElementById("admin-reset-modal");
        const sendTaskModal = document.getElementById("send-task-modal");
        const classManagementModal = document.getElementById("class-management-modal");
        
        // Buttons to open/close
        const btnOpenAddModal = document.getElementById("btn-open-add-modal");
        const btnOpenTaskModal = document.getElementById("btn-open-task-modal");
        const btnOpenClassModal = document.getElementById("btn-open-class-modal");
        const btnCloseAddModal = document.getElementById("btn-close-add-modal");
        const btnCloseResetModal = document.getElementById("btn-close-reset-modal");
        const btnCloseTaskModal = document.getElementById("btn-close-task-modal");
        const btnCloseClassModal = document.getElementById("btn-close-class-modal");
        
        // Forms
        const addStudentForm = document.getElementById("add-student-form");
        const adminResetForm = document.getElementById("admin-reset-form");
        const sendTaskForm = document.getElementById("send-task-form");
        const toggleAdminPwdBtn = document.getElementById("toggle-admin-pwd");
        const adminNewPasswordInput = document.getElementById("admin-new-password");

        setupPasswordToggle(adminNewPasswordInput, toggleAdminPwdBtn);

        // Fetch custom classes
        async function loadCustomClasses() {
            try {
                const response = await fetch("/api/teacher/classes");
                const data = await response.json();
                if (data.success) {
                    customClasses = data.classes;
                    renderClassTabs();
                    populateTaskTargetClassDropdown();
                    populateAddStudentClassDropdown();
                }
            } catch (err) {
                console.error("Özel sınıflar yüklenemedi:", err);
            }
        }

        // Render class filter tabs dynamically
        function renderClassTabs() {
            const classTabsList = document.getElementById("class-tabs-list");
            if (!classTabsList) return;
            
            let html = `
                <button class="tab-btn ${currentClassFilter === 'all' ? 'active' : ''}" data-class="all">Tüm Sınıflar</button>
                <button class="tab-btn ${currentClassFilter === '1. Sınıf' ? 'active' : ''}" data-class="1. Sınıf">1. Sınıf</button>
                <button class="tab-btn ${currentClassFilter === '2. Sınıf' ? 'active' : ''}" data-class="2. Sınıf">2. Sınıf</button>
                <button class="tab-btn ${currentClassFilter === '3. Sınıf' ? 'active' : ''}" data-class="3. Sınıf">3. Sınıf</button>
                <button class="tab-btn ${currentClassFilter === '4. Sınıf' ? 'active' : ''}" data-class="4. Sınıf">4. Sınıf</button>
            `;
            
            customClasses.forEach(c => {
                html += `
                    <button class="tab-btn ${currentClassFilter === c.id ? 'active' : ''}" data-class="${c.id}">
                        <i class="fa-solid fa-graduation-cap" style="font-size: 0.8rem; margin-right: 0.25rem;"></i> ${c.name}
                    </button>
                `;
            });
            
            classTabsList.innerHTML = html;
            
            // Re-bind tab click events
            classTabsList.querySelectorAll(".tab-btn").forEach(tab => {
                tab.addEventListener("click", () => {
                    classTabsList.querySelectorAll(".tab-btn").forEach(t => t.classList.remove("active"));
                    tab.classList.add("active");
                    currentClassFilter = tab.getAttribute("data-class");
                    renderStudentsGrid();
                });
            });
        }

        // Populate task target class dropdown
        function populateTaskTargetClassDropdown() {
            const dropdown = document.getElementById("task-target-class");
            if (!dropdown) return;
            
            const currentSelection = dropdown.value;
            
            let html = `
                <option value="all">Tüm Sınıflar</option>
                <option value="1. Sınıf">1. Sınıf</option>
                <option value="2. Sınıf">2. Sınıf</option>
                <option value="3. Sınıf">3. Sınıf</option>
                <option value="4. Sınıf">4. Sınıf</option>
            `;
            
            customClasses.forEach(c => {
                html += `<option value="${c.id}">${c.name}</option>`;
            });
            
            dropdown.innerHTML = html;
            dropdown.value = currentSelection || "all";
        }

        // Populate the class selection in Add Student modal with checkboxes
        function populateAddStudentClassDropdown() {
            const container = document.getElementById("new-stud-classes");
            if (!container) return;
            
            // Keep standard classes, remove old custom classes
            const standardClasses = `
                <label class="class-checkbox-label">
                    <input type="checkbox" value="1. Sınıf" checked> 1. Sınıf
                </label>
                <label class="class-checkbox-label">
                    <input type="checkbox" value="2. Sınıf"> 2. Sınıf
                </label>
                <label class="class-checkbox-label">
                    <input type="checkbox" value="3. Sınıf"> 3. Sınıf
                </label>
                <label class="class-checkbox-label">
                    <input type="checkbox" value="4. Sınıf"> 4. Sınıf
                </label>
            `;
            
            let customHtml = '';
            customClasses.forEach(c => {
                customHtml += `
                    <label class="class-checkbox-label" style="border-color: rgba(251, 191, 36, 0.3);">
                        <input type="checkbox" value="${c.id}"> 
                        <i class="fa-solid fa-graduation-cap" style="color: #fbbf24; margin-right: 4px;"></i> ${c.name}
                    </label>
                `;
            });
            
            container.innerHTML = standardClasses + customHtml;
        }

        // Fetch students list from directory
        async function loadStudents(silent = false) {
            try {
                const response = await fetch("/api/students");
                const data = await response.json();
                
                if (data.success) {
                    studentsData = data.students;
                    renderStudentsGrid();
                } else if (!silent) {
                    showToast("Veri Yükleme Hatası", data.error || "Öğrenciler listelenemedi.", "error");
                }
            } catch (error) {
                if (!silent) {
                    showToast("Bağlantı Hatası", "Dizin verilerine erişilemedi.", "error");
                }
            }
        }

        // Render Student Cards Grid with dynamic online LEDs and notes
        function renderStudentsGrid() {
            gridContainer.innerHTML = "";
            
            const filteredStudents = studentsData.filter(s => {
                if (currentClassFilter === "all") return true;
                if (["1. Sınıf", "2. Sınıf", "3. Sınıf", "4. Sınıf"].includes(currentClassFilter)) {
                    // s.class is now an array
                    return Array.isArray(s.class) ? s.class.includes(currentClassFilter) : s.class === currentClassFilter;
                }
                return s.custom_classes && s.custom_classes.includes(currentClassFilter);
            });

            if (filteredStudents.length === 0) {
                gridContainer.innerHTML = `
                    <div class="empty-notes-msg" style="grid-column: span 3; padding: 3rem;">
                        <i class="fa-solid fa-users-slash" style="font-size: 2rem; color: var(--text-dark); margin-bottom: 1rem;"></i>
                        <p>Bu sınıfa ait kayıtlı öğrenci bulunamadı.</p>
                    </div>
                `;
                return;
            }

            filteredStudents.forEach(student => {
                const card = document.createElement("div");
                card.className = "student-card";
                
                // Online/Offline status LED configuration
                const statusClass = student.is_online ? "online" : "offline";
                const statusText = student.is_online ? "AÇIK" : "KAPALI";
                
                // Build notes list HTML
                let notesHtml = "";
                if (student.notes && student.notes.length > 0) {
                    student.notes.forEach(note => {
                        notesHtml += `
                            <div class="note-item">
                                <div class="note-text-container">
                                    <span class="note-text">${note.text}</span>
                                    <span class="note-meta">${note.teacher_name} • ${note.timestamp}</span>
                                </div>
                                <button class="delete-note-btn" data-student="${student.username}" data-note-id="${note.id}">
                                    <i class="fa-regular fa-trash-can"></i>
                                </button>
                            </div>
                        `;
                    });
                } else {
                    notesHtml = `<div class="empty-notes-msg">Henüz not bırakılmamış.</div>`;
                }

                card.innerHTML = `
                    <div class="student-header">
                        <div class="student-identity">
                            <div class="student-avatar">
                                <i class="fa-solid fa-graduation-cap"></i>
                            </div>
                            <div class="student-name-container">
                                <span class="student-name">${student.name}</span>
                                <span class="student-username">${student.username}</span>
                            </div>
                        </div>
                        <div class="status-indicator ${statusClass}">
                            <span class="led-dot"></span> ${statusText}
                        </div>
                    </div>
                    
                    <div class="student-details">
                        <div class="detail-row">
                            <span class="detail-lbl">E-posta:</span>
                            <span class="detail-val">${student.email || 'Yok'}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-lbl">Sınıf:</span>
                            <span class="detail-val">${Array.isArray(student.class) ? student.class.join(', ') : (student.class || 'Belirtilmemiş')}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-lbl">Ekip:</span>
                            <span class="detail-val" style="color: #a855f7; font-weight: 600;">${student.team_name || 'Yok'}</span>
                        </div>
                    </div>

                    <div class="student-actions" style="grid-template-columns: 1fr; gap: 0.35rem;">
                        <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.35rem;">
                            <button class="action-btn btn-reset-password" data-username="${student.username}" data-name="${student.name}">
                                <i class="fa-solid fa-key"></i> Şifre
                            </button>
                            <button class="action-btn btn-toggle-notes" data-student="${student.username}">
                                <i class="fa-regular fa-message"></i> Notlar (${student.notes ? student.notes.length : 0})
                            </button>
                            <button class="action-btn btn-delete-student" data-username="${student.username}" data-name="${student.name}" style="background: rgba(239, 68, 68, 0.08); border-color: rgba(239, 68, 68, 0.2); color: #fca5a5;">
                                <i class="fa-regular fa-trash-can"></i> Sil
                            </button>
                        </div>
                    </div>

                    <!-- Collapsible Notes Container -->
                    <div class="card-notes-section" id="notes-section-${student.username}">
                        <div class="notes-header">
                            <span>Akademik Notlar / Yorumlar</span>
                        </div>
                        <div class="notes-list">
                            ${notesHtml}
                        </div>
                        <form class="add-note-form" data-student="${student.username}">
                            <input type="text" class="note-input" placeholder="Not bırakın (örn: Sınavda +5)" required>
                            <button type="submit" class="btn-add-note">
                                <i class="fa-solid fa-paper-plane"></i>
                            </button>
                        </form>
                    </div>
                `;

                gridContainer.appendChild(card);
            });

            // Bind actions dynamically after drawing grid
            bindStudentCardActions();
        }

        function bindStudentCardActions() {
            // Admin password reset click
            document.querySelectorAll(".btn-reset-password").forEach(btn => {
                btn.addEventListener("click", () => {
                    const username = btn.getAttribute("data-username");
                    const name = btn.getAttribute("data-name");
                    
                    document.getElementById("reset-target-username").value = username;
                    document.getElementById("reset-target-display").value = `${name} (${username})`;
                    adminNewPasswordInput.value = "Password123!"; // Reset to default placeholder
                    
                    adminResetModal.classList.add("active");
                });
            });



            // Toggle notes section visibility
            document.querySelectorAll(".btn-toggle-notes").forEach(btn => {
                btn.addEventListener("click", () => {
                    const username = btn.getAttribute("data-student");
                    const section = document.getElementById(`notes-section-${username}`);
                    if (section.style.display === "none" || !section.style.display) {
                        section.style.display = "flex";
                    } else {
                        section.style.display = "none";
                    }
                });
            });

            // Delete note action
            document.querySelectorAll(".delete-note-btn").forEach(btn => {
                btn.addEventListener("click", async () => {
                    const username = btn.getAttribute("data-student");
                    const noteId = btn.getAttribute("data-note-id");
                    
                    if (confirm("Bu notu silmek istediğinize emin misiniz?")) {
                        try {
                            const response = await fetch("/api/students/notes", {
                                method: "DELETE",
                                headers: { "Content-Type": "application/json" },
                                body: JSON.stringify({ username: username, note_id: noteId })
                            });
                            const data = await response.json();
                            if (data.success) {
                                showToast("Not Silindi", "Öğrenci notu başarıyla silindi.", "success");
                                loadStudents();
                            } else {
                                showToast("Hata", data.error || "Not silinemedi.", "error");
                            }
                        } catch (e) {
                            showToast("Bağlantı Hatası", "İşlem gerçekleştirilemedi.", "error");
                        }
                    }
                });
            });

            // Delete student action
            document.querySelectorAll(".btn-delete-student").forEach(btn => {
                btn.addEventListener("click", async () => {
                    const username = btn.getAttribute("data-username");
                    const name = btn.getAttribute("data-name");
                    
                    if (confirm(`'${name}' (@${username}) öğrencisini silmek istediğinize emin misiniz? Bu işlem geri alınamaz.`)) {
                        try {
                            const response = await fetch(`/api/students/${encodeURIComponent(username)}`, {
                                method: "DELETE"
                            });
                            const data = await response.json();
                            if (data.success) {
                                showToast("Öğrenci Silindi", `'${name}' başarıyla silindi.`, "success");
                                loadStudents();
                                loadLeaderboard();
                            } else {
                                showToast("Hata", data.error || "Öğrenci silinemedi.", "error");
                            }
                        } catch (e) {
                            showToast("Bağlantı Hatası", "İşlem gerçekleştirilemedi.", "error");
                        }
                    }
                });
            });

            // Add note submission
            document.querySelectorAll(".add-note-form").forEach(form => {
                form.addEventListener("submit", async (e) => {
                    e.preventDefault();
                    const username = form.getAttribute("data-student");
                    const input = form.querySelector(".note-input");
                    const text = input.value.trim();

                    if (!text) return;

                    try {
                        const response = await fetch("/api/students/notes", {
                            method: "POST",
                            headers: { "Content-Type": "application/json" },
                            body: JSON.stringify({ username: username, text: text })
                        });
                        const data = await response.json();
                        if (data.success) {
                            showToast("Not Eklendi", "Öğrenciye not başarıyla iletildi.", "success");
                            input.value = "";
                            loadStudents();
                        } else {
                            showToast("Not Hatası", data.error || "Not eklenemedi.", "error");
                        }
                    } catch (e) {
                        showToast("Bağlantı Hatası", "Not sunucuya kaydedilemedi.", "error");
                    }
                });
            });
        }

        // Add Student form submission
        addStudentForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const name = document.getElementById("new-stud-name").value.trim();
            const username = document.getElementById("new-stud-username").value.trim();
            const email = document.getElementById("new-stud-email").value.trim();
            // Get selected classes from checkboxes
            const classCheckboxes = document.querySelectorAll('#new-stud-classes input[type="checkbox"]:checked');
            const selectedClasses = Array.from(classCheckboxes).map(cb => cb.value);
            if (selectedClasses.length === 0) {
                showToast("Sınıf Seçimi", "En az bir sınıf seçmelisiniz.", "warning");
                return;
            }
            const password = document.getElementById("new-stud-password").value;

            const btnSubmit = document.getElementById("btn-submit-add-student");
            setBtnLoading(btnSubmit, true, "Oluşturuluyor...");

            try {
                const response = await fetch("/api/students/add", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        name: name,
                        username: username,
                        email: email,
                        classes: selectedClasses,
                        password: password
                    })
                });
                const data = await response.json();
                if (data.success) {
                    showToast("Başarılı", `${name} kullanıcısı Active Directory üzerinde aktif olarak oluşturuldu.`, "success");
                    addStudentForm.reset();
                    addStudentModal.classList.remove("active");
                    loadStudents();
                } else {
                    showToast("AD Ekleme Hatası", data.error || "Kullanıcı oluşturulamadı.", "error");
                }
            } catch (err) {
                showToast("Bağlantı Hatası", "Sunucu ile iletişim kurulamadı.", "error");
            } finally {
                setBtnLoading(btnSubmit, false, "Kullanıcıyı Oluştur <i class='fa-solid fa-user-check'></i>");
            }
        });

        // Admin password reset form submission
        adminResetForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const username = document.getElementById("reset-target-username").value;
            const newPassword = adminNewPasswordInput.value;

            const btnSubmit = document.getElementById("btn-submit-admin-reset");
            setBtnLoading(btnSubmit, true, "Güncelleniyor...");

            try {
                const response = await fetch("/api/admin/reset-password", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ username: username, new_password: newPassword })
                });
                const data = await response.json();
                if (data.success) {
                    showToast("Başarılı", `Kullanıcının şifresi Active Directory üzerinde sıfırlandı.`, "success");
                    adminResetModal.classList.remove("active");
                } else {
                    showToast("AD Politikası Hatası", data.error || "Şifre sıfırlanamadı.", "error");
                }
            } catch (err) {
                showToast("Bağlantı Hatası", "Dizin denetleyicisine erişilemedi.", "error");
            } finally {
                setBtnLoading(btnSubmit, false, "Active Directory'de Şifreyi Güncelle <i class='fa-solid fa-cloud-arrow-up'></i>");
            }
        });

        // Send task form submission
        sendTaskForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const targetClass = document.getElementById("task-target-class").value;
            const type = document.getElementById("task-type").value;
            const title = document.getElementById("task-title").value.trim();
            const badge = document.getElementById("task-badge").value.trim();
            const text = document.getElementById("task-text").value.trim();

            const btnSubmit = document.getElementById("btn-submit-send-task");
            setBtnLoading(btnSubmit, true, "Gönderiliyor...");

            try {
                const response = await fetch("/api/teacher/send-task", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        class_name: targetClass,
                        type: type,
                        title: title,
                        badge: badge,
                        text: text
                    })
                });
                const data = await response.json();
                if (data.success) {
                    showToast("Başarılı", data.message || "Görev başarıyla gönderildi.", "success");
                    sendTaskForm.reset();
                    sendTaskModal.classList.remove("active");
                    loadTeacherSentTasks();
                } else {
                    showToast("Gönderim Hatası", data.error || "Görev gönderilemedi.", "error");
                }
            } catch (err) {
                showToast("Bağlantı Hatası", "Sunucu ile iletişim kurulamadı.", "error");
            } finally {
                setBtnLoading(btnSubmit, false, "Görevi Sınıfa Gönder <i class='fa-solid fa-paper-plane'></i>");
            }
        });

        // --- Class Management Modal Logic ---
        function renderMgmtClassList() {
            const listContainer = document.getElementById("mgmt-class-list");
            if (!listContainer) return;
            
            listContainer.innerHTML = "";
            if (customClasses.length === 0) {
                listContainer.innerHTML = `<div class="empty-notes-msg" style="padding: 1rem 0;">Kayıtlı sınıfınız bulunmuyor.</div>`;
                return;
            }
            
            customClasses.forEach(c => {
                const item = document.createElement("div");
                item.className = `class-mgmt-item ${selectedMgmtClassId === c.id ? 'active' : ''}`;
                item.setAttribute("data-id", c.id);
                item.innerHTML = `
                    <span class="class-mgmt-item-name">${c.name}</span>
                    <button class="class-delete-btn" data-id="${c.id}" title="Sınıfı Sil">
                        <i class="fa-regular fa-trash-can"></i>
                    </button>
                `;
                
                item.addEventListener("click", (e) => {
                    if (e.target.closest(".class-delete-btn")) return;
                    
                    selectedMgmtClassId = c.id;
                    document.querySelectorAll(".class-mgmt-item").forEach(el => el.classList.remove("active"));
                    item.classList.add("active");
                    
                    openMgmtStudentSelection(c);
                });
                
                listContainer.appendChild(item);
            });
            
            // Delete class handler
            listContainer.querySelectorAll(".class-delete-btn").forEach(btn => {
                btn.addEventListener("click", async (e) => {
                    e.stopPropagation();
                    const classId = btn.getAttribute("data-id");
                    const cls = customClasses.find(c => c.id === classId);
                    if (!cls) return;
                    
                    if (confirm(`'${cls.name}' sınıfını silmek istediğinize emin misiniz? Sınıf silindiğinde bu sınıfa gönderdiğiniz ödevler de silinecektir.`)) {
                        try {
                            const response = await fetch(`/api/teacher/classes/${classId}`, {
                                method: "DELETE"
                            });
                            const data = await response.json();
                            if (data.success) {
                                showToast("Sınıf Silindi", `'${cls.name}' sınıfı başarıyla silindi.`, "success");
                                if (selectedMgmtClassId === classId) {
                                    selectedMgmtClassId = null;
                                    document.getElementById("mgmt-students-section").style.display = "none";
                                    document.getElementById("mgmt-students-placeholder").style.display = "flex";
                                }
                                await loadCustomClasses();
                                renderMgmtClassList();
                                renderStudentsGrid();
                            } else {
                                showToast("Hata", data.error || "Sınıf silinemedi.", "error");
                            }
                        } catch (err) {
                            showToast("Bağlantı Hatası", "Sınıf silinemedi.", "error");
                        }
                    }
                });
            });
        }

        function openMgmtStudentSelection(cls) {
            document.getElementById("mgmt-students-placeholder").style.display = "none";
            document.getElementById("mgmt-students-section").style.display = "flex";
            document.getElementById("mgmt-selected-class-title").innerHTML = `<i class="fa-solid fa-users"></i> ${cls.name} Öğrencileri`;
            
            renderMgmtStudentChecklist(cls);
        }

        function renderMgmtStudentChecklist(cls) {
            const checklistContainer = document.getElementById("mgmt-student-checklist");
            if (!checklistContainer) return;
            
            const searchValue = document.getElementById("mgmt-student-search").value.toLowerCase().trim();
            
            checklistContainer.innerHTML = "";
            
            const filteredStudents = studentsData.filter(s => {
                return s.name.toLowerCase().includes(searchValue) || s.username.toLowerCase().includes(searchValue);
            });
            
            if (filteredStudents.length === 0) {
                checklistContainer.innerHTML = `<div class="empty-notes-msg" style="padding: 1.5rem 0;">Öğrenci bulunamadı.</div>`;
                return;
            }
            
            filteredStudents.forEach(s => {
                const isEnrolled = cls.student_usernames.includes(s.username);
                
                const item = document.createElement("label");
                item.className = "student-checklist-item";
                item.innerHTML = `
                    <input type="checkbox" value="${s.username}" ${isEnrolled ? 'checked' : ''}>
                    <div class="student-checklist-label">
                        <span class="student-checklist-name">${s.name}</span>
                        <span class="student-checklist-details">${s.username} • ${s.class || 'Sınıfsız'}</span>
                    </div>
                `;
                
                checklistContainer.appendChild(item);
            });
        }

        // Create class form
        const createClassForm = document.getElementById("create-class-form");
        if (createClassForm) {
            createClassForm.addEventListener("submit", async (e) => {
                e.preventDefault();
                const nameInput = document.getElementById("new-class-name");
                const name = nameInput.value.trim();
                if (!name) return;
                
                const btnSubmit = document.getElementById("btn-create-class");
                setBtnLoading(btnSubmit, true, "Ekleniyor");
                
                try {
                    const response = await fetch("/api/teacher/classes", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ name: name })
                    });
                    const data = await response.json();
                    if (data.success) {
                        showToast("Sınıf Oluşturuldu", `'${name}' sınıfı başarıyla oluşturuldu.`, "success");
                        nameInput.value = "";
                        selectedMgmtClassId = data.class.id;
                        await loadCustomClasses();
                        renderMgmtClassList();
                        openMgmtStudentSelection(data.class);
                    } else {
                        showToast("Hata", data.error || "Sınıf oluşturulamadı.", "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sınıf oluşturulamadı.", "error");
                } finally {
                    setBtnLoading(btnSubmit, false, `<i class="fa-solid fa-plus"></i> Ekle`);
                }
            });
        }

        // Save class students
        const btnSaveClassStudents = document.getElementById("btn-save-class-students");
        if (btnSaveClassStudents) {
            btnSaveClassStudents.addEventListener("click", async () => {
                if (!selectedMgmtClassId) return;
                const cls = customClasses.find(c => c.id === selectedMgmtClassId);
                if (!cls) return;
                
                const checkedCheckboxes = document.querySelectorAll("#mgmt-student-checklist input[type='checkbox']:checked");
                const studentUsernames = Array.from(checkedCheckboxes).map(cb => cb.value);
                
                setBtnLoading(btnSaveClassStudents, true, "Kaydediliyor...");
                
                try {
                    const response = await fetch(`/api/teacher/classes/${selectedMgmtClassId}/students`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ student_usernames: studentUsernames })
                    });
                    const data = await response.json();
                    if (data.success) {
                        showToast("Değişiklikler Kaydedildi", `'${cls.name}' sınıfı öğrenci listesi güncellendi.`, "success");
                        await loadCustomClasses();
                        await loadStudents();
                    } else {
                        showToast("Hata", data.error || "Değişiklikler kaydedilemedi.", "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sunucu ile iletişim kurulamadı.", "error");
                } finally {
                    setBtnLoading(btnSaveClassStudents, false, `Öğrencileri Sınıfa Kaydet <i class="fa-solid fa-floppy-disk"></i>`);
                }
            });
        }

        // Search within student checklist
        const mgmtStudentSearch = document.getElementById("mgmt-student-search");
        if (mgmtStudentSearch) {
            mgmtStudentSearch.addEventListener("input", () => {
                if (!selectedMgmtClassId) return;
                const cls = customClasses.find(c => c.id === selectedMgmtClassId);
                if (cls) {
                    renderMgmtStudentChecklist(cls);
                }
            });
        }

        // --- Teacher Sent Tasks Controller ---
        async function loadTeacherSentTasks(silent = false) {
            try {
                const response = await fetch("/api/teacher/tasks");
                const data = await response.json();
                if (data.success) {
                    sentTasksData = data.tasks;
                    renderTeacherSentTasks();
                }
            } catch (err) {
                console.error("Gönderilen görevler yüklenemedi:", err);
            }
        }

        function renderTeacherSentTasks() {
            const container = document.getElementById("teacher-sent-tasks-container");
            if (!container) return;
            
            if (sentTasksData.length === 0) {
                container.innerHTML = `
                    <div class="empty-notes-msg" style="padding: 2rem;">
                        <p>Henüz gönderilmiş bir görev veya ödev bulunmamaktadır.</p>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = "";
            
            sentTasksData.forEach(task => {
                const item = document.createElement("div");
                item.className = "sent-task-item";
                
                let targetDisplayName = task.class_name;
                if (task.class_name === "all") {
                    targetDisplayName = "Tüm Sınıflar";
                } else if (["1. Sınıf", "2. Sınıf", "3. Sınıf", "4. Sınıf"].includes(task.class_name)) {
                    targetDisplayName = task.class_name;
                } else {
                    const customCls = customClasses.find(c => c.id === task.class_name);
                    if (customCls) {
                        targetDisplayName = customCls.name;
                    }
                }
                
                item.innerHTML = `
                    <div class="sent-task-badge-color ${task.type}"></div>
                    <div class="sent-task-content">
                        <div class="sent-task-meta">
                            <span class="sent-task-target">${targetDisplayName}</span>
                            <span class="sent-task-due"><i class="fa-regular fa-clock"></i> ${task.badge}</span>
                            <span style="font-size: 0.7rem; color: var(--text-muted);">${task.timestamp || ''}</span>
                        </div>
                        <span class="sent-task-title">${task.title}</span>
                        <span class="sent-task-text">${task.text}</span>
                    </div>
                    <button class="sent-task-delete-btn" data-id="${task.id}" title="Görevi Sil">
                        <i class="fa-regular fa-trash-can"></i>
                    </button>
                `;
                
                container.appendChild(item);
            });
            
            // Bind deletion handlers for sent tasks (cascading deletion)
            container.querySelectorAll(".sent-task-delete-btn").forEach(btn => {
                btn.addEventListener("click", async () => {
                    const taskId = btn.getAttribute("data-id");
                    if (confirm("Bu görevi silmek istediğinize emin misiniz? Bu işlem, görevi alan tüm öğrencilerin panellerinden de kaldıracaktır.")) {
                        try {
                            const response = await fetch(`/api/teacher/tasks/${taskId}`, {
                                method: "DELETE"
                            });
                            const data = await response.json();
                            if (data.success) {
                                showToast("Görev Silindi", "Görev başarıyla silindi ve tüm öğrencilerin ekranlarından kaldırıldı.", "success");
                                loadTeacherSentTasks();
                            } else {
                                showToast("Hata", data.error || "Görev silinemedi.", "error");
                            }
                        } catch (err) {
                            showToast("Bağlantı Hatası", "Görev silinemedi.", "error");
                        }
                    }
                });
            });
        }

        // Modal Triggers
        btnOpenAddModal.addEventListener("click", () => addStudentModal.classList.add("active"));
        btnCloseAddModal.addEventListener("click", () => addStudentModal.classList.remove("active"));
        btnCloseResetModal.addEventListener("click", () => adminResetModal.classList.remove("active"));
        
        btnOpenTaskModal.addEventListener("click", () => {
            document.getElementById("task-target-class").value = currentClassFilter;
            sendTaskModal.classList.add("active");
        });
        btnCloseTaskModal.addEventListener("click", () => sendTaskModal.classList.remove("active"));

        if (btnOpenClassModal) {
            btnOpenClassModal.addEventListener("click", () => {
                selectedMgmtClassId = null;
                classManagementModal.classList.add("active");
                renderMgmtClassList();
                document.getElementById("mgmt-students-section").style.display = "none";
                document.getElementById("mgmt-students-placeholder").style.display = "flex";
            });
        }
        if (btnCloseClassModal) {
            btnCloseClassModal.addEventListener("click", () => {
                classManagementModal.classList.remove("active");
            });
        }



        // Team Setup Modal Logic (Repurposed as Team Management)
        const teamSetupModal = document.getElementById("team-setup-modal");
        const btnOpenTeamSetupModal = document.getElementById("btn-open-team-setup-modal");
        const btnCloseTeamSetupModal = document.getElementById("btn-close-team-setup-modal");
        
        let teamsData = [];
        let selectedMgmtTeamId = null;

        async function loadTeams() {
            try {
                const response = await fetch("/api/teams");
                const data = await response.json();
                if (data.success) {
                    teamsData = data.teams;
                }
            } catch (err) {
                console.error("Ekipler yüklenemedi:", err);
            }
        }

        function renderMgmtTeamList() {
            const listContainer = document.getElementById("mgmt-team-list");
            if (!listContainer) return;
            
            listContainer.innerHTML = "";
            if (teamsData.length === 0) {
                listContainer.innerHTML = `<div class="empty-notes-msg" style="padding: 1rem 0;">Kayıtlı ekip bulunmuyor.</div>`;
                return;
            }
            
            teamsData.forEach(t => {
                const item = document.createElement("div");
                item.className = `class-mgmt-item ${selectedMgmtTeamId === t.id ? 'active' : ''}`;
                item.setAttribute("data-id", t.id);
                item.innerHTML = `
                    <span class="class-mgmt-item-name">${t.name}</span>
                    <button class="class-delete-btn team-delete-btn" data-id="${t.id}" title="Ekibi Sil" style="color: var(--accent-orange); background: transparent; border: none; cursor: pointer; font-size: 0.85rem;">
                        <i class="fa-regular fa-trash-can"></i>
                    </button>
                `;
                
                item.addEventListener("click", (e) => {
                    if (e.target.closest(".team-delete-btn")) return;
                    
                    selectedMgmtTeamId = t.id;
                    document.querySelectorAll("#mgmt-team-list .class-mgmt-item").forEach(el => el.classList.remove("active"));
                    item.classList.add("active");
                    
                    openMgmtTeamSelection(t);
                });
                
                listContainer.appendChild(item);
            });
            
            // Delete team handler
            listContainer.querySelectorAll(".team-delete-btn").forEach(btn => {
                btn.addEventListener("click", async (e) => {
                    e.stopPropagation();
                    const teamId = btn.getAttribute("data-id");
                    const team = teamsData.find(t => t.id === teamId);
                    if (!team) return;
                    
                    if (confirm(`'${team.name}' ekibini silmek istediğinize emin misiniz? Ekip silindiğinde üyelerin ekip bağları kaldırılacaktır.`)) {
                        try {
                            const response = await fetch(`/api/teacher/teams/${teamId}`, {
                                method: "DELETE"
                            });
                            const data = await response.json();
                            if (data.success) {
                                showToast("Ekip Silindi", `'${team.name}' ekibi başarıyla silindi.`, "success");
                                if (selectedMgmtTeamId === teamId) {
                                    selectedMgmtTeamId = null;
                                    document.getElementById("mgmt-team-details-section").style.display = "none";
                                    document.getElementById("mgmt-team-placeholder").style.display = "flex";
                                }
                                await loadTeams();
                                renderMgmtTeamList();
                                await loadStudents(true);
                                loadLeaderboard();
                            } else {
                                showToast("Hata", data.error || "Ekip silinemedi.", "error");
                            }
                        } catch (err) {
                            showToast("Bağlantı Hatası", "Ekip silinemedi.", "error");
                        }
                    }
                });
            });
        }

        function openMgmtTeamSelection(team) {
            document.getElementById("mgmt-team-placeholder").style.display = "none";
            document.getElementById("mgmt-team-details-section").style.display = "flex";
            document.getElementById("mgmt-selected-team-title").innerHTML = `<i class="fa-solid fa-users-viewfinder"></i> ${team.name} Üyeleri`;
            
            // Clear fields if needed
            
            renderMgmtTeamStudentChecklist(team);
        }

        function renderMgmtTeamStudentChecklist(team) {
            const checklistContainer = document.getElementById("mgmt-team-student-checklist");
            if (!checklistContainer) return;
            
            const searchInput = document.getElementById("mgmt-team-student-search");
            const searchValue = searchInput ? searchInput.value.toLowerCase().trim() : "";
            
            checklistContainer.innerHTML = "";
            
            const filteredStudents = studentsData.filter(s => {
                return s.name.toLowerCase().includes(searchValue) || s.username.toLowerCase().includes(searchValue);
            });
            
            if (filteredStudents.length === 0) {
                checklistContainer.innerHTML = `<div class="empty-notes-msg" style="padding: 1.5rem 0;">Öğrenci bulunamadı.</div>`;
                return;
            }
            
            filteredStudents.forEach(s => {
                const isMember = team.members && team.members.includes(s.username);
                
                const item = document.createElement("label");
                item.className = "student-checklist-item";
                item.innerHTML = `
                    <input type="checkbox" value="${s.username}" ${isMember ? 'checked' : ''}>
                    <div class="student-checklist-label">
                        <span class="student-checklist-name">${s.name}</span>
                        <span class="student-checklist-details">${s.username} • ${s.class || 'Sınıfsız'} ${s.team_name && !isMember ? `(Mevcut: ${s.team_name})` : ''}</span>
                    </div>
                `;
                
                checklistContainer.appendChild(item);
            });
        }

        if (btnOpenTeamSetupModal) {
            btnOpenTeamSetupModal.addEventListener("click", async () => {
                selectedMgmtTeamId = null;
                document.getElementById("mgmt-team-details-section").style.display = "none";
                document.getElementById("mgmt-team-placeholder").style.display = "flex";
                
                const searchInput = document.getElementById("mgmt-team-student-search");
                if (searchInput) searchInput.value = "";
                
                await loadTeams();
                renderMgmtTeamList();
                
                teamSetupModal.classList.add("active");
            });
        }

        if (btnCloseTeamSetupModal) {
            btnCloseTeamSetupModal.addEventListener("click", () => teamSetupModal.classList.remove("active"));
        }

        // Create Team Form
        const mgmtCreateTeamForm = document.getElementById("mgmt-create-team-form");
        if (mgmtCreateTeamForm) {
            mgmtCreateTeamForm.addEventListener("submit", async (e) => {
                e.preventDefault();
                const nameInput = document.getElementById("mgmt-new-team-name");
                const name = nameInput.value.trim();
                if (!name) return;
                
                const btnSubmit = document.getElementById("btn-mgmt-create-team");
                setBtnLoading(btnSubmit, true, "Ekl.");
                
                try {
                    const response = await fetch("/api/teacher/teams/setup", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ name: name, students: [] })
                    });
                    const data = await response.json();
                    if (data.success) {
                        showToast("Ekip Oluşturuldu", `'${name}' ekibi başarıyla oluşturuldu.`, "success");
                        nameInput.value = "";
                        selectedMgmtTeamId = data.team.id;
                        await loadTeams();
                        renderMgmtTeamList();
                        openMgmtTeamSelection(data.team);
                        loadLeaderboard();
                    } else {
                        showToast("Hata", data.error || "Ekip oluşturulamadı.", "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sunucu ile iletişim kurulamadı.", "error");
                } finally {
                    setBtnLoading(btnSubmit, false, `<i class="fa-solid fa-plus"></i> Ekle`);
                }
            });
        }

        // Save Team Students
        const btnSaveTeamStudents = document.getElementById("btn-save-team-students");
        if (btnSaveTeamStudents) {
            btnSaveTeamStudents.addEventListener("click", async () => {
                if (!selectedMgmtTeamId) return;
                const team = teamsData.find(t => t.id === selectedMgmtTeamId);
                if (!team) return;
                
                const checkedCheckboxes = document.querySelectorAll("#mgmt-team-student-checklist input[type='checkbox']:checked");
                const studentUsernames = Array.from(checkedCheckboxes).map(cb => cb.value);
                
                setBtnLoading(btnSaveTeamStudents, true, "Kaydediliyor...");
                
                try {
                    const response = await fetch(`/api/teacher/teams/${selectedMgmtTeamId}/students`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ student_usernames: studentUsernames })
                    });
                    const data = await response.json();
                    if (data.success) {
                        showToast("Değişiklikler Kaydedildi", `'${team.name}' ekibi üye listesi güncellendi.`, "success");
                        await loadTeams();
                        await loadStudents(true);
                        loadLeaderboard();
                    } else {
                        showToast("Hata", data.error || "Değişiklikler kaydedilemedi.", "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sunucu ile iletişim kurulamadı.", "error");
                } finally {
                    setBtnLoading(btnSaveTeamStudents, false, `Üyeleri Kaydet <i class="fa-solid fa-floppy-disk"></i>`);
                }
            });
        }



        // Search within team student checklist
        const mgmtTeamStudentSearch = document.getElementById("mgmt-team-student-search");
        if (mgmtTeamStudentSearch) {
            mgmtTeamStudentSearch.addEventListener("input", () => {
                if (!selectedMgmtTeamId) return;
                const team = teamsData.find(t => t.id === selectedMgmtTeamId);
                if (team) {
                    renderMgmtTeamStudentChecklist(team);
                }
            });
        }

        // Close modal on background click
        window.addEventListener("click", (e) => {
            if (e.target === addStudentModal) addStudentModal.classList.remove("active");
            if (e.target === adminResetModal) adminResetModal.classList.remove("active");
            if (e.target === sendTaskModal) sendTaskModal.classList.remove("active");
            if (e.target === classManagementModal) classManagementModal.classList.remove("active");
            if (e.target === teamSetupModal) teamSetupModal.classList.remove("active");
        });

        // Initial setup
        loadCustomClasses().then(() => {
            loadStudents();
            loadTeacherSentTasks();
            loadLeaderboard();
        });

        // Periodically refresh list every 5 seconds for online LEDs and notes
        setInterval(() => {
            loadStudents(true);
            loadTeacherSentTasks(true);
            loadLeaderboard();
        }, 5000);

    }


    // =====================================================================
    // --- 2. STUDENT DASHBOARD LOGIC ---
    // =====================================================================
    if (session.role === "student") {
        const changePwdForm = document.getElementById("student-change-pwd-form");
        const studNewPwd = document.getElementById("stud-new-pwd");
        const studConfirmPwd = document.getElementById("stud-confirm-pwd");
        const btnSubmitPwd = document.getElementById("btn-submit-stud-pwd");
        
        const toggleStudPwd1 = document.getElementById("toggle-stud-pwd-1");
        const toggleStudPwd2 = document.getElementById("toggle-stud-pwd-2");
        const pwdStrengthBar = document.getElementById("pwd-strength-bar");
        const pwdStrengthTxt = document.getElementById("pwd-strength-txt");
        
        const reqLength = document.getElementById("req-length");
        const reqUpper = document.getElementById("req-upper");
        const reqNumber = document.getElementById("req-number");
        const reqSpecial = document.getElementById("req-special");

        const tasksContainer = document.getElementById("student-tasks-container");

        setupPasswordToggle(studNewPwd, toggleStudPwd1);
        setupPasswordToggle(studConfirmPwd, toggleStudPwd2);

        // Fetch student dashboard tasks and state
        async function loadStudentDashboard() {
            if (!tasksContainer) return;
            try {
                const response = await fetch("/api/student/dashboard");
                const data = await response.json();
                
                if (data.success && data.tasks) {
                    renderTasks(data.tasks);
                } else {
                    tasksContainer.innerHTML = `<div class="empty-notes-msg" style="grid-column: span 3; padding: 2rem;">Görevler yüklenirken hata oluştu.</div>`;
                }
            } catch (error) {
                tasksContainer.innerHTML = `<div class="empty-notes-msg" style="grid-column: span 3; padding: 2rem;">Bağlantı hatası: Görevler alınamadı.</div>`;
            }
        }

        // Render dashboard task cards
        function renderTasks(tasks) {
            tasksContainer.innerHTML = "";
            if (tasks.length === 0) {
                tasksContainer.innerHTML = `
                    <div class="empty-notes-msg" style="grid-column: span 3; padding: 2rem;">
                        <i class="fa-solid fa-circle-check" style="font-size: 1.5rem; color: var(--status-green); margin-bottom: 0.5rem;"></i>
                        <p>Harika! Bugün yapmanız gereken herhangi bir acil görev bulunmuyor.</p>
                    </div>
                `;
                return;
            }
            
            tasks.forEach(task => {
                const card = document.createElement("div");
                card.className = `task-action-card ${task.type}`;
                card.innerHTML = `
                    <div class="task-card-header">
                        <div class="task-card-title-group">
                            <i class="${task.icon} task-card-icon"></i>
                            <span class="task-card-title">${task.title}</span>
                        </div>
                        <div style="display: flex; align-items: center; gap: 0.75rem;">
                            <span class="task-card-badge">${task.badge}</span>
                            <button class="complete-task-btn" data-task-id="${task.id}" title="Görevi Tamamla / Gizle" style="background: none; border: none; color: var(--text-muted); cursor: pointer; transition: color 0.2s;">
                                <i class="fa-solid fa-check"></i>
                            </button>
                        </div>
                    </div>
                    <div class="task-card-body">
                        ${task.text}
                    </div>
                    ${task.teacher_name ? `
                        <div class="task-card-teacher">
                            <i class="fa-solid fa-user-tie"></i>
                            <span>Gönderen: ${task.teacher_name}</span>
                        </div>
                    ` : ''}
                `;
                tasksContainer.appendChild(card);
            });

            // Add event listeners to complete buttons
            document.querySelectorAll(".complete-task-btn").forEach(btn => {
                btn.addEventListener("click", async (e) => {
                    const taskId = e.currentTarget.getAttribute("data-task-id");
                    const icon = e.currentTarget.querySelector("i");
                    icon.className = "fa-solid fa-spinner fa-spin";
                    try {
                        const res = await fetch(`/api/student/tasks/${taskId}/complete`, { method: "POST" });
                        const data = await res.json();
                        if (data.success) {
                            loadStudentDashboard();
                        } else {
                            showToast("Hata", data.error || "Görev tamamlanamadı.", "error");
                            icon.className = "fa-solid fa-check";
                        }
                    } catch (err) {
                        showToast("Bağlantı Hatası", "Sunucuya ulaşılamadı.", "error");
                        icon.className = "fa-solid fa-check";
                    }
                });
            });
        }

        // Periodic Active Session Heartbeat (tells server this student is online)
        async function sendHeartbeat() {
            try {
                await fetch("/api/heartbeat", { method: "POST" });
            } catch (e) {
                // Fail silently on background connection drop
            }
        }

        // Live Password checker and auditor
        studNewPwd.addEventListener("input", validateAndRateStudentPassword);
        studConfirmPwd.addEventListener("input", validateAndRateStudentPassword);

        function validateAndRateStudentPassword() {
            const pwd = studNewPwd.value;
            const confirmPwd = studConfirmPwd.value;

            const criteria = {
                length: pwd.length >= 8,
                upper: /[A-Z]/.test(pwd),
                number: /[0-9]/.test(pwd),
                special: /[!@#$%^&*(),.?":{}|<>]/.test(pwd)
            };

            updateCriteriaUI(reqLength, criteria.length);
            updateCriteriaUI(reqUpper, criteria.upper);
            updateCriteriaUI(reqNumber, criteria.number);
            updateCriteriaUI(reqSpecial, criteria.special);

            let score = 0;
            if (criteria.length) score++;
            if (criteria.upper) score++;
            if (criteria.number) score++;
            if (criteria.special) score++;

            if (pwd.length === 0) {
                pwdStrengthBar.style.width = "0%";
                pwdStrengthBar.style.backgroundColor = "transparent";
                pwdStrengthTxt.textContent = "Çok Zayıf";
                pwdStrengthTxt.className = "strength-low";
            } else if (score <= 1) {
                pwdStrengthBar.style.width = "25%";
                pwdStrengthBar.style.backgroundColor = "var(--status-red)";
                pwdStrengthTxt.textContent = "Zayıf 🔴";
                pwdStrengthTxt.className = "strength-low";
            } else if (score === 2) {
                pwdStrengthBar.style.width = "50%";
                pwdStrengthBar.style.backgroundColor = "var(--status-orange)";
                pwdStrengthTxt.textContent = "Orta 🟡";
                pwdStrengthTxt.className = "strength-medium";
            } else if (score === 3) {
                pwdStrengthBar.style.width = "75%";
                pwdStrengthBar.style.backgroundColor = "var(--accent-cyan)";
                pwdStrengthTxt.textContent = "Güçlü 🔵";
                pwdStrengthTxt.className = "strength-high";
            } else if (score === 4) {
                pwdStrengthBar.style.width = "100%";
                pwdStrengthBar.style.backgroundColor = "var(--status-green)";
                pwdStrengthTxt.textContent = "Mükemmel 🟢";
                pwdStrengthTxt.className = "strength-high";
            }

            const allCriteriaMet = criteria.length && criteria.upper && criteria.number && criteria.special;
            const matches = pwd === confirmPwd && pwd.length > 0;

            btnSubmitPwd.disabled = !(allCriteriaMet && matches);
        }

        function updateCriteriaUI(element, isMet) {
            const icon = element.querySelector("i");
            if (isMet) {
                element.classList.add("met");
                icon.className = "fa-solid fa-circle-check status-check";
            } else {
                element.classList.remove("met");
                icon.className = "fa-solid fa-circle-xmark status-x";
            }
        }

        // Submit password change
        changePwdForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const password = studNewPwd.value;
            setBtnLoading(btnSubmitPwd, true, "Şifre güncelleniyor...");

            try {
                const response = await fetch("/api/change-password", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ new_password: password })
                });

                const data = await response.json();
                if (data.success) {
                    showToast("Başarılı", "Şifreniz Active Directory üzerinde başarıyla güncellendi.", "success");
                    changePwdForm.reset();
                    validateAndRateStudentPassword();
                } else {
                    showToast("Dizin Hatası", data.error || "Şifreniz güncellenemedi.", "error");
                }
            } catch (err) {
                showToast("Bağlantı Hatası", "Dizin denetleyicisi ile iletişim kurulamadı.", "error");
            } finally {
                setBtnLoading(btnSubmitPwd, false, "Şifremi AD Üzerinde Güncelle <i class='fa-solid fa-cloud-arrow-up'></i>");
            }
        });


        // Load Student's Team info or Join/Create forms
        async function loadStudentTeam() {
            const teamContainer = document.getElementById("student-team-container");
            if (!teamContainer) return;
            
            try {
                const infoRes = await fetch("/api/student/info");
                const infoData = await infoRes.json();
                
                if (infoData.success) {
                    const profile = infoData.profile;
                    
                    if (profile.team_id) {
                        // Student is in a team - fetch team details
                        const teamsRes = await fetch("/api/teams");
                        const teamsData = await teamsRes.json();
                        const myTeam = teamsData.teams.find(t => t.id === profile.team_id);
                        
                        if (myTeam) {
                            let membersList = myTeam.members_names && myTeam.members_names.length > 0
                                ? myTeam.members_names.map(name => `<span class="team-member-tag"><i class="fa-solid fa-user"></i> ${name}</span>`).join(" ")
                                : myTeam.members.map(m => `<span class="team-member-tag"><i class="fa-solid fa-user"></i> ${m}</span>`).join(" ");
                                
                            teamContainer.innerHTML = `
                                <div class="team-card-inner" style="background: rgba(0,0,0,0.3); padding: 1rem; border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); display: flex; flex-direction: column; gap: 1rem;">
                                    <div style="display: flex; justify-content: space-between; align-items: center;">
                                        <h4 style="color: white; margin: 0; font-size: 1.1rem;"><i class="fa-solid fa-users"></i> ${myTeam.name}</h4>
                                    </div>
                                    <div style="font-size: 0.85rem; color: var(--text-muted);">
                                        <div style="margin-bottom: 0.5rem; font-weight: 600; color: var(--text-dark);">Ekip Üyeleri:</div>
                                        <div style="display: flex; flex-wrap: wrap; gap: 0.4rem;">
                                            ${membersList}
                                        </div>
                                    </div>
                                    <button class="action-btn" id="btn-leave-team" style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); color: #fca5a5; width: 100%;">
                                        <i class="fa-solid fa-arrow-right-from-bracket"></i> Ekipten Ayrıl
                                    </button>
                                </div>
                            `;
                            
                            document.getElementById("btn-leave-team").addEventListener("click", async () => {
                                if (confirm("Bu ekipten ayrılmak istediğinize emin misiniz?")) {
                                    try {
                                        const res = await fetch("/api/teams/leave", { method: "POST" });
                                        const data = await res.json();
                                        if (data.success) {
                                            showToast("Ayrıldınız", "Ekipten başarıyla ayrıldınız.", "success");
                                            loadStudentTeam();
                                            loadLeaderboard();
                                        } else {
                                            showToast("Hata", data.error || "Ayrılma işlemi başarısız.", "error");
                                        }
                                    } catch(e) {
                                        showToast("Bağlantı Hatası", "İşlem gerçekleştirilemedi.", "error");
                                    }
                                }
                            });
                        } else {
                            teamContainer.innerHTML = `<div class="empty-notes-msg">Ekip bilgisi alınamadı.</div>`;
                        }
                    } else {
                        // Student is not in a team - show Join / Create inputs
                        const teamsRes = await fetch("/api/teams");
                        const teamsData = await teamsRes.json();
                        
                        let optionsHtml = teamsData.teams.map(t => `<option value="${t.id}">${t.name} (${t.member_count} Üye)</option>`).join("");
                        
                        teamContainer.innerHTML = `
                            <div class="no-team-wrapper" style="display: flex; flex-direction: column; gap: 1.25rem;">
                                <p style="font-size: 0.85rem; color: var(--text-muted); line-height: 1.4; margin: 0;">
                                    Şu an herhangi bir ekibe üye değilsiniz. Liderlik sıralamasına girmek için mevcut bir ekibe katılabilir veya yeni bir ekip kurabilirsiniz.
                                </p>
                                
                                <div class="team-action-box" style="border: 1px solid rgba(255,255,255,0.05); padding: 1rem; border-radius: 14px; background: rgba(0,0,0,0.15);">
                                    <h4 style="margin: 0 0 0.75rem 0; font-size: 0.9rem; color: white;"><i class="fa-solid fa-right-to-bracket"></i> Bir Ekibe Katıl</h4>
                                    <div style="display: flex; gap: 0.5rem;">
                                        <select id="select-join-team" style="flex-grow: 1; background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.1); color: white; padding: 0.5rem; border-radius: 8px; font-size: 0.85rem;">
                                            <option value="">-- Ekip Seçin --</option>
                                            ${optionsHtml}
                                        </select>
                                        <button class="portal-btn-sm" id="btn-join-team" style="padding: 0.5rem 1rem; border-radius: 8px;">Katıl</button>
                                    </div>
                                </div>
                                
                                <div class="team-action-box" style="border: 1px solid rgba(255,255,255,0.05); padding: 1rem; border-radius: 14px; background: rgba(0,0,0,0.15);">
                                    <h4 style="margin: 0 0 0.75rem 0; font-size: 0.9rem; color: white;"><i class="fa-solid fa-plus"></i> Yeni Ekip Oluştur</h4>
                                    <div style="display: flex; gap: 0.5rem;">
                                        <input type="text" id="input-create-team-name" placeholder="Ekip Adı (örn: Python Gücü)" style="flex-grow: 1; background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.1); color: white; padding: 0.5rem; border-radius: 8px; font-size: 0.85rem;">
                                        <button class="portal-btn-sm" id="btn-create-team" style="padding: 0.5rem 1rem; border-radius: 8px; background: linear-gradient(135deg, var(--accent-cyan), var(--accent-blue)); color: #060919;">Oluştur</button>
                                    </div>
                                </div>
                            </div>
                        `;
                        
                        document.getElementById("btn-join-team").addEventListener("click", async () => {
                            const teamId = document.getElementById("select-join-team").value;
                            if (!teamId) {
                                showToast("Seçim Yapılmadı", "Lütfen katılmak istediğiniz ekibi seçin.", "warning");
                                return;
                            }
                            try {
                                const res = await fetch("/api/teams/join", {
                                    method: "POST",
                                    headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify({ team_id: teamId })
                                });
                                const data = await res.json();
                                if (data.success) {
                                    showToast("Katıldınız", `'${data.team.name}' ekibine başarıyla katıldınız!`, "success");
                                    loadStudentTeam();
                                    loadLeaderboard();
                                } else {
                                    showToast("Hata", data.error || "Ekibe katılım başarısız.", "error");
                                }
                            } catch(e) {
                                showToast("Bağlantı Hatası", "İşlem gerçekleştirilemedi.", "error");
                            }
                        });
                        
                        document.getElementById("btn-create-team").addEventListener("click", async () => {
                            const name = document.getElementById("input-create-team-name").value.trim();
                            if (!name) {
                                showToast("Ad Eksik", "Lütfen bir ekip adı girin.", "warning");
                                return;
                            }
                            try {
                                const res = await fetch("/api/teams/create", {
                                    method: "POST",
                                    headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify({ name: name })
                                });
                                const data = await res.json();
                                if (data.success) {
                                    showToast("Oluşturuldu", `'${data.team.name}' ekibi başarıyla oluşturuldu ve katıldınız!`, "success");
                                    loadStudentTeam();
                                    loadLeaderboard();
                                } else {
                                    showToast("Hata", data.error || "Ekip oluşturulamadı.", "error");
                                }
                            } catch(e) {
                                showToast("Bağlantı Hatası", "İşlem gerçekleştirilemedi.", "error");
                            }
                        });
                    }
                }
            } catch(err) {
                console.error("Ekip yükleme hatası:", err);
            }
        }

        // Initialize Student dashboard
        sendHeartbeat();
        loadStudentDashboard();
        loadLeaderboard();
        loadStudentTeam();

        // Send periodic heartbeats every 5 seconds
        setInterval(sendHeartbeat, 5000);

        // Periodically refresh student team and leaderboard every 10 seconds
        setInterval(() => {
            loadLeaderboard();
            loadStudentTeam();
        }, 10000);
    }



    // =====================================================================
    // --- 3. ADMIN SUPER PANEL LOGIC ---
    // =====================================================================
    if (session.role === "admin") {

        // --- Load Stats ---
        async function loadAdminStats() {
            try {
                const res = await fetch("/api/admin/stats");
                const data = await res.json();
                if (data.success) {
                    const elStudents = document.getElementById("stat-num-students");
                    const elTeachers = document.getElementById("stat-num-teachers");
                    if (elStudents) elStudents.textContent = data.stats.students;
                    if (elTeachers) elTeachers.textContent = data.stats.teachers;
                }
            } catch (e) { console.error("Admin stats error", e); }
        }

        // --- Load Teachers ---
        async function loadAdminTeachers() {
            const container = document.getElementById("admin-teachers-list");
            try {
                const res = await fetch("/api/admin/teachers");
                const data = await res.json();
                if (!data.success || data.teachers.length === 0) {
                    container.innerHTML = `<div class="empty-notes-msg">Henüz kayıtlı öğretmen yok.</div>`;
                    return;
                }
                container.innerHTML = data.teachers.map(t => `
                    <div class="admin-user-row">
                        <div class="admin-user-avatar teacher-avatar">${t.name.charAt(0).toUpperCase()}</div>
                        <div class="admin-user-info">
                            <div class="admin-user-name">${t.name}</div>
                            <div class="admin-user-sub">
                                <span>@${t.username}</span>
                                ${t.email ? `<span>· ${t.email}</span>` : ""}
                            </div>
                        </div>
                        <div class="admin-user-actions">
                            <button class="admin-action-btn reset-btn" title="Şifre Sıfırla"
                                data-username="${t.username}" data-name="${t.name}"
                                onclick="adminOpenResetPwd(this)">
                                <i class="fa-solid fa-key"></i>
                            </button>
                            <button class="admin-action-btn" title="Sil"
                                data-username="${t.username}" data-name="${t.name}"
                                onclick="adminDeleteUser(this)">
                                <i class="fa-solid fa-trash-can"></i>
                            </button>
                        </div>
                    </div>
                `).join("");
            } catch (e) {
                container.innerHTML = `<div class="empty-notes-msg">Yüklenirken hata oluştu.</div>`;
            }
        }

        // --- Load Students ---
        async function loadAdminStudents() {
            const container = document.getElementById("admin-students-list");
            try {
                const res = await fetch("/api/admin/all-students");
                const data = await res.json();
                if (!data.success || data.students.length === 0) {
                    container.innerHTML = `<div class="empty-notes-msg">Henüz kayıtlı öğrenci yok.</div>`;
                    return;
                }
                container.innerHTML = data.students.map(s => `
                    <div class="admin-user-row">
                        <div class="admin-user-avatar student-avatar">${s.name.charAt(0).toUpperCase()}</div>
                        <div class="admin-user-info">
                            <div class="admin-user-name">${s.name}</div>
                            <div class="admin-user-sub">
                                <span>@${s.username}</span>
                                ${s.class ? `<span>· ${s.class}</span>` : ""}
                                ${s.team_name ? `<span>· 👥 ${s.team_name}</span>` : ""}
                            </div>
                        </div>
                        <div class="admin-user-actions">
                            <button class="admin-action-btn reset-btn" title="Şifre Sıfırla"
                                data-username="${s.username}" data-name="${s.name}"
                                onclick="adminOpenResetPwd(this)">
                                <i class="fa-solid fa-key"></i>
                            </button>
                            <button class="admin-action-btn" title="Sil"
                                data-username="${s.username}" data-name="${s.name}"
                                onclick="adminDeleteUser(this)">
                                <i class="fa-solid fa-trash-can"></i>
                            </button>
                        </div>
                    </div>
                `).join("");
            } catch (e) {
                container.innerHTML = `<div class="empty-notes-msg">Yüklenirken hata oluştu.</div>`;
            }
        }

        // --- Global helpers (called from inline onclick) ---
        window.adminDeleteUser = async function(btn) {
            const username = btn.getAttribute("data-username");
            const name = btn.getAttribute("data-name");
            if (!confirm(`'${name}' kullanıcısını silmek istediğinize emin misiniz?`)) return;
            try {
                const res = await fetch(`/api/admin/users/${encodeURIComponent(username)}`, { method: "DELETE" });
                const data = await res.json();
                if (data.success) {
                    showToast("Silindi", data.message, "success");
                    loadAdminTeachers();
                    loadAdminStudents();
                    loadAdminStats();
                } else {
                    showToast("Hata", data.error, "error");
                }
            } catch (e) { showToast("Bağlantı Hatası", "Sunucuya ulaşılamadı.", "error"); }
        };

        window.adminOpenResetPwd = function(btn) {
            const username = btn.getAttribute("data-username");
            const name = btn.getAttribute("data-name");
            document.getElementById("admin-reset-target-username").value = username;
            document.getElementById("admin-reset-target-label").textContent = `Kullanıcı: ${name} (@${username})`;
            document.getElementById("admin-reset-new-pwd").value = "";
            document.getElementById("admin-reset-pwd-modal").classList.add("active");
        };

        // --- Add Teacher Modal ---
        const addTeacherModal = document.getElementById("add-teacher-modal");
        const btnOpenAddTeacher = document.getElementById("btn-open-add-teacher-modal");
        const btnCloseAddTeacher = document.getElementById("btn-close-add-teacher-modal");
        const addTeacherForm = document.getElementById("add-teacher-form");

        if (btnOpenAddTeacher) btnOpenAddTeacher.addEventListener("click", () => addTeacherModal.classList.add("active"));
        if (btnCloseAddTeacher) btnCloseAddTeacher.addEventListener("click", () => addTeacherModal.classList.remove("active"));

        setupPasswordToggle(
            document.getElementById("new-teacher-password"),
            document.getElementById("toggle-new-teacher-pwd")
        );

        if (addTeacherForm) {
            addTeacherForm.addEventListener("submit", async (e) => {
                e.preventDefault();
                const btn = document.getElementById("btn-submit-add-teacher");
                setBtnLoading(btn, true, "Ekleniyor...");
                const payload = {
                    username: document.getElementById("new-teacher-username").value.trim(),
                    name: document.getElementById("new-teacher-name").value.trim(),
                    email: document.getElementById("new-teacher-email").value.trim(),
                    password: document.getElementById("new-teacher-password").value,
                };
                try {
                    const res = await fetch("/api/admin/teachers/add", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(payload)
                    });
                    const data = await res.json();
                    if (data.success) {
                        showToast("Başarılı", data.message, "success");
                        addTeacherForm.reset();
                        addTeacherModal.classList.remove("active");
                        loadAdminTeachers();
                        loadAdminStats();
                    } else {
                        showToast("Hata", data.error, "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sunucuya ulaşılamadı.", "error");
                } finally {
                    setBtnLoading(btn, false, `Hocayı Kaydet <i class="fa-solid fa-user-check"></i>`);
                }
            });
        }

        // --- Add Student Modal ---
        const addStudentModal = document.getElementById("add-student-modal");
        const btnOpenAddStudent = document.getElementById("btn-open-add-student-modal");
        const btnCloseAddStudent = document.getElementById("btn-close-add-student-modal");
        const addStudentForm = document.getElementById("add-student-form");

        if (btnOpenAddStudent) btnOpenAddStudent.addEventListener("click", () => addStudentModal.classList.add("active"));
        if (btnCloseAddStudent) btnCloseAddStudent.addEventListener("click", () => addStudentModal.classList.remove("active"));

        setupPasswordToggle(
            document.getElementById("new-student-password"),
            document.getElementById("toggle-new-student-pwd")
        );

        if (addStudentForm) {
            addStudentForm.addEventListener("submit", async (e) => {
                e.preventDefault();
                const btn = document.getElementById("btn-submit-add-student");
                setBtnLoading(btn, true, "Ekleniyor...");
                const payload = {
                    username: document.getElementById("new-student-username").value.trim(),
                    name: document.getElementById("new-student-name").value.trim(),
                    email: document.getElementById("new-student-email").value.trim(),
                    class: document.getElementById("new-student-class").value.trim(),
                    password: document.getElementById("new-student-password").value,
                };
                try {
                    const res = await fetch("/api/admin/students/add", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(payload)
                    });
                    const data = await res.json();
                    if (data.success) {
                        showToast("Başarılı", data.message, "success");
                        addStudentForm.reset();
                        addStudentModal.classList.remove("active");
                        loadAdminStudents();
                        loadAdminStats();
                    } else {
                        showToast("Hata", data.error, "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sunucuya ulaşılamadı.", "error");
                } finally {
                    setBtnLoading(btn, false, `Öğrenciyi Kaydet <i class="fa-solid fa-user-check"></i>`);
                }
            });
        }

        // --- Reset Password Modal ---
        const resetPwdModal = document.getElementById("admin-reset-pwd-modal");
        const btnCloseResetPwd = document.getElementById("btn-close-admin-reset-pwd");
        const resetPwdForm = document.getElementById("admin-reset-pwd-form");

        if (btnCloseResetPwd) btnCloseResetPwd.addEventListener("click", () => resetPwdModal.classList.remove("active"));

        setupPasswordToggle(
            document.getElementById("admin-reset-new-pwd"),
            document.getElementById("toggle-admin-reset-pwd")
        );

        if (resetPwdForm) {
            resetPwdForm.addEventListener("submit", async (e) => {
                e.preventDefault();
                const btn = document.getElementById("btn-submit-admin-reset-pwd");
                setBtnLoading(btn, true, "Güncelleniyor...");
                const payload = {
                    username: document.getElementById("admin-reset-target-username").value,
                    new_password: document.getElementById("admin-reset-new-pwd").value,
                };
                try {
                    const res = await fetch("/api/admin/reset-password", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(payload)
                    });
                    const data = await res.json();
                    if (data.success) {
                        showToast("Başarılı", data.message, "success");
                        resetPwdModal.classList.remove("active");
                    } else {
                        showToast("Hata", data.error, "error");
                    }
                } catch (err) {
                    showToast("Bağlantı Hatası", "Sunucuya ulaşılamadı.", "error");
                } finally {
                    setBtnLoading(btn, false, `Şifreyi Güncelle <i class="fa-solid fa-cloud-arrow-up"></i>`);
                }
            });
        }

        // --- Initial Load ---
        loadAdminStats();
        loadAdminTeachers();
        loadAdminStudents();
    }

    // ==========================================
    // MINI GAME (BUG HUNT & TRIVIA) LOGIC
    // ==========================================
    const btnOpenMinigame = document.getElementById("btn-open-minigame");
    const minigameModal = document.getElementById("minigame-modal");
    const btnCloseMinigame = document.getElementById("btn-close-minigame-modal");
    
    if (btnOpenMinigame && minigameModal) {
        const categorySelect = document.getElementById("minigame-category-select");
        const questionContainer = document.getElementById("minigame-question-container");
        const resultContainer = document.getElementById("minigame-result-container");
        const optionsContainer = document.getElementById("minigame-options");
        const btnBack = document.getElementById("btn-minigame-back");
        
        let currentQuestionId = null;

        // Open Modal
        btnOpenMinigame.addEventListener("click", () => {
            minigameModal.classList.add("active");
            categorySelect.style.display = "block";
            questionContainer.style.display = "none";
            resultContainer.style.display = "none";
        });

        // Close Modal
        btnCloseMinigame.addEventListener("click", () => {
            minigameModal.classList.remove("active");
        });
        btnBack.addEventListener("click", () => {
            categorySelect.style.display = "block";
            resultContainer.style.display = "none";
        });

        // Select Category
        document.querySelectorAll(".btn-category-select").forEach(btn => {
            btn.addEventListener("click", async () => {
                const category = btn.getAttribute("data-category");
                
                // Show loading state
                btn.style.opacity = "0.7";
                btn.innerHTML += ` <i class="fa-solid fa-spinner fa-spin"></i>`;
                
                try {
                    const res = await fetch(`/api/games/question?category=${category}`);
                    const data = await res.json();
                    
                    // Reset button
                    btn.style.opacity = "1";
                    btn.querySelector(".fa-spinner")?.remove();
                    
                    if (data.success && data.question) {
                        showQuestion(data.question);
                    } else {
                        alert(data.error || "Soru bulunamadı!");
                    }
                } catch (e) {
                    alert("Bağlantı hatası.");
                    btn.style.opacity = "1";
                    btn.querySelector(".fa-spinner")?.remove();
                }
            });
        });

        function showQuestion(q) {
            categorySelect.style.display = "none";
            questionContainer.style.display = "block";
            currentQuestionId = q.id;
            
            document.getElementById("minigame-q-category").innerText = q.subcategory;
            document.getElementById("minigame-q-text").innerText = q.question;
            
            const codeWrapper = document.getElementById("minigame-q-code-wrapper");
            const codeBlock = document.getElementById("minigame-q-code");
            if (q.code_snippet) {
                codeWrapper.style.display = "block";
                codeBlock.textContent = q.code_snippet;
            } else {
                codeWrapper.style.display = "none";
            }
            
            optionsContainer.innerHTML = "";
            const letters = ["A", "B", "C", "D"];
            q.options.forEach((optText, index) => {
                const btn = document.createElement("button");
                btn.className = "action-btn";
                btn.style.textAlign = "left";
                btn.style.padding = "1rem";
                btn.style.background = "var(--surface-light)";
                btn.style.border = "1px solid rgba(255,255,255,0.1)";
                btn.style.color = "white";
                btn.style.display = "flex";
                btn.style.gap = "1rem";
                btn.innerHTML = `<strong style="color: var(--accent-cyan);">${letters[index]})</strong> <span>${optText}</span>`;
                
                btn.addEventListener("click", () => submitAnswer(index, btn));
                optionsContainer.appendChild(btn);
            });
        }

        async function submitAnswer(index, btn) {
            const allBtns = optionsContainer.querySelectorAll("button");
            allBtns.forEach(b => b.disabled = true);
            btn.style.background = "var(--surface-border)";
            
            try {
                const res = await fetch("/api/games/submit", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        question_id: currentQuestionId,
                        answer_index: index
                    })
                });
                const data = await res.json();
                
                questionContainer.style.display = "none";
                resultContainer.style.display = "block";
                
                if (data.success) {
                    document.getElementById("minigame-confetti").innerText = "🎉";
                    document.getElementById("minigame-result-title").innerText = "Doğru Cevap!";
                    document.getElementById("minigame-result-title").style.color = "var(--status-green)";
                    document.getElementById("minigame-result-msg").innerHTML = `Harika! Doğru cevap verdiniz.`;
                } else {
                    document.getElementById("minigame-confetti").innerText = "❌";
                    document.getElementById("minigame-result-title").innerText = "Yanlış Cevap";
                    document.getElementById("minigame-result-title").style.color = "var(--status-red)";
                    document.getElementById("minigame-result-msg").innerText = data.error || "Maalesef yanlış cevap verdiniz.";
                }
            } catch (e) {
                alert("Bağlantı hatası.");
            }
        }
    }

});
