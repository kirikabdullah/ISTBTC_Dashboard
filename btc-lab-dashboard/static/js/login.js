// --- BTC LAB - LOGIN & SSPR CONTROLLER ---

document.addEventListener("DOMContentLoaded", () => {
    let currentStep = 1;
    let ssprUsername = "";
    
    // --- DOM Elements: Cards ---
    const loginCard = document.getElementById("login-card");
    const ssprCard = document.getElementById("sspr-card");
    const linkForgotPwd = document.getElementById("link-forgot-password");
    const btnSsprCancel1 = document.getElementById("btn-sspr-cancel-1");
    
    // --- DOM Elements: Login ---
    const loginForm = document.getElementById("login-form");
    const loginUsernameInput = document.getElementById("login-username");
    const loginPasswordInput = document.getElementById("login-password");
    const toggleLoginPwdBtn = document.getElementById("toggle-login-pwd");
    const btnLoginSubmit = document.getElementById("btn-login-submit");

    // --- DOM Elements: SSPR Wizard ---
    const section1 = document.getElementById("section-step-1");
    const section2 = document.getElementById("section-step-2");
    const section3 = document.getElementById("section-step-3");
    const sectionSuccess = document.getElementById("section-step-success");
    const sections = [section1, section2, section3, sectionSuccess];

    const pStep1 = document.getElementById("p-step-1");
    const pStep2 = document.getElementById("p-step-2");
    const pStep3 = document.getElementById("p-step-3");
    const pLine1 = document.getElementById("p-line-1");
    const pLine2 = document.getElementById("p-line-2");

    const inputSsprUsername = document.getElementById("sspr-username");
    const displayMaskedEmail = document.getElementById("display-masked-email");
    const inputOtp = document.getElementById("otp-code");
    const inputNewPassword = document.getElementById("new-password");
    const confirmPasswordInput = document.getElementById("confirm-password");
    const successMessage = document.getElementById("success-message");
    const successProtocol = document.getElementById("success-protocol");

    const btnNext1 = document.getElementById("btn-next-1");
    const btnNext2 = document.getElementById("btn-next-2");
    const btnBack2 = document.getElementById("btn-back-2");
    const btnSubmitReset = document.getElementById("btn-submit-reset");
    const btnRestart = document.getElementById("btn-restart");
    
    const toggleSsprPwd1 = document.getElementById("toggle-sspr-pwd-1");
    const toggleSsprPwd2 = document.getElementById("toggle-sspr-pwd-2");
    const pwdStrengthBar = document.getElementById("pwd-strength-bar");
    const pwdStrengthTxt = document.getElementById("pwd-strength-txt");
    
    const reqLength = document.getElementById("req-length");
    const reqUpper = document.getElementById("req-upper");
    const reqNumber = document.getElementById("req-number");
    const reqSpecial = document.getElementById("req-special");


    // =====================================================================
    // --- LOGIN FORM SUBMISSION ---
    // =====================================================================
    
    setupPasswordToggle(loginPasswordInput, toggleLoginPwdBtn);

    btnLoginSubmit.addEventListener("click", async (e) => {
        e.preventDefault();
        const username = loginUsernameInput.value.trim();
        const password = loginPasswordInput.value;

        if (!username || !password) {
            showToast("Giriş Hatası", "Kullanıcı adı ve şifre girmelisiniz.", "error");
            return;
        }

        setBtnLoading(btnLoginSubmit, true, "Giriş yapılıyor...");

        try {
            const response = await fetch("/api/login-submit", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ username: username, password: password })
            });

            const data = await response.json();

            if (data.success) {
                showToast("Giriş Başarılı", `Hoş geldiniz, ${data.name}. Yönlendiriliyorsunuz...`, "success");
                setTimeout(() => {
                    location.href = "/dashboard";
                }, 1000);
            } else {
                showToast("Giriş Başarısız", data.error || "Giriş bilgileri hatalı.", "error");
            }
        } catch (error) {
            showToast("Bağlantı Hatası", "Sunucu ile bağlantı kurulamadı.", "error");
        } finally {
            setBtnLoading(btnLoginSubmit, false, "Giriş Yap <i class='fa-solid fa-right-to-bracket'></i>");
        }
    });


    // =====================================================================
    // --- SSPR INTERFACE TOGGLES ---
    // =====================================================================

    linkForgotPwd.addEventListener("click", (e) => {
        e.preventDefault();
        loginCard.style.display = "none";
        ssprCard.style.display = "block";
        goToStep(1);
        setTimeout(() => inputSsprUsername.focus(), 150);
    });

    btnSsprCancel1.addEventListener("click", () => {
        ssprCard.style.display = "none";
        loginCard.style.display = "block";
    });

    function goToStep(step) {
        currentStep = step;
        sections.forEach((sec, idx) => {
            if (idx === step - 1) {
                sec.classList.add("active");
            } else {
                sec.classList.remove("active");
            }
        });

        if (step === 1) {
            pStep1.className = "progress-step active";
            pStep2.className = "progress-step";
            pStep3.className = "progress-step";
            pLine1.className = "progress-line";
            pLine2.className = "progress-line";
        } else if (step === 2) {
            pStep1.className = "progress-step completed";
            pStep2.className = "progress-step active";
            pStep3.className = "progress-step";
            pLine1.className = "progress-line completed";
            pLine2.className = "progress-line";
        } else if (step === 3) {
            pStep1.className = "progress-step completed";
            pStep2.className = "progress-step completed";
            pStep3.className = "progress-step active";
            pLine1.className = "progress-line completed";
            pLine2.className = "progress-line completed";
        } else if (step === 4) {
            pStep1.className = "progress-step completed";
            pStep2.className = "progress-step completed";
            pStep3.className = "progress-step completed";
            pLine1.className = "progress-line completed";
            pLine2.className = "progress-line completed";
        }
    }


    // =====================================================================
    // --- SSPR WIZARD FLOW ACTIONS ---
    // =====================================================================

    // SSPR STEP 1: Verify Username
    btnNext1.addEventListener("click", async () => {
        ssprUsername = inputSsprUsername.value.trim();
        if (!ssprUsername) {
            showToast("Kullanıcı Hatası", "Lütfen Active Directory kullanıcı adınızı girin.", "error");
            return;
        }

        setBtnLoading(btnNext1, true, "Sorgulanıyor...");

        try {
            const response = await fetch("/api/verify-user", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ username: ssprUsername })
            });

            const data = await response.json();

            if (data.success) {
                displayMaskedEmail.textContent = data.masked_email;
                successMessage.innerHTML = `Tebrikler <strong>${data.display_name}</strong>, şifreniz Active Directory üzerinde anlık olarak güncellendi.`;
                
                if (data.development_otp) {
                    showToast("Simülatör Aktif 📱", `E-posta kodunuz: <strong>${data.development_otp}</strong>`, "success");
                } else {
                    showToast("Kod Gönderildi", "Kayıtlı e-posta adresinize doğrulama kodu gönderildi.", "success");
                }
                
                goToStep(2);
                setTimeout(() => inputOtp.focus(), 150);
            } else {
                showToast("AD Bulunamadı", data.error || "Kullanıcı sorgulama başarısız.", "error");
            }
        } catch (error) {
            showToast("Bağlantı Hatası", "Sunucuya bağlanılamadı.", "error");
        } finally {
            setBtnLoading(btnNext1, false, "Devam Et <i class='fa-solid fa-arrow-right-long'></i>");
        }
    });

    inputSsprUsername.addEventListener("keypress", (e) => {
        if (e.key === "Enter") btnNext1.click();
    });

    // SSPR STEP 2: Verify OTP Code
    btnBack2.addEventListener("click", () => {
        goToStep(1);
    });

    btnNext2.addEventListener("click", async () => {
        const otpCode = inputOtp.value.trim();
        if (!otpCode || otpCode.length < 6) {
            showToast("Hata", "Lütfen 6 haneli kodu eksiksiz girin.", "error");
            return;
        }

        setBtnLoading(btnNext2, true, "Doğrulanıyor...");

        try {
            const response = await fetch("/api/verify-otp", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ otp: otpCode })
            });

            const data = await response.json();

            if (data.success) {
                showToast("Kimlik Doğrulandı", "Lütfen yeni şifrenizi belirleyin.", "success");
                goToStep(3);
                setTimeout(() => inputNewPassword.focus(), 150);
            } else {
                showToast("Hatalı Kod", data.error || "Kod doğrulanamadı.", "error");
            }
        } catch (error) {
            showToast("Bağlantı Hatası", "Doğrulama servisine erişilemedi.", "error");
        } finally {
            setBtnLoading(btnNext2, false, "Kodu Doğrula <i class='fa-solid fa-shield-checkmark'></i>");
        }
    });

    inputOtp.addEventListener("input", () => {
        inputOtp.value = inputOtp.value.replace(/\D/g, "");
        if (inputOtp.value.length === 6) {
            btnNext2.click();
        }
    });

    // SSPR STEP 3: Password Strength and Confirmation
    setupPasswordToggle(inputNewPassword, toggleSsprPwd1);
    setupPasswordToggle(confirmPasswordInput, toggleSsprPwd2);

    inputNewPassword.addEventListener("input", checkSsprPasswordStrength);
    confirmPasswordInput.addEventListener("input", checkSsprPasswordStrength);

    function checkSsprPasswordStrength() {
        const pwd = inputNewPassword.value;
        const confirmPwd = confirmPasswordInput.value;

        const criteria = {
            length: pwd.length >= 8,
            upper: /[A-Z]/.test(pwd),
            number: /[0-9]/.test(pwd),
            special: /[!@#$%^&*(),.?":{}|<>]/.test(pwd)
        };

        updateCriteriaItem(reqLength, criteria.length);
        updateCriteriaItem(reqUpper, criteria.upper);
        updateCriteriaItem(reqNumber, criteria.number);
        updateCriteriaItem(reqSpecial, criteria.special);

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
            pwdStrengthTxt.textContent = "Kritik / Zayıf 🔴";
            pwdStrengthTxt.className = "strength-low";
        } else if (score === 2) {
            pwdStrengthBar.style.width = "50%";
            pwdStrengthBar.style.backgroundColor = "var(--status-orange)";
            pwdStrengthTxt.textContent = "Orta Güçlükte 🟡";
            pwdStrengthTxt.className = "strength-medium";
        } else if (score === 3) {
            pwdStrengthBar.style.width = "75%";
            pwdStrengthBar.style.backgroundColor = "var(--accent-cyan)";
            pwdStrengthTxt.textContent = "Güçlü Şifre 🔵";
            pwdStrengthTxt.className = "strength-high";
        } else if (score === 4) {
            pwdStrengthBar.style.width = "100%";
            pwdStrengthBar.style.backgroundColor = "var(--status-green)";
            pwdStrengthTxt.textContent = "Mükemmel / Sızdırılamaz 🟢";
            pwdStrengthTxt.className = "strength-high";
        }

        const allMet = criteria.length && criteria.upper && criteria.number && criteria.special;
        const matched = pwd === confirmPwd && pwd.length > 0;

        btnSubmitReset.disabled = !(allMet && matched);
    }

    function updateCriteriaItem(element, isMet) {
        const icon = element.querySelector("i");
        if (isMet) {
            element.classList.add("met");
            icon.className = "fa-solid fa-circle-check status-check";
        } else {
            element.classList.remove("met");
            icon.className = "fa-solid fa-circle-xmark status-x";
        }
    }

    btnSubmitReset.addEventListener("click", async () => {
        const password = inputNewPassword.value;
        setBtnLoading(btnSubmitReset, true, "AD Güncelleniyor...");

        try {
            const response = await fetch("/api/reset-password", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ new_password: password })
            });

            const data = await response.json();

            if (data.success) {
                showToast("Başarılı", "Şifreniz Active Directory üzerinde güncellendi.", "success");
                successProtocol.textContent = data.message.includes("simüle") ? "MOCK-LDAP / local database" : "LDAPS (Secure Port 636) / Active Directory";
                goToStep(4);
            } else {
                showToast("AD Politikası Hatası", data.error || "Şifre güncellenemedi.", "error");
            }
        } catch (error) {
            showToast("Bağlantı Hatası", "Dizin denetleyicisi ile iletişim kesildi.", "error");
        } finally {
            setBtnLoading(btnSubmitReset, false, "Şifreyi Güncelle <i class='fa-solid fa-cloud-arrow-up'></i>");
        }
    });

    // Restart Wizard and return to Login Screen
    btnRestart.addEventListener("click", () => {
        inputSsprUsername.value = "";
        inputOtp.value = "";
        inputNewPassword.value = "";
        confirmPasswordInput.value = "";
        checkSsprPasswordStrength();
        
        ssprCard.style.display = "none";
        loginCard.style.display = "block";
    });


    // =====================================================================
    // --- HELPER UTILITIES ---
    // =====================================================================

    function setupPasswordToggle(inputEl, btnEl) {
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

    function setBtnLoading(btnEl, isLoading, loadingHtml) {
        if (isLoading) {
            btnEl.disabled = true;
            btnEl.setAttribute("data-original-html", btnEl.innerHTML);
            btnEl.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> ${loadingHtml}`;
        } else {
            btnEl.disabled = false;
            btnEl.innerHTML = btnEl.getAttribute("data-original-html") || loadingHtml;
        }
    }

    function showToast(title, desc, type = "success") {
        const container = document.getElementById("toast-container");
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
});
