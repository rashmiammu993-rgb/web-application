// Dashboard loading and Chart.js initialization
requireAuth();

document.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await apiRequest('/student/profile');
        if (!response) return; // 401 redirect handled in auth.js
        
        const student = await response.json();
        
        // Update user display texts
        document.getElementById('welcomeName').textContent = `Welcome, ${student.name.split(' ')[0]}!`;
        document.getElementById('studentName').textContent = student.name;
        document.getElementById('studentEmail').textContent = student.email;
        document.getElementById('studentPhone').textContent = student.phone;
        document.getElementById('studentGender').textContent = student.gender;
        document.getElementById('studentDob').textContent = student.dob;
        document.getElementById('studentAge').textContent = `${student.age} years`;
        document.getElementById('studentCreated').textContent = student.date_created;
        
        // Update stats
        document.getElementById('enrolledCoursesCount').textContent = student.enrolled_count;
        
        // Render the stunning Chart.js line graph
        initPerformanceChart();
    } catch (error) {
        console.error("Dashboard error:", error);
    }
});

function initPerformanceChart() {
    const canvas = document.getElementById('performanceChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    const purpleGradient = ctx.createLinearGradient(0, 0, 0, 250);
    purpleGradient.addColorStop(0, 'rgba(99, 102, 241, 0.4)');
    purpleGradient.addColorStop(1, 'rgba(99, 102, 241, 0.01)');
    
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const textColor = isDark ? '#f3f4f6' : '#1f2937';
    const gridColor = isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.05)';

    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Semester 1', 'Semester 2', 'Semester 3', 'Semester 4', 'Semester 5 (Current)'],
            datasets: [{
                label: 'GPA',
                data: [8.2, 8.5, 8.7, 9.0, 9.3],
                borderColor: '#6366f1',
                borderWidth: 3,
                pointBackgroundColor: '#818cf8',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 6,
                pointHoverRadius: 8,
                backgroundColor: purpleGradient,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 41, 59, 0.9)',
                    titleFont: { family: 'Inter', size: 13 },
                    bodyFont: { family: 'Inter', size: 13 },
                    padding: 12,
                    borderRadius: 8,
                    displayColors: false
                }
            },
            scales: {
                x: {
                    grid: {
                        color: gridColor
                    },
                    ticks: {
                        color: textColor,
                        font: { family: 'Inter', size: 11, weight: '500' }
                    }
                },
                y: {
                    min: 7.0,
                    max: 10.0,
                    grid: {
                        color: gridColor
                    },
                    ticks: {
                        stepSize: 0.5,
                        color: textColor,
                        font: { family: 'Inter', size: 11, weight: '500' }
                    }
                }
            }
        }
    });

    // Theme Switch grid-color observer
    const observer = new MutationObserver(() => {
        const newDark = document.documentElement.getAttribute('data-theme') === 'dark';
        const newTextColor = newDark ? '#f3f4f6' : '#1f2937';
        const newGridColor = newDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.05)';

        chart.options.scales.x.ticks.color = newTextColor;
        chart.options.scales.x.grid.color = newGridColor;
        chart.options.scales.y.ticks.color = newTextColor;
        chart.options.scales.y.grid.color = newGridColor;
        chart.update();
    });

    observer.observe(document.documentElement, { attributes: true });
}
