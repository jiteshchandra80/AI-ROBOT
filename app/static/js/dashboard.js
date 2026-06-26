(function() {
    let trendChart = null;
    let radarChart = null;
    let topicChart = null;

    function getThemeColors() {
        const style = getComputedStyle(document.documentElement);
        return {
            textMain: style.getPropertyValue('--text-main').strip || '#f3f4f6',
            textMuted: style.getPropertyValue('--text-muted').strip || '#9ca3af',
            accentPrimary: style.getPropertyValue('--accent-primary').strip || '#6366f1',
            accentSecondary: style.getPropertyValue('--accent-secondary').strip || '#a855f7',
            glassBorder: style.getPropertyValue('--glass-border').strip || 'rgba(255, 255, 255, 0.06)',
            bgTertiary: style.getPropertyValue('--bg-tertiary').strip || '#1f2937'
        };
    }

    function renderCharts() {
        const colors = getThemeColors();
        const fontSettings = {
            family: "'Inter', sans-serif",
            size: 11
        };

        // 1. Trend Chart (Line Chart)
        const ctxTrend = document.getElementById('trendChart');
        if (ctxTrend) {
            if (trendChart) trendChart.destroy();
            trendChart = new Chart(ctxTrend, {
                type: 'line',
                data: {
                    labels: datesList,
                    datasets: [
                        {
                            label: 'Overall Readiness %',
                            data: scoresList,
                            borderColor: colors.accentPrimary,
                            backgroundColor: 'rgba(99, 102, 241, 0.1)',
                            fill: true,
                            tension: 0.3,
                            borderWidth: 3,
                            pointRadius: 4,
                            pointHoverRadius: 6
                        },
                        {
                            label: 'Confidence Trend (scaled %)',
                            data: confidenceList,
                            borderColor: colors.accentSecondary,
                            backgroundColor: 'transparent',
                            borderDash: [5, 5],
                            tension: 0.3,
                            borderWidth: 2,
                            pointRadius: 3
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            labels: { color: colors.textMain, font: fontSettings }
                        }
                    },
                    scales: {
                        x: {
                            grid: { color: colors.glassBorder },
                            ticks: { color: colors.textMuted, font: fontSettings }
                        },
                        y: {
                            min: 0,
                            max: 100,
                            grid: { color: colors.glassBorder },
                            ticks: { color: colors.textMuted, font: fontSettings }
                        }
                    }
                }
            });
        }

        // 2. Skill Radar Chart
        const ctxRadar = document.getElementById('radarChart');
        if (ctxRadar) {
            if (radarChart) radarChart.destroy();
            radarChart = new Chart(ctxRadar, {
                type: 'radar',
                data: {
                    labels: ['Technical Accuracy', 'HR Alignment', 'Communication', 'Confidence', 'Problem Solving', 'Professionalism'],
                    datasets: [{
                        label: 'Avg Skill Level',
                        data: [
                            avgSkills.technical,
                            avgSkills.hr,
                            avgSkills.communication,
                            avgSkills.confidence,
                            avgSkills.problemSolving,
                            avgSkills.professionalism
                        ],
                        backgroundColor: 'rgba(168, 85, 247, 0.2)',
                        borderColor: colors.accentSecondary,
                        borderWidth: 2,
                        pointBackgroundColor: colors.accentSecondary
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        r: {
                            angleLines: { color: colors.glassBorder },
                            grid: { color: colors.glassBorder },
                            pointLabels: { color: colors.textMain, font: { family: "'Inter', sans-serif", size: 10 } },
                            ticks: { display: false },
                            min: 0,
                            max: 10
                        }
                    }
                }
            });
        }

        // 3. Topic Chart (Bar Chart)
        const ctxTopic = document.getElementById('topicChart');
        if (ctxTopic) {
            if (topicChart) topicChart.destroy();
            topicChart = new Chart(ctxTopic, {
                type: 'bar',
                data: {
                    labels: domainLabels,
                    datasets: [{
                        label: 'Readiness Score',
                        data: domainScores,
                        backgroundColor: colors.accentPrimary,
                        borderRadius: 8,
                        maxBarThickness: 40
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        x: {
                            grid: { display: false },
                            ticks: { color: colors.textMuted, font: fontSettings }
                        },
                        y: {
                            min: 0,
                            max: 100,
                            grid: { color: colors.glassBorder },
                            ticks: { color: colors.textMuted, font: fontSettings }
                        }
                    }
                }
            });
        }
    }

    // Initial render
    document.addEventListener('DOMContentLoaded', renderCharts);

    // Re-render on theme toggle event
    window.addEventListener('themeChanged', () => {
        setTimeout(renderCharts, 100);
    });
})();
