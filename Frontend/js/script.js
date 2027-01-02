// ---------- WASTE INPUT PAGE ----------

const wasteForm = document.getElementById("wasteForm");

if (wasteForm) {

    wasteForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const date = document.getElementById("wasteDate").value;
        const amount = Number(document.getElementById("wasteAmount").value);
        const type = document.getElementById("wasteType").value;

        const studentCountInput =
            document.getElementById("studentCount").value;

        const attendanceInput =
            document.getElementById("attendance").value;

        const foodCookedInput =
            document.getElementById("foodCooked").value;

        // Validate required fields

        if (
            !date ||
            !type ||
            document.getElementById("wasteAmount").value === "" ||
            studentCountInput === "" ||
            attendanceInput === "" ||
            foodCookedInput === ""
        ) {
            alert(
                "Please fill in all fields, including student count, attendance and food cooked."
            );
            return;
        }

        const studentCount = Number(studentCountInput);
        const attendance = Number(attendanceInput);
        const foodCooked = Number(foodCookedInput);

        // Validate numeric values

        if (
            !Number.isFinite(amount) ||
            !Number.isFinite(studentCount) ||
            !Number.isFinite(attendance) ||
            !Number.isFinite(foodCooked) ||
            amount <= 0 ||
            studentCount <= 0 ||
            attendance < 0 ||
            foodCooked <= 0
        ) {
            alert("Please enter valid positive values.");
            return;
        }

        // Attendance validation

        if (attendance > studentCount) {
            alert(
                "Attendance cannot be greater than the total number of students."
            );
            return;
        }

        // Food waste validation

        if (amount > foodCooked) {
            alert(
                "Actual food waste cannot exceed the total food cooked."
            );
            return;
        }

        // Authentication check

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
                date: savedRecord.date || date,
                amount: Number(savedRecord.quantity) || amount,
                type: savedRecord.waste_type || type,

                studentCount: Number(savedRecord.student_count),
                attendance: Number(savedRecord.attendance),
                foodCooked: Number(savedRecord.food_cooked)

            });

            saveRecords(records);

            updateDashboard();
            updateForecast();
            updateHistory();

            alert("Waste record saved successfully!");

            wasteForm.reset();

        } catch (error) {

            alert(
                "Unable to save waste record: " + error.message
            );

        }

    });

}