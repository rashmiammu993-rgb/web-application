// Settings Page form handling
requireAuth();

document.addEventListener('DOMContentLoaded', async () => {
    // 1. Fetch current details to populate fields
    try {
        const response = await apiRequest('/student/profile');
        if (!response) return;
        
        const student = await response.json();
        const nameInput = document.getElementById('name');
        const phoneInput = document.getElementById('phone');
        
        if (nameInput) nameInput.value = student.name;
        if (phoneInput) phoneInput.value = student.phone;
    } catch (error) {
        console.error("Error loading settings details:", error);
    }
    
    // 2. Profile Update Form Handler
    const profileForm = document.getElementById('profileForm');
    if (profileForm) {
        profileForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('name').value;
            const phone = document.getElementById('phone').value;
            
            try {
                const response = await apiRequest('/student/profile', {
                    method: 'PUT',
                    body: JSON.stringify({ name, phone })
                });
                if (!response) return;
                
                const data = await response.json();
                if (response.status === 200) {
                    showFlash(data.message, "success");
                    // Update user details locally
                    const user = getUser();
                    if (user) {
                        user.name = name;
                        localStorage.setItem('user', JSON.stringify(user));
                    }
                } else {
                    showFlash(data.message, "error");
                }
            } catch (error) {
                showFlash("Failed to update profile details.", "error");
            }
        });
    }
    
    // 3. Password Change Form Handler
    const passwordForm = document.getElementById('passwordForm');
    if (passwordForm) {
        passwordForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const current_password = document.getElementById('current_password').value;
            const new_password = document.getElementById('new_password').value;
            const confirm_password = document.getElementById('confirm_password').value;
            
            if (new_password !== confirm_password) {
                showFlash("New passwords do not match.", "error");
                return;
            }
            
            if (new_password.length < 6) {
                showFlash("Password must be at least 6 characters long.", "error");
                return;
            }
            
            try {
                const response = await apiRequest('/student/password', {
                    method: 'PUT',
                    body: JSON.stringify({ current_password, new_password, confirm_password })
                });
                if (!response) return;
                
                const data = await response.json();
                if (response.status === 200) {
                    showFlash(data.message, "success");
                    passwordForm.reset(); // Clear passwords on success!
                } else {
                    showFlash(data.message, "error");
                }
            } catch (error) {
                showFlash("Failed to update password security.", "error");
            }
        });
    }
});
