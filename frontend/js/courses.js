// Courses Catalog dynamic loading and enrollment
requireAuth();

document.addEventListener('DOMContentLoaded', () => {
    loadCourses();
});

async function loadCourses() {
    try {
        const response = await apiRequest('/courses');
        if (!response) return;
        
        const courses = await response.json();
        const grid = document.getElementById('coursesGrid');
        if (!grid) return;
        
        grid.innerHTML = ''; // Clear loading placeholders
        
        courses.forEach(course => {
            const card = document.createElement('div');
            card.className = 'glass-card course-card';
            
            const btnHtml = course.is_enrolled 
                ? `<button onclick="handleCourseAction(${course.id}, 'drop')" class="btn btn-outline text-danger">
                       <i class="fas fa-minus-circle"></i> Drop Course
                   </button>`
                : `<button onclick="handleCourseAction(${course.id}, 'enroll')" class="btn btn-primary">
                       <i class="fas fa-plus-circle"></i> Enroll Course
                   </button>`;
                   
            card.innerHTML = `
                <div class="course-info">
                    <div class="course-meta">
                        <span class="badge">${course.code}</span>
                        <span style="font-weight: 600; font-size: 0.9rem; color: var(--primary-color);">
                            <i class="fas fa-graduation-cap"></i> ${course.credits} Credits
                        </span>
                    </div>
                    <h3>${course.name}</h3>
                    <div class="instructor-text">
                        <i class="fas fa-user-tie"></i> ${course.instructor}
                    </div>
                    <p class="course-desc">${course.description}</p>
                </div>
                <div class="course-actions">
                    ${btnHtml}
                </div>
            `;
            grid.appendChild(card);
        });
    } catch (error) {
        console.error("Error loading courses:", error);
    }
}

async function handleCourseAction(courseId, action) {
    try {
        const response = await apiRequest(`/courses/${action}/${courseId}`, {
            method: 'POST'
        });
        if (!response) return;
        
        const data = await response.json();
        
        if (response.status === 200) {
            showFlash(data.message, "success");
            loadCourses(); // Dynamically refresh courses inline!
        } else {
            showFlash(data.message, "error");
        }
    } catch (error) {
        console.error("Course action error:", error);
        showFlash("Failed to complete action.", "error");
    }
}
