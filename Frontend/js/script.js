
// ==========================================
// EcoGasPredix - Main JavaScript
// ==========================================

const STORAGE_KEY = "wasteRecords";
const BIOGAS_RATE = 0.1; // Existing temporary Dashboard demo calculation

let backendForecastData = null;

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

// ---------- BACKEND WASTE SYNCHRONIZATION ----------

async function syncWasteRecordsFromBackend() {

    if (typeof API === "undefined" || !API.getToken()) {
        updateForecast();
        return;
    }

    try {
        const result = await API.get("/api/waste/records");

        const backendRecords = result.data || [];

        if (!Array.isArray(backendRecords)) {
            throw new Error("Invalid waste records response.");
        }

        const records = backendRecords.map(record => ({
            id: record.id,
            date: record.date,
            amount: Number(record.quantity) || 0,
            type: record.waste_type,
            studentCount: Number(record.student_count) || 0,
            attendance: Number(record.attendance) || 0,
            foodCooked: Number(record.food_cooked) || 0
        }));

        saveRecords(records);

        updateDashboard();
        updateForecast();
        updateHistory();

    } catch (error) {
        console.error("Waste synchronization failed:", error);
    }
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
    wasteForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const date = document.getElementById("wasteDate").value;
        const amount = Number(document.getElementById("wasteAmount").value);
        const type = document.getElementById("wasteType").value;

        const studentCount = Number(
            document.getElementById("studentCount").value || 0
        );

        const attendance = Number(
            document.getElementById("attendance").value || 0
        );

        const foodCooked = Number(
            document.getElementById("foodCooked").value || 0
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

        if (typeof API === "undefined" || !API.getToken()) {
            alert("Please login before saving waste records.");
            return;
        }

        try {
            const result = await API.post("/api/waste/records", {
                date: date,
                quantity: amount,
                waste_type: type,
                student_count: studentCount,
                attendance: attendance,
                food_cooked: foodCooked
            });

            const savedRecord = result.data || result;

            const records = getRecords();

            records.push({
                id: savedRecord.id,
                date: date,
                amount: amount,
                type: type,
                studentCount: studentCount,
                attendance: attendance,
                foodCooked: foodCooked
            });

            saveRecords(records);

            updateDashboard();
            updateForecast();
            updateHistory();

            alert("Waste record saved successfully!");

            wasteForm.reset();

        } catch (error) {
            alert("Unable to save waste record: " + error.message);
        }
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

async function updateForecast() {

    const forecastTable = document.getElementById("forecastTable");

    // Do not execute on other pages
    if (!forecastTable) return;

    if (typeof API === "undefined" || !API.getToken()) {
        forecastTable.innerHTML =
            '<tr><td colspan="2">Please login to view forecast.</td></tr>';
        return;
    }

    try {
        forecastTable.innerHTML =
            '<tr><td colspan="2">Loading forecast...</td></tr>';

        const result = await API.get("/api/forecast");
        const forecast = result.data;

        if (
            !forecast ||
            !Array.isArray(forecast.predictions) ||
            forecast.predictions.length === 0
        ) {
            throw new Error("No forecast predictions available.");
        }

        backendForecastData = forecast;

        const averageWasteElement =
            document.getElementById("averageWaste");

        const modelElement =
            document.getElementById("forecastModel");

        const recordsElement =
            document.getElementById("historicalRecords");

        if (averageWasteElement) {
            averageWasteElement.textContent =
                displayNumber(forecast.average_waste_kg) + " kg";
        }

        if (modelElement) {
            modelElement.textContent = forecast.model || "--";
        }

        if (recordsElement) {
            recordsElement.textContent =
                "Historical records: " + forecast.historical_records;
        }

        // Display actual backend predictions

        forecastTable.innerHTML = "";

        forecast.predictions.forEach(prediction => {

            const row = document.createElement("tr");

            const dateCell = document.createElement("td");
            dateCell.textContent = formatDate(prediction.date);

            const wasteCell = document.createElement("td");
            wasteCell.textContent =
                displayNumber(prediction.predicted_waste_kg);

            row.appendChild(dateCell);
            row.appendChild(wasteCell);

            forecastTable.appendChild(row);
        });

        createForecastChart(forecast);

    } catch (error) {
        backendForecastData = null;

        console.error("Forecast loading failed:", error);

        forecastTable.innerHTML =
            '<tr><td colspan="2">Unable to load forecast. Please try again.</td></tr>';
    }
}

// ---------- FORECAST CHART ----------

function createForecastChart(forecast) {

    const canvas = document.getElementById("forecastChart");

    if (!canvas || typeof Chart === "undefined") return;

    const predictions = forecast.predictions;

    const labels = predictions.map(
        item => formatDate(item.date)
    );

    const predictedValues = predictions.map(
        item => Number(item.predicted_waste_kg)
    );

    const existingChart = Chart.getChart(canvas);

    if (existingChart) {
        existingChart.destroy();
    }

    new Chart(canvas, {

        type: "line",

        data: {
            labels: labels,

            datasets: [
                {
                    label: "AI Predicted Waste (kg)",
                    data: predictedValues,
                    borderWidth: 3,
                    tension: 0.3,
                    fill: false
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
                    beginAtZero: true,

                    title: {
                        display: true,
                        text: "Predicted Waste (kg)"
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Forecast Date"
                    }
                }
            }
        }

    });
}

// ---------- FORECAST CSV DOWNLOAD ----------

const downloadForecastButton =
    document.getElementById("downloadForecast");

if (downloadForecastButton) {

    downloadForecastButton.addEventListener("click", async function () {

        try {

            // Fetch forecast if it has not loaded yet
            if (!backendForecastData) {
                await updateForecast();
            }

            if (
                !backendForecastData ||
                !Array.isArray(backendForecastData.predictions)
            ) {
                alert("Forecast is not available. Please try again.");
                return;
            }

            let csv = "Date,Predicted Waste (kg)\n";

            backendForecastData.predictions.forEach(prediction => {

                csv +=
                    `${prediction.date},${displayNumber(prediction.predicted_waste_kg)}\n`;

            });

            downloadCSV(
                csv,
                "EcoGasPredix_AI_Forecast.csv"
            );

        } catch (error) {

            console.error("Forecast download failed:", error);

            alert("Unable to download forecast report.");

        }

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
updateHistory();

syncWasteRecordsFromBackend();

// ---------- FOOD WASTE GENERATION PREDICTION ----------


const foodPredictionForm = document.getElementById("foodPredictionForm");

if (foodPredictionForm) {

    foodPredictionForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const predictionDate = document.getElementById("predictionDate").value;
        const totalStudents = Number(document.getElementById("totalStudents").value);
        const attendance = Number(document.getElementById("attendance").value);
        const foodCooked = Number(document.getElementById("foodCooked").value);

        const result = document.getElementById("predictedFoodWaste");
        const message = document.getElementById("predictionMessage");

        const submitButton = foodPredictionForm.querySelector(
            'button[type="submit"]'
        );

        if (
            !predictionDate ||
            totalStudents <= 0 ||
            attendance < 0 ||
            attendance > totalStudents ||
            foodCooked <= 0
        ) {
            message.textContent =
                "Please enter valid values. Attendance cannot exceed total students.";
            return;
        }

        if (typeof API === "undefined" || !API.getToken()) {
            message.textContent = "Please login to use Food Prediction.";
            return;
        }

        try {

            result.textContent = "Calculating...";
            message.textContent = "Connecting to prediction service...";

            if (submitButton) {
                submitButton.disabled = true;
                submitButton.textContent = "Predicting...";
            }

            const response = await API.post(
                "/api/food-prediction",
                {
                    date: predictionDate,
                    total_students: totalStudents,
                    attendance: attendance,
                    food_cooked: foodCooked
                }
            );

            const prediction = response.data;

            result.textContent =
                prediction.predicted_food_waste.toFixed(2) + " kg";

            message.textContent =
                prediction.prediction_source +
                " Historical days used: " +
                prediction.historical_days_used + ".";

        } catch (error) {

            console.error("Food prediction failed:", error);

            result.textContent = "-- kg";
            message.textContent =
                error.message || "Unable to predict food waste.";

        } finally {

            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = "Predict Food Waste";
            }

        }

    });

}
