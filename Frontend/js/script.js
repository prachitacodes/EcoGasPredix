
// ==========================================
// EcoGasPredix - Main JavaScript
// ==========================================

const STORAGE_KEY = "wasteRecords";
const BIOGAS_RATE = 0.1; // Temporary demo estimate: 0.1 m³ per kg

// ---------- COMMON FUNCTIONS ----------

function getRecords() {
    try {
        return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch {
        return [];
    }
}

function saveRecords(records) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
}

function getToday() {
    const today = new Date();
    const year = today.getFullYear();
    const month = String(today.getMonth() + 1).padStart(2, "0");
    const day = String(today.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

function formatDate(dateString) {
    if (!dateString) return "--";

    const date = new Date(dateString + "T00:00:00");

    return date.toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric"
    });
}

function getDailyWaste(records) {
    const dailyData = {};

    records.forEach(record => {
        const date = record.date;
        const amount = Number(record.amount) || 0;

        dailyData[date] = (dailyData[date] || 0) + amount;
    });

    return dailyData;
}

function getAverageWaste(records) {
    const dailyData = getDailyWaste(records);
    const values = Object.values(dailyData);

    if (values.length === 0) return 0;

    return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function displayNumber(value) {
    return Number(value).toFixed(2);
}

// ---------- WASTE INPUT PAGE ----------

const wasteForm = document.getElementById("wasteForm");

if (wasteForm) {
    wasteForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const date = document.getElementById("wasteDate")?.value;
        const amount = Number(document.getElementById("wasteAmount")?.value);
        const type = document.getElementById("wasteType")?.value;

        const studentCount = Number(
            document.getElementById("studentCount")?.value || 0
        );

        const attendance = Number(
            document.getElementById("attendance")?.value || 0
        );

        const foodCooked = Number(
            document.getElementById("foodCooked")?.value || 0
        );

        if (!date || !amount || amount <= 0 || !type) {
            alert("Please enter a valid date, waste quantity and category.");
            return;
        }

        if (
            studentCount < 0 ||
            attendance < 0 ||
            foodCooked < 0
        ) {
            alert("Please enter valid positive values.");
            return;
        }

        if (studentCount > 0 && attendance > studentCount) {
            alert("Attendance cannot be greater than the total number of students.");
            return;
        }

        const records = getRecords();

        const newRecord = {
            date,
            amount,
            type,
            studentCount,
            attendance,
            foodCooked
        };

        records.push(newRecord);
        saveRecords(records);

        alert("Waste record saved successfully!");

        wasteForm.reset();
    });
}

// ---------- DASHBOARD PAGE ----------

function updateDashboard() {
    const records = getRecords();

    const todayWaste = records
        .filter(record => record.date === getToday())
        .reduce((sum, record) => sum + (Number(record.amount) || 0), 0);

    const predictedBiogas = todayWaste * BIOGAS_RATE;

    const todayElement =
        document.getElementById("todayWaste") ||
        document.getElementById("todayFoodWaste");

    const biogasElement =
        document.getElementById("predictedBiogas") ||
        document.getElementById("todayBiogas");

    const recordsElement =
        document.getElementById("totalRecords") ||
        document.getElementById("totalWasteRecords");

    if (todayElement) {
        todayElement.textContent = displayNumber(todayWaste) + " kg";
    }

    if (biogasElement) {
        biogasElement.textContent = displayNumber(predictedBiogas) + " m³";
    }

    if (recordsElement) {
        recordsElement.textContent = records.length;
    }
}

// ---------- FORECAST PAGE ----------

function updateForecast() {
    const records = getRecords();
    const averageWaste = getAverageWaste(records);
    const averageBiogas = averageWaste * BIOGAS_RATE;

    const averageWasteElement = document.getElementById("averageWaste");
    const averageBiogasElement = document.getElementById("averageBiogas");

    if (averageWasteElement) {
        averageWasteElement.textContent =
            displayNumber(averageWaste) + " kg";
    }

    if (averageBiogasElement) {
        averageBiogasElement.textContent =
            displayNumber(averageBiogas) + " m³";
    }

    // Generate the next 7 days of estimated values.
    const forecastTable = document.getElementById("forecastTable");

    if (forecastTable) {
        forecastTable.innerHTML = "";

        for (let i = 1; i <= 7; i++) {
            const futureDate = new Date();
            futureDate.setDate(futureDate.getDate() + i);

            const year = futureDate.getFullYear();
            const month = String(futureDate.getMonth() + 1).padStart(2, "0");
            const day = String(futureDate.getDate()).padStart(2, "0");

            const dateString = `${year}-${month}-${day}`;
            const biogas = averageWaste * BIOGAS_RATE;

            const row = document.createElement("tr");

            [formatDate(dateString), displayNumber(averageWaste), displayNumber(biogas)]
                .forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value;
                    row.appendChild(cell);
                });

            forecastTable.appendChild(row);
        }
    }

    createForecastChart(records);
}

// ---------- FORECAST CHART ----------

function createForecastChart(records) {
    const canvas = document.getElementById("forecastChart");

    if (!canvas || typeof Chart === "undefined") return;

    const dailyData = getDailyWaste(records);
    const sortedDates = Object.keys(dailyData).sort();

    const recentDates = sortedDates.slice(-7);
    const averageWaste = getAverageWaste(records);

    const labels = [];
    const actualValues = [];
    const predictedValues = [];

    recentDates.forEach(date => {
        labels.push(formatDate(date));
        actualValues.push(dailyData[date]);
        predictedValues.push(null);
    });

    for (let i = 1; i <= 7; i++) {
        const futureDate = new Date();
        futureDate.setDate(futureDate.getDate() + i);

        const dateLabel = futureDate.toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "short"
        });

        labels.push(dateLabel);
        actualValues.push(null);
        predictedValues.push(averageWaste);
    }

    const existingChart = Chart.getChart(canvas);

    if (existingChart) {
        existingChart.destroy();
    }

    new Chart(canvas, {
        type: "line",

        data: {
            labels,

            datasets: [
                {
                    label: "Recorded Food Waste (kg)",
                    data: actualValues,
                    borderWidth: 2,
                    tension: 0.3,
                    spanGaps: false
                },
                {
                    label: "Estimated Food Waste (kg)",
                    data: predictedValues,
                    borderWidth: 2,
                    borderDash: [6, 5],
                    tension: 0.3,
                    spanGaps: false
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: true
                }
            },

            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// ---------- FORECAST CSV DOWNLOAD ----------

const downloadForecastButton = document.getElementById("downloadForecast");

if (downloadForecastButton) {
    downloadForecastButton.addEventListener("click", function () {
        const records = getRecords();
        const averageWaste = getAverageWaste(records);

        let csv = "Date,Predicted Waste (kg),Expected Biogas (m3)\n";

        for (let i = 1; i <= 7; i++) {
            const date = new Date();
            date.setDate(date.getDate() + i);

            const dateString = getDateString(date);
            const biogas = averageWaste * BIOGAS_RATE;

            csv += `${dateString},${displayNumber(averageWaste)},${displayNumber(biogas)}\n`;
        }

        downloadCSV(csv, "EcoGasPredix_Forecast.csv");
    });
}

// ---------- HISTORY PAGE ----------

function updateHistory() {
    const records = getRecords();

    const historyCount = document.getElementById("historyCount");
    const historyTotal = document.getElementById("historyTotal");
    const historyAverage = document.getElementById("historyAverage");

    const totalWaste = records.reduce(
        (sum, record) => sum + (Number(record.amount) || 0),
        0
    );

    if (historyCount) {
        historyCount.textContent = records.length;
    }

    if (historyTotal) {
        historyTotal.textContent = displayNumber(totalWaste) + " kg";
    }

    if (historyAverage) {
        historyAverage.textContent =
            displayNumber(getAverageWaste(records)) + " kg";
    }

    renderHistory(records);
}

function renderHistory(records) {
    const historyTable = document.getElementById("historyTable");
    const noRecords = document.getElementById("noRecords");

    if (!historyTable) return;

    historyTable.innerHTML = "";

    if (noRecords) {
        noRecords.style.display = records.length === 0 ? "block" : "none";
    }

    records.forEach(record => {
        const row = document.createElement("tr");

        const values = [
            formatDate(record.date),
            (Number(record.amount) || 0) + " kg",
            record.type || "--"
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        historyTable.appendChild(row);
    });
}

// ---------- HISTORY SEARCH ----------

const historySearch = document.getElementById("historySearch");

if (historySearch) {
    historySearch.addEventListener("input", function () {
        const searchValue = this.value.toLowerCase().trim();

        const filteredRecords = getRecords().filter(record => {
            return (
                String(record.date || "").toLowerCase().includes(searchValue) ||
                String(record.type || "").toLowerCase().includes(searchValue)
            );
        });

        renderHistory(filteredRecords);
    });
}

// ---------- CLEAR SEARCH ----------

const clearSearchButton = document.getElementById("clearSearch");

if (clearSearchButton) {
    clearSearchButton.addEventListener("click", function () {
        if (historySearch) {
            historySearch.value = "";
        }

        updateHistory();
    });
}

// ---------- RESET ALL DATA ----------

const resetDataButton = document.getElementById("resetData");

if (resetDataButton) {
    resetDataButton.addEventListener("click", function () {
        const confirmReset = confirm(
            "Are you sure you want to delete all waste records? This cannot be undone."
        );

        if (confirmReset) {
            localStorage.removeItem(STORAGE_KEY);

            updateHistory();
            updateDashboard();
            updateForecast();

            alert("All waste records have been deleted.");
        }
    });
}

// ---------- CSV HELPER FUNCTIONS ----------

function getDateString(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

function downloadCSV(content, filename) {
    const blob = new Blob([content], {
        type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = filename;

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    URL.revokeObjectURL(url);
}

// ---------- INITIALIZE ALL PAGES ----------

updateDashboard();
updateForecast();
updateHistory();

// FOOD WASTE GENERATION PREDICTION

const foodPredictionForm = document.getElementById("foodPredictionForm");

if (foodPredictionForm) {
    foodPredictionForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const totalStudents = Number(document.getElementById("totalStudents").value);
        const attendance = Number(document.getElementById("attendance").value);
        const foodCooked = Number(document.getElementById("foodCooked").value);

        const result = document.getElementById("predictedFoodWaste");
        const message = document.getElementById("predictionMessage");

        if (
            totalStudents <= 0 ||
            attendance < 0 ||
            attendance > totalStudents ||
            foodCooked <= 0
        ) {
            message.textContent = "Please enter valid values. Attendance cannot exceed total students.";
            return;
        }

        const records = JSON.parse(localStorage.getItem("wasteRecords")) || [];

        let totalHistoricalWaste = 0;
        let totalHistoricalAttendance = 0;

        records.forEach(record => {
            const waste = Number(record.amount);
            const pastAttendance = Number(record.attendance);

            if (waste >= 0 && pastAttendance > 0) {
                totalHistoricalWaste += waste;
                totalHistoricalAttendance += pastAttendance;
            }
        });

        let predictedWaste;
        let predictionSource;

        if (totalHistoricalAttendance > 0) {
            const averageWastePerStudent =
                totalHistoricalWaste / totalHistoricalAttendance;

            predictedWaste = averageWastePerStudent * attendance;
            predictionSource = "Estimated using your historical waste records.";
        } else {
            predictedWaste = foodCooked * 0.15 * (attendance / totalStudents);
            predictionSource = "Demo estimate: historical attendance data is not available yet.";
        }

        predictedWaste = Math.min(predictedWaste, foodCooked);
        predictedWaste = Math.max(0, predictedWaste);

        result.textContent = predictedWaste.toFixed(2) + " kg";
        message.textContent = predictionSource;
    });
}
